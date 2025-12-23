import io
import pdfplumber
from pdf2image import convert_from_bytes
import pytesseract

# If on Windows, uncomment & set path to your tesseract.exe
# pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

def extract_text_from_pdf(upload_file):
    """
    upload_file: starlette UploadFile (or its .file attribute)
    Returns: extracted text (possibly from OCR fallback)
    """
    # Read raw bytes first (safe for pdfplumber and pdf2image)
    try:
        # If caller passed UploadFile, use .file; if already file-like, use it directly
        file_obj = getattr(upload_file, "file", upload_file)
        file_obj.seek(0)
        raw = file_obj.read()
        if not raw:
            print("❌ extract_text_from_pdf: file bytes empty")
            return ""
    except Exception as e:
        print("❌ extract_text_from_pdf: could not read file bytes:", e)
        return ""

    text = ""

    # 1) Try pdfplumber (text layer)
    try:
        with pdfplumber.open(io.BytesIO(raw)) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        print("📄 pdfplumber extracted bytes:", len(raw), "chars_of_text:", len(text))
    except Exception as e:
        print("⚠️ pdfplumber exception:", e)

    # 2) OCR fallback if no text
    if not text.strip():
        print("🔁 No text found via pdfplumber — trying OCR fallback (pdf2image + pytesseract)")
        try:
            images = convert_from_bytes(raw)  # list of PIL Image
            for i, img in enumerate(images):
                img_text = pytesseract.image_to_string(img)
                if img_text:
                    text += img_text + "\n"
            print("🧠 OCR extracted chars:", len(text))
        except Exception as e:
            print("❌ OCR fallback failed:", e)

    return text
