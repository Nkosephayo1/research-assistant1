# read_file.py
import PyPDF2
import docx
import pandas as pd


def read_pdf(file_path: str) -> str:
    text = ""
    with open(file_path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            text += page.extract_text() + "\n"
    return text


def read_docx(file_path: str) -> str:
    doc = docx.Document(file_path)
    return "\n".join([p.text for p in doc.paragraphs])


def read_excel(file_path: str) -> str:
    df = pd.read_excel(file_path)
    return df.to_csv(index=False)


def read_text(file_path: str) -> str:
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def read_file(file_path: str, file_type: str) -> str:
    if file_type == "pdf":
        return read_pdf(file_path)
    elif file_type == "docx":
        return read_docx(file_path)
    elif file_type == "excel":
        return read_excel(file_path)
    elif file_type == "text":
        return read_text(file_path)
    else:
        return ""
