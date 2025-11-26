# detect_file_type.py
import os


def detect_file_type(file_path: str) -> str:
    ext = os.path.splitext(file_path)[1].lower()
    if ext == ".pdf":
        return "pdf"
    elif ext == ".docx":
        return "docx"
    elif ext in [".xls", ".xlsx"]:
        return "excel"
    elif ext in [".txt", ".md"]:
        return "text"
    elif ext == ".html":
        return "html"
    else:
        return "unknown"
