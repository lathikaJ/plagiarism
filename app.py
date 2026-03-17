import sys
import os
import logging
import uvicorn
from typing import List, Optional
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# Ensure local imports work
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import ml_engine
import text_utils

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("AntigravityServer")

app = FastAPI(
    title="Antigravity Plagiarism API",
    description="High-performance semantic analysis & AI detection engine.",
    version="2.0.0"
)

# CORS: Allow React frontend (localhost:5173) to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- MODELS ---
class CheckRequest(BaseModel):
    text1: str = Field(..., description="The original/reference text.")
    text2: str = Field(..., description="The suspicious/target text to check.")

class HeatmapItem(BaseModel):
    text: str
    score: float

class CheckResponse(BaseModel):
    score: float
    status: str
    ai_probability: float
    ai_status: str
    heatmap: List[HeatmapItem]

# --- UTILS ---
def safe_round(val: float, digits: int = 4) -> float:
    try:
        return float(round(float(val), digits))
    except (TypeError, ValueError):
        return 0.0

# --- ROUTES ---
@app.get("/health")
async def health_check():
    return {"status": "healthy", "engine": "MiniLM-L6-v2"}

@app.post("/check", response_model=CheckResponse)
async def check_similarity(request: CheckRequest):
    try:
        logger.info("Processing comparison request...")

        # 1. Global similarity
        v1 = ml_engine.get_embedding(request.text1)
        v2 = ml_engine.get_embedding(request.text2)
        score = ml_engine.calculate_similarity(v1, v2)

        # 2. AI detection
        ai_prob, ai_status = ml_engine.detect_ai_probability(request.text2)

        # 3. Sentence-level heatmap
        heatmap_data = ml_engine.analyze_sentences(request.text1, request.text2)
        heatmap = [
            HeatmapItem(text=item["text"], score=safe_round(item["score"]))
            for item in heatmap_data
        ]

        # 4. Status label
        if score > 0.7:
            status = "High"
        elif score > 0.4:
            status = "Medium"
        else:
            status = "Low"

        logger.info(f"Analysis complete. Score: {score:.4f}, AI Prob: {ai_prob:.4f}")

        return CheckResponse(
            score=safe_round(score),
            status=status,
            ai_probability=safe_round(ai_prob),
            ai_status=str(ai_status),
            heatmap=heatmap,
        )

    except Exception as e:
        logger.error(f"Backend Error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="The ML Engine encountered an internal error.")

@app.get("/fetch-url")
async def fetch_url(url: str):
    """Fetches text content from a given URL."""
    try:
        text = text_utils.extract_text_from_url(url)
        if text.startswith("Error"):
            raise HTTPException(status_code=400, detail=text)
        return {"text": text}
    except Exception as e:
        logger.error(f"URL Fetch Error: {str(e)}")
        raise HTTPException(status_code=400, detail="Could not fetch content from URL.")

@app.post("/upload-file")
async def upload_file(file: UploadFile = File(...)):
    """Extracts text from an uploaded file (TXT, PDF, DOCX)."""
    try:
        bytes_content = await file.read()
        filename = file.filename.lower() if file.filename else ""
        
        if filename.endswith(".pdf"):
            text = text_utils.extract_text_from_pdf(bytes_content)
        elif filename.endswith(".docx"):
            text = text_utils.extract_text_from_docx(bytes_content)
        else:
            # Assume it's a standard text file
            text = bytes_content.decode('utf-8')
            
        if text.startswith("Error"):
            raise HTTPException(status_code=400, detail=text)
            
        return {"text": text}
    except Exception as e:
        logger.error(f"File Upload Error: {str(e)}")
        raise HTTPException(status_code=400, detail="Could not extract text from file.")

if __name__ == "__main__":
    print("Starting Antigravity Server at http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)
