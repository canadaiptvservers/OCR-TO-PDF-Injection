import fitz
import subprocess
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

def process_page(pdf_path, i, out_dir):
    try:
        doc = fitz.open(pdf_path)
        page = doc[i]
        
        # 300 DPI radically improves OCR accuracy over 200 DPI
        pix = page.get_pixmap(dpi=300) 
        temp_img = os.path.join(out_dir, f"temp_page_ocr_{i}.png")
        pix.save(temp_img)
        
        temp_out_base = os.path.join(out_dir, f"temp_page_out_{i}")
        
        cmd = [
            r"C:\Program Files\Tesseract-OCR\tesseract.exe",
            temp_img,
            temp_out_base,
            "-l", "fra+eng",
            "--tessdata-dir", r"C:\Users\info\OneDrive\Desktop\tessdata",
            "pdf"
        ]
        
        # Run Tesseract
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        
        page_pdf = temp_out_base + ".pdf"
        doc.close()
        
        if os.path.exists(temp_img):
            os.remove(temp_img)
            
        if os.path.exists(page_pdf):
            return i, page_pdf, True
        else:
            return i, None, False
            
    except Exception as e:
        print(f"Error on page {i}: {e}", flush=True)
        return i, None, False

def create_searchable_pdf(input_pdf, output_pdf):
    print(f"Starting creation of searchable PDF: {input_pdf}", flush=True)
    doc = fitz.open(input_pdf)
    num_pages = len(doc)
    doc.close()
    
    out_dir = r"C:\Users\info\OneDrive\Desktop\ocr_temp"
    if not os.path.exists(out_dir):
        os.makedirs(out_dir)
        
    start_time = time.time()
    
    # Process pages in parallel
    results = {}
    print(f"Queueing {num_pages} pages for parallel OCR at 300 DPI...", flush=True)
    with ThreadPoolExecutor(max_workers=os.cpu_count()) as executor:
        futures = {executor.submit(process_page, input_pdf, i, out_dir): i for i in range(num_pages)}
        
        count = 0
        for future in as_completed(futures):
            i, page_pdf, success = future.result()
            results[i] = (page_pdf, success)
            count += 1
            print(f"Finished {count}/{num_pages} pages...", flush=True)

    # Reconstruct PDF in correct order
    print("Merging generated pages back into a single PDF...", flush=True)
    out_doc = fitz.open()
    orig_doc = fitz.open(input_pdf)
    for i in range(num_pages):
        page_pdf, success = results.get(i, (None, False))
        if success and page_pdf and os.path.exists(page_pdf):
            temp_doc = fitz.open(page_pdf)
            out_doc.insert_pdf(temp_doc)
            temp_doc.close()
            os.remove(page_pdf)
        else:
            # Fallback to original non-OCR image
            out_doc.insert_pdf(orig_doc, from_page=i, to_page=i)
            
    orig_doc.close()
    
    out_doc.save(output_pdf)
    out_doc.close()
    
    # Cleanup temp dir
    try:
        os.rmdir(out_dir)
    except OSError:
        pass
        
    total_time = time.time() - start_time
    print(f"Done in {total_time:.1f}s. Saved High-Quality searchable PDF to: {output_pdf}", flush=True)

if __name__ == "__main__":
    pdf = r"C:\Users\info\OneDrive\Desktop\657255836-Cours-Sante-et-securite-generale-sur-les-chantiers-de-construction-GUIDE-DU-FORMATEUR.pdf"
    if not os.path.exists(pdf):
        print("PDF file not found!", flush=True)
    else:
        out_pdf = pdf.replace(".pdf", "_Searchable_Enhanced.pdf")
        create_searchable_pdf(pdf, out_pdf)
