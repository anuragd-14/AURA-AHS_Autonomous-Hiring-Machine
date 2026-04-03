import os
import io
import re
import pandas as pd
from PyPDF2 import PdfReader
from docx import Document
try:
    from PIL import Image
    import pytesseract
except ImportError:
    pass # Managed safely below

def extract_text_from_pdf(file_bytes):
    reader = PdfReader(io.BytesIO(file_bytes))
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    return text

def extract_text_from_docx(file_bytes):
    doc = Document(io.BytesIO(file_bytes))
    return "\n".join([para.text for para in doc.paragraphs])

def extract_text_from_image(file_bytes):
    try:
        image = Image.open(io.BytesIO(file_bytes))
        # Important: this requires Tesseract installed on system
        text = pytesseract.image_to_string(image)
        return text
    except Exception as e:
        return f"OCR Extraction Failed: Ensure Tesseract is installed. Error: {e}"

def parse_unstructured_text(text):
    """
    Attempts to pull Name, Email, GitHub, and Tech Answer from raw resume/doc text using basic regex.
    """
    data = {"Name": "Unknown", "Email": "", "GitHub_Link": "", "Technical_Answer": ""}
    
    # Simple regex extractions
    email_match = re.search(r'[\w\.-]+@[\w\.-]+', text)
    if email_match: data["Email"] = email_match.group(0)
        
    github_match = re.search(r'github\.com/[\w-]+', text)
    if github_match: data["GitHub_Link"] = f"https://{github_match.group(0)}"
        
    # Assume technical answer is large text blocks or simply the rest of the text
    # Clean up massive text gaps
    clean_text = re.sub(r'\s+', ' ', text).strip()
    data["Technical_Answer"] = clean_text[:2000] # Limiting to 2k chars
    data["Name"] = "Doc/Image Applicant" # Hard to reliably extract name without LLM/Spacy
    
    return pd.DataFrame([data])

def process_upload(filename, file_bytes):
    """
    Routes file bytes to correct extractor based on extension and returns a DataFrame.
    """
    ext = os.path.splitext(filename.lower())[1]
    
    if ext == ".csv":
        return pd.read_csv(io.BytesIO(file_bytes))
    
    elif ext in [".xls", ".xlsx"]:
        return pd.read_excel(io.BytesIO(file_bytes))
        
    elif ext == ".pdf":
        text = extract_text_from_pdf(file_bytes)
        return parse_unstructured_text(text)
        
    elif ext == ".docx":
        text = extract_text_from_docx(file_bytes)
        return parse_unstructured_text(text)
        
    elif ext in [".jpg", ".jpeg", ".png"]:
        text = extract_text_from_image(file_bytes)
        return parse_unstructured_text(text)
        
    else:
        raise ValueError(f"Unsupported file format: {ext}")
