# main.py
from fastapi import FastAPI, UploadFile, Query, File, Form
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os
import faiss
import numpy as np
from pydantic import BaseModel

from read_file import read_file
from detect_file_type import detect_file_type
from summarize_text import summarize_text
from knowledge_base import add_to_kb, search_kb
from report_generator import generate_report_txt, generate_report_pdf, generate_report_html, generate_report_docx
from scrape_articles import fetch_article
from embeddings import embed_text, load_faiss_index, save_faiss_index
from web_search import search_web
from scheduler import schedule_task
from config import FAISS_INDEX_PATH

app = FastAPI(title="Research Assistant")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Load FAISS index or create new
faiss_index = load_faiss_index()


@app.post("/upload/")
async def upload_files(files: list[UploadFile] = File(...)):
    results = []
    for file in files:
        file_path = os.path.join(UPLOAD_FOLDER, file.filename)
        # Save file locally
        with open(file_path, "wb") as f:
            f.write(await file.read())

        # Process file
        file_type = detect_file_type(file_path)
        content = read_file(file_path, file_type)
        summary = summarize_text(content)
        add_to_kb(summary, source=file.filename)

        results.append({"file_path": file_path, "file_type": file_type, "summary": summary})

    return {"files": results}


@app.get("/search/")
def search(query: str, top_k: int = 5):
    """
    Search knowledge base and FAISS embeddings for relevant articles.
    """
    kb_results = search_kb(query)

    # Search FAISS embeddings
    vector = embed_text(query)
    if faiss_index.ntotal > 0:
        D, I = faiss_index.search(np.array([vector], dtype=np.float32), top_k)
        faiss_results = {"distances": D.tolist(), "indices": I.tolist()}
    else:
        faiss_results = {"distances": [], "indices": []}

    return {"query": query, "kb_results": kb_results, "faiss_results": faiss_results}


class URLRequest(BaseModel):
    url: str


@app.post("/fetch_url/")
def fetch_url(req: URLRequest):
    """
    Accepts a JSON payload with a URL, fetches the article,
    summarizes it, and adds it to the knowledge base.
    """
    url = req.url
    # Fetch article content
    article = fetch_article(url)

    # Summarize content
    summary = summarize_text(article["content"])

    # Add summary to knowledge base
    add_to_kb(summary, source=url)

    # Add summary back to article dict
    article["summary"] = summary

    return article


@app.get("/web_search/")
def web_search_endpoint(query: str, num_results: int = 5):
    """
    Search the web using DuckDuckGo and return structured results.
    """
    results = search_web(query, num_results=num_results)
    return {"query": query, "results": results}


@app.post("/schedule_task/")
def schedule_task_endpoint(task_name: str = Form(...), task_details: str = Form(...), run_at: str = Form(...)):
    """
    Schedule a research-related task for a future time.
    """
    task_id = schedule_task(task_name, task_details, run_at)
    return {"task_id": task_id, "task_name": task_name, "run_at": run_at}


@app.post("/report/")
def create_report(format: str = Query("txt", enum=["txt", "pdf", "html", "docx"])):
    """
    Generate a final report from all summaries in the KB.
    Supports formats: txt, pdf, html, docx
    """
    # Gather all KB summaries
    summaries = [{"file_path": m["source"], "summary": m["text"]} for m in search_kb(" " * 1000)]

    # Generate report based on requested format
    if format == "txt":
        report_path = generate_report_txt(summaries)
        media_type = "text/plain"
    elif format == "pdf":
        report_path = generate_report_pdf(summaries)
        media_type = "application/pdf"
    elif format == "html":
        report_path = generate_report_html(summaries)
        media_type = "text/html"
    elif format == "docx":
        report_path = generate_report_docx(summaries)
        media_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    else:
        return {"error": "Invalid report format"}

    return FileResponse(report_path, media_type=media_type, filename=os.path.basename(report_path))


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
