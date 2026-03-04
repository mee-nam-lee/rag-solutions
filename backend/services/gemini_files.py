import os
import time
from google import genai
from google.genai import types

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
FILE_SEARCH_STORE_ID = os.getenv("FILE_SEARCH_STORE_ID")

_client = None

def init_gemini():
    global _client
    if not _client and GEMINI_API_KEY:
        _client = genai.Client(api_key=GEMINI_API_KEY)

async def search_gemini(query: str):
    start_time = time.time()
    init_gemini()
    
    if not _client:
        return {
            "answer": "Gemini API is not configured. Please set GEMINI_API_KEY.",
            "time_ms": int((time.time() - start_time) * 1000)
        }
        
    if not FILE_SEARCH_STORE_ID:
        return {
            "answer": "FILE_SEARCH_STORE_ID is not set in .env.",
            "time_ms": int((time.time() - start_time) * 1000)
        }
    
    try:
        store_name = FILE_SEARCH_STORE_ID
        if not store_name.startswith("fileSearchStores/"):
            store_name = f"fileSearchStores/{store_name}"
            
        print(f"[Gemini] Querying Store: {store_name}")
        
        response = _client.models.generate_content(
            model="gemini-2.5-flash",
            contents=query,
            config=types.GenerateContentConfig(
                tools=[
                    types.Tool(
                        file_search=types.FileSearch(
                            file_search_store_names=[store_name]
                        )
                    )
                ]
            )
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
            "answer": f"Error querying Gemini File Search Store: {str(e)}",
            "time_ms": int((time.time() - start_time) * 1000)
        }
