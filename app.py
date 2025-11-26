# app.py
import streamlit as st
import requests

API_BASE = "http://localhost:8000"  # your FastAPI backend

st.title("Research Assistant")
st.write("Manage research articles, summaries, and reports")

# --- Section 5: Web Search ---
st.header("Web Search & Summarize")

search_query = st.text_input("Enter a query to search the web:")
num_results = st.number_input("Number of results", min_value=1, max_value=10, value=5)

if st.button("Search Web"):
    if search_query:
        try:
            response = requests.get(
                f"{API_BASE}/web_search/", params={"query": search_query, "num_results": num_results}
            )
            response.raise_for_status()
            results = response.json().get("results", [])

            if results:
                for idx, r in enumerate(results, start=1):
                    st.subheader(f"{idx}. {r['title']}")
                    st.write("URL:", r["url"])
                    st.write("Snippet:", r.get("snippet", "No snippet"))

                    if st.button(f"Fetch & Summarize Article {idx}"):
                        try:
                            fetch_resp = requests.post(f"{API_BASE}/fetch_url/", json={"url": r["url"]})
                            fetch_resp.raise_for_status()
                            article_data = fetch_resp.json()
                            st.write("**Summary:**", article_data.get("summary", "No summary available"))
                            st.write("**Content:**", article_data.get("content", "No content available"))
                        except requests.exceptions.RequestException as e:
                            st.error(f"Error fetching article: {e}")
            else:
                st.info("No results found.")
        except requests.exceptions.RequestException as e:
            st.error(f"Error searching the web: {e}")
    else:
        st.warning("Please enter a search query.")

# --- Section 1: Fetch & summarize URL ---
st.header("Fetch and Summarize Article from URL")
url_input = st.text_input("Enter article URL:")

if st.button("Fetch & Summarize URL"):
    if url_input:
        try:
            # Send JSON payload
            response = requests.post(f"{API_BASE}/fetch_url/", json={"url": url_input})
            response.raise_for_status()
            data = response.json()

            st.subheader("Summary")
            st.write(data.get("summary", "No summary available"))

            st.subheader("Original Content")
            st.write(data.get("content", "No content available"))
        except requests.exceptions.RequestException as e:
            st.error(f"Error: {e}")
    else:
        st.warning("Please enter a URL.")

# --- Section 2: Upload a file ---
# Allow multiple file selection
uploaded_files = st.file_uploader(
    "Upload files (PDF, DOCX, TXT, etc.)",
    type=["pdf", "docx", "txt", "csv", "xlsx", "md"],
    accept_multiple_files=True,
)

if uploaded_files and st.button("Upload & Summarize"):
    results = []
    for file in uploaded_files:
        files = {"files": (file.name, file.getvalue())}
        try:
            response = requests.post(f"{API_BASE}/upload/", files=files)
            response.raise_for_status()
            results.append(response.json())
        except requests.exceptions.RequestException as e:
            st.error(f"Error uploading {file.name}: {e}")

    for batch in results:
        for file_result in batch.get("files", []):
            st.subheader(file_result["file_path"])
            st.write("Summary:", file_result["summary"])

# --- Section 3: Search the Knowledge Base ---
st.header("Search Knowledge Base")
query = st.text_input("Enter search query:")

if st.button("Search KB"):
    if query:
        try:
            # GET request to FastAPI search endpoint
            response = requests.get(f"{API_BASE}/search/", params={"query": query})
            response.raise_for_status()
            results = response.json()

            kb_results = results.get("kb_results", [])
            faiss_results = results.get("faiss_results", {})

            if kb_results:
                st.subheader("Knowledge Base Results")
                for r in kb_results:
                    st.write(f"**Source:** {r['source']}")
                    st.write(r["text"])
                    st.write("---")
            else:
                st.info("No results found in the KB.")

            if faiss_results.get("indices"):
                st.subheader("FAISS Embeddings Matches")
                st.write(f"Distances: {faiss_results['distances']}")
                st.write(f"Indices: {faiss_results['indices']}")
            else:
                st.info("No embeddings matches found.")

        except requests.exceptions.RequestException as e:
            st.error(f"Error searching KB: {e}")
    else:
        st.warning("Please enter a search query.")

# --- Section 4: Generate Report ---
st.header("Generate Report of All Summaries")

# Dropdown to select report format
report_format = st.selectbox("Select report format:", options=["txt", "pdf", "html", "docx"], index=0)

if st.button("Generate Report"):
    try:
        response = requests.post(f"{API_BASE}/report/", params={"format": report_format})
        response.raise_for_status()

        # Save file locally so user can download
        report_name = f"research_report.{report_format}"
        with open(report_name, "wb") as f:
            f.write(response.content)

        st.success(f"Report generated in {report_format} format!")
        st.download_button(
            label="Download Report",
            data=response.content,
            file_name=report_name,
            mime={
                "txt": "text/plain",
                "pdf": "application/pdf",
                "html": "text/html",
                "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            }[report_format],
        )

    except requests.exceptions.RequestException as e:
        st.error(f"Error generating report: {e}")
