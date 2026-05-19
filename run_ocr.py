import fitz
import easyocr
import sys
import os

def process_pdf(pdf_path):
    print(f"Opening {pdf_path}")
    doc = fitz.open(pdf_path)
    
    text_length = 0
    for page in doc:
        text_length += len(page.get_text())
    
    if text_length > 1000:
        print(f"Notice: PDF contains {text_length} characters of text layer. Performing OCR anyway as requested.")

    try:
        reader = easyocr.Reader(['fr', 'en']) 
    except Exception as e:
        print(f"Error loading EasyOCR: {e}")
        return
    
    full_text = []
    
    for i, page in enumerate(doc):
        print(f"Processing page {i+1}/{len(doc)}...")
        pix = page.get_pixmap(dpi=200) 
        
        temp_img_path = f"temp_page_{i}.png"
        pix.save(temp_img_path)
        
        try:
            results = reader.readtext(temp_img_path, detail=0)
            page_text = "\n".join(results)
            full_text.append(f"--- Page {i+1} ---\n{page_text}\n")
        except Exception as e:
            print(f"Error reading page {i+1}: {e}")
        finally:
            if os.path.exists(temp_img_path):
                os.remove(temp_img_path)
        
    out_path = pdf_path.replace(".pdf", "_OCR.txt")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(full_text))
    
    print(f"OCR Complete. Saved to {out_path}")

if __name__ == "__main__":
    pdf = r"C:\Users\info\OneDrive\Desktop\657255836-Cours-Sante-et-securite-generale-sur-les-chantiers-de-construction-GUIDE-DU-FORMATEUR.pdf"
    if not os.path.exists(pdf):
        print("PDF file not found!")
    else:
        process_pdf(pdf)
