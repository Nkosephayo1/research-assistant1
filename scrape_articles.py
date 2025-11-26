# scrape_articles.py
import requests
from bs4 import BeautifulSoup
import os
from read_file import read_file
from detect_file_type import detect_file_type
from config import DATA_FOLDER

os.makedirs(DATA_FOLDER, exist_ok=True)


def download_file(url: str, filename: str) -> str:
    """
    Download a file from URL and save locally.
    """
    local_path = os.path.join(DATA_FOLDER, filename)
    resp = requests.get(url)
    resp.raise_for_status()
    with open(local_path, "wb") as f:
        f.write(resp.content)
    return local_path


def scrape_text_from_url(url: str) -> str:
    """
    Scrape text from HTML pages.
    """
    resp = requests.get(url)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    paragraphs = [p.get_text() for p in soup.find_all("p")]
    return "\n".join(paragraphs)


def fetch_article(url: str) -> dict:
    """
    Returns dictionary with file_path, file_type, and content.
    """
    if url.endswith((".pdf", ".docx", ".xls", ".xlsx", ".txt", ".md")):
        filename = url.split("/")[-1]
        local_path = download_file(url, filename)
        file_type = detect_file_type(local_path)
        content = read_file(local_path, file_type)
    else:
        local_path = url
        file_type = "html"
        content = scrape_text_from_url(url)
    return {"file_path": local_path, "file_type": file_type, "content": content}
