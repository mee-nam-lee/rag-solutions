from fastapi import FastAPI, UploadFile, File, Form, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import os
from typing import List

import asyncio
from dotenv import load_dotenv

load_dotenv()

from backend.services.vertex_search import search_vertex
from backend.services.vertex_rag import search_rag
from backend.services.gemini_files import search_gemini

app = FastAPI(title="RAG Solutions Comparison API")

# Setup CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Optional: Serve frontend static files
app.mount("/static", StaticFiles(directory="frontend"), name="frontend")

@app.get("/")
def root_redirect():
    return RedirectResponse(url="/static/index.html")

@app.get("/api/health")
async def health_check():
    return {"status": "ok"}

@app.post("/api/query")
async def query_solutions(query: str = Form(...)):
    """Query all three solutions and return comparative results."""
    
    # Concurrently execute searches
    res_vertex, res_rag, res_gemini = await asyncio.gather(
        search_vertex(query),
        search_rag(query),
        search_gemini(query)
    )
    
    return JSONResponse(content={
        "query": query,
        "results": {
            "vertex_search": res_vertex,
            "vertex_rag": res_rag,
            "gemini_files": res_gemini
        }
    })
