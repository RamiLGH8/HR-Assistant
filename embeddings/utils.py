from pypdf import PdfReader
import re


def extract_texts_from_pdfs(pdfs):
    pdf_texts = []
    for pdf in pdfs:
        reader = PdfReader(pdf)
        text = ""
        for page in reader.pages:
            text += page.extract_text() 
        pdf_texts.append(text) 
    return pdf_texts



import re

def clean_extracted_texts(pdf_texts):
    clean_texts = []

    for text in pdf_texts:
        # 1️⃣ Normalize all whitespace
        text = re.sub(r'\s+', ' ', text)

        # 2️⃣ Remove Version
        text = re.sub(
            r'Version\s*:\s*[\d.]+',
            '',
            text,
            flags=re.IGNORECASE
        )

        # 3️⃣ Remove Effective Date
        text = re.sub(
            r'Effective\s*Date\s*:\s*[A-Za-z]+\s+\d{1,2},\s+\d{4}',
            '',
            text,
            flags=re.IGNORECASE
        )

        # 4️⃣ Remove numbered ALL-CAPS titles
        text = re.sub(
            r'\b\d+\.\s+[A-Z ]{5,}\b',
            '',
            text
        )

        # 5️⃣ Remove big ALL-CAPS headers
        text = re.sub(
            r'\b[A-Z ]{15,}\b',
            '',
            text
        )

        clean_texts.append(text.strip())

    return clean_texts


def split_texts_into_chunks(pdf_text):
    
    chunks = []
    sentences = pdf_text.split('. ')
    for sentence in sentences:
        chunks.append(sentence)
            
    return chunks
