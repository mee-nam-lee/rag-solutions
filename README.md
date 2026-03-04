# RAG Solutions Comparison App

A modern, side-by-side comparative web application built to evaluate and demonstrate the strengths of Google Cloud's and Gemini's Retrieval-Augmented Generation (RAG) solutions.

![App Walkthrough Recording](./assets/demo.webp)

## Overview

This application allows you to ingest the same set of documents (PDFs, PPTXs, XLSXs) into three distinct Google Cloud generative AI architectures, and query them simultaneously to compare their responses, retrieval accuracy, and latency metrics in real-time.

### The 3 Evaluated RAG Engines:
1. **Vertex AI Search (Discovery Engine)**: Google's enterprise hybrid search (keyword + semantic) platform.
2. **Vertex AI RAG Engine**: Pure vector-similarity RAG targeting a `ragCorpus` using Gemini models for reasoning (supports `google.genai` SDK and Thinking config).
3. **Gemini File Search API**: Direct context-window loading architecture using long-context Gemini Flash models.

## Tech Stack
- **Backend**: Python 3, FastAPI, Uvicorn, Google Cloud SDKs (`google-cloud-discoveryengine`, `google-genai`, `vertexai`)
- **Frontend**: Vanilla HTML5, CSS3 (Glassmorphism), JavaScript (Fetch API, `marked.js` for Markdown rendering)

## Prerequisites

1. **Google Cloud Project**:
   - Enable the following APIs: `Vertex AI API`, `Discovery Engine API`.
   - Configure Application Default Credentials (`gcloud auth application-default login`).
2. **Environment Variables**:
   Create a `.env` file in the root directory and populate it:
   ```env
   PROJECT_ID=your-gcp-project-id
   LOCATION=us-central1
   DATA_STORE_ID=vais-rag-solution
   RAG_CORPUS_ID=llm_parser
   FILE_SEARCH_STORE_ID=file-rag-solution
   GEMINI_API_KEY=your_gemini_api_key_here
   ```

## Setup & Execution

### 1. Install Dependencies
```bash
python3 -m venv venv
source venv/bin/activate
pip install fastapi uvicorn python-multipart google-cloud-discoveryengine google-cloud-aiplatform google-generativeai python-dotenv
```

### 2. Preprocess Data Source
Place your sample files (`.pdf`, `.xlsx`, `.pptx`) into the `data/` directory. Then, run the data ingestion script to populate your Datastore, Corpus, and File Store:
```bash
python scripts/preprocess.py
```

### 3. Run the Backend Server
Start the FastAPI application. It serves the frontend static files automatically on `/static/index.html`.
```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Open Application
Open your browser and navigate to:
[http://localhost:8000/static/index.html](http://localhost:8000/static/index.html)

Ask questions regarding your uploaded documents and instantly compare how the three advanced RAG architectures retrieve and synthesize answers!
