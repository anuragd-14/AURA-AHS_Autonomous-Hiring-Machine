from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import io
import os
import base64

from src.extractors import process_upload
from src.pipeline import run_scoring_pipeline
from src.pdf_generator import create_pdf_report
from src.rag_engine import RAGEngine

app = FastAPI(title="Autonomous Hiring System API - RAG Enabled")

os.makedirs("app/static", exist_ok=True)
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Mount RAG model to RAM safely
rag_system = RAGEngine()

@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    with open("app/static/index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.post("/api/process")
async def process_file(file: UploadFile = File(...)):
    try:
        contents = await file.read()
        
        # 1. Pipeline Extraction
        df = process_upload(file.filename, contents)
        
        # 2. Pipeline Scoring
        ranked_df = run_scoring_pipeline(df)
        
        # 3. RAG Semantic Injection (New Step)
        # Push all scored applicants into local Vector Memory
        rag_system.ingest_dataframe(ranked_df)
        
        # 4. PDF Generation
        pdf_bytes = create_pdf_report(ranked_df, file.filename)
        b64_pdf = base64.b64encode(pdf_bytes).decode('utf-8')
        
        top_ranked = ranked_df.head(10).fillna("").to_dict(orient="records")
        
        return {
            "status": "success",
            "filename": file.filename,
            "total_processed": len(ranked_df),
            "preview_data": top_ranked,
            "pdf_data_b64": b64_pdf
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/chat")
async def process_chat(query: str = Form(...)):
    """
    RAG Web Endpoint. Receives the recruiter's typed Semantic Search prompt
    and pulls candidates matching their criteria accurately.
    """
    try:
        if not query:
            return {"chatbot_reply": "Please enter a valid query."}
            
        answer = rag_system.interrogate_database(query)
        return {"chatbot_reply": answer}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
