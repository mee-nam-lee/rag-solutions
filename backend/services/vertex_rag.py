import os
import time
import vertexai
from vertexai.preview import rag

PROJECT_ID = os.getenv("PROJECT_ID")
LOCATION = os.getenv("LOCATION", "us-central1")
RAG_CORPUS_ID = os.getenv("RAG_CORPUS_ID")

_initialized = False

def init_vertex():
    global _initialized
    if not _initialized and PROJECT_ID:
        try:
            vertexai.init(project=PROJECT_ID, location=LOCATION)
            _initialized = True
        except Exception as e:
            print(f"Vertex AI initialization failed: {e}")

async def upload_document(file_path: str):
    init_vertex()
    if not _initialized or not RAG_CORPUS_ID:
        return {"status": "skipped", "reason": "Vertex AI or RAG_CORPUS_ID not configured"}
        
    try:
        # Import files to the RAG Corpus
        response = rag.import_files(
            corpus_name=f"projects/{PROJECT_ID}/locations/{LOCATION}/ragCorpora/{RAG_CORPUS_ID}",
            paths=[file_path],
            chunk_size=512,
            chunk_overlap=100
        )
        return {"status": "success", "imported_files": response.imported_files_count}
    except Exception as e:
        print(f"Error uploading to Vertex RAG: {e}")
        return {"status": "error", "message": str(e)}

async def search_rag(query: str):
    start_time = time.time()
    if not PROJECT_ID or not RAG_CORPUS_ID:
        return {
            "answer": "Vertex RAG is not configured. Please set PROJECT_ID and RAG_CORPUS_ID.",
            "time_ms": int((time.time() - start_time) * 1000)
        }
    
    try:
        from google import genai
        from google.genai import types
        
        # Init new genai client in Vertex mode
        client = genai.Client(vertexai=True, project=PROJECT_ID, location=LOCATION)
        
        corpus_path = f"projects/{PROJECT_ID}/locations/{LOCATION}/ragCorpora/{RAG_CORPUS_ID}"
        
        # Build strict retrieval tool config
        rag_tool = types.Tool(
            retrieval=types.Retrieval(
                vertex_rag_store=types.VertexRagStore(
                    rag_resources=[
                        types.VertexRagStoreRagResource(rag_corpus=corpus_path)
                    ],
                    similarity_top_k=20,
                )
            )
        )
        
        # Generation config matching user preferences mostly
        config = types.GenerateContentConfig(
            temperature=0.2, # slight determinism for RAG
            tools=[rag_tool],
            thinking_config=types.ThinkingConfig(thinking_budget=-1)
        )
        
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=query,
            config=config
        )
        
        citations_set = set()
        try:
            if hasattr(response, 'candidates') and response.candidates:
                cand = response.candidates[0]
                if hasattr(cand, 'grounding_metadata') and cand.grounding_metadata:
                    if hasattr(cand.grounding_metadata, 'grounding_chunks'):
                        for chunk in cand.grounding_metadata.grounding_chunks:
                            if hasattr(chunk, 'retrieved_context'):
                                fname = getattr(chunk.retrieved_context, 'title', '')
                                if not fname and hasattr(chunk.retrieved_context, 'uri') and chunk.retrieved_context.uri:
                                    fname = chunk.retrieved_context.uri.split('/')[-1]
                                if fname:
                                    import re
                                    base = re.sub(r'\.[^.]+$', '', fname)
                                    citations_set.add(base)
        except Exception:
            pass

        return {
            "answer": response.text,
            "citations": list(citations_set),
            "time_ms": int((time.time() - start_time) * 1000)
        }
    except Exception as e:
        return {
            "answer": f"Error querying Vertex RAG via genai SDK: {str(e)}",
            "time_ms": int((time.time() - start_time) * 1000)
        }
    except Exception as e:
        return {
            "answer": f"Error querying Vertex RAG: {str(e)}",
            "time_ms": int((time.time() - start_time) * 1000)
        }
