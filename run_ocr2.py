import fitz
import easyocr
import sys
import os
import time

def process_pdf(pdf_path):
    print(f"Opening {pdf_path}", flush=True)
    doc = fitz.open(pdf_path)

    text_length = 0
    for page in doc:
        text_length += len(page.get_text())

    if text_length > 1000:
        print(f"Notice: PDF contains {text_length} characters of text layer.", flush=True)

    print("Loading EasyOCR models...", flush=True)
    try:
        reader = easyocr.Reader(['fr', 'en'], gpu=True) # It falls back to CPU if no GPU
    except Exception as e:
        print(f"Error loading EasyOCR: {e}", flush=True)
        return

    out_path = pdf_path.replace(".pdf", "_OCR.txt")
    print(f"Will save to {out_path}", flush=True)
    
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(f"--- OCR Started ---\n\n")

    start_time = time.time()
    
    for i, page in enumerate(doc):
        t0 = time.time()
        pix = page.get_pixmap(dpi=150)

        temp_img_path = f"temp_page_ocr.png"
        pix.save(temp_img_path)

        try:
            results = reader.readtext(temp_img_path, detail=0)
            page_text = "\n".join(results)
            with open(out_path, "a", encoding="utf-8") as f:
                f.write(f"--- Page {i+1} ---\n{page_text}\n\n")
        except Exception as e:
            print(f"Error reading page {i+1}: {e}", flush=True)
        finally:
            if os.path.exists(temp_img_path):
                os.remove(temp_img_path)
                
        dur = time.time() - t0
        print(f"Processed page {i+1}/{len(doc)} in {dur:.1f}s", flush=True)

    total_time = time.time() - start_time
    print(f"OCR Complete in {total_time:.1f}s.", flush=True)

if __name__ == "__main__":
    pdf = sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\info\OneDrive\Desktop\657255836-Cours-Sante-et-securite-generale-sur-les-chantiers-de-construction-GUIDE-DU-FORMATEUR.pdf"
    if not os.path.exists(pdf):
        print("PDF file not found!", flush=True)
    else:
        process_pdf(pdf)
