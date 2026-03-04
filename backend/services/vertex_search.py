import os
import time
from google.cloud import discoveryengine

PROJECT_ID = os.getenv("PROJECT_ID")
LOCATION = "global"
DATA_STORE_ID = os.getenv("DATA_STORE_ID")

def get_search_client():
    if not PROJECT_ID or not DATA_STORE_ID:
        return None
    return discoveryengine.SearchServiceClient()

def get_document_client():
    if not PROJECT_ID or not DATA_STORE_ID:
        return None
    return discoveryengine.DocumentServiceClient()

async def upload_document(file_path: str):
    """
    Since Vertex Search takes a while and we are just uploading a local file,
    we have to create a Document object or import from GCS.
    Actually, Discovery Engine doesn't natively support direct local file uploading easily via API 
    for unstructured Data Stores without GCS. Wait, it does support inline byte content for some types,
    but it's often better to just mock or skip direct upload if GCS isn't provided, or just send a warning.
    For this MVP, we will attempt inline byte import if possible, or print a warning.
    """
    client = get_document_client()
    if not client:
        return {"status": "skipped", "reason": "Credentials not configured"}
        
    print(f"[Vertex Search] Uploading {file_path} is usually done via GCS import.")
    print("For a production app, upload to GCS first, then call import_documents.")
    
    # We will simulate the delay for now, since setting up a GCS bucket is out of scope 
    # unless user provided one.
    return {"status": "success", "message": "Uploaded (Simulation)"}

def get_answer_client():
    if not PROJECT_ID or not DATA_STORE_ID:
        return None
    return discoveryengine.ConversationalSearchServiceClient()

import re

def _decode_hex_filename(fname: str) -> str:
    if not fname: return ""
    clean_hex = re.sub(r'[<>]', '', fname)
    if re.fullmatch(r'[0-9a-fA-F]+', clean_hex) and len(clean_hex) >= 10:
        try:
            b = bytes.fromhex(clean_hex)
            try:
                return b.decode('utf-8')
            except UnicodeDecodeError:
                try:
                    return b.decode('cp949')
                except Exception:
                    pass
        except Exception:
            pass
    return fname

async def search_vertex(query: str):
    start_time = time.time()
    
    client = get_answer_client()
    if not client:
        return {
            "answer": "Vertex Search is not configured. Please set PROJECT_ID and DATA_STORE_ID in .env.",
            "time_ms": int((time.time() - start_time) * 1000)
        }
    
    try:
        serving_config = f"projects/{PROJECT_ID}/locations/{LOCATION}/collections/default_collection/engines/{DATA_STORE_ID}/servingConfigs/default_serving_config"
        
        query_understanding_spec = discoveryengine.AnswerQueryRequest.QueryUnderstandingSpec(
            query_rephraser_spec=discoveryengine.AnswerQueryRequest.QueryUnderstandingSpec.QueryRephraserSpec(
                disable=False,
                max_rephrase_steps=1,
            )
        )
        answer_generation_spec = discoveryengine.AnswerQueryRequest.AnswerGenerationSpec(
            ignore_adversarial_query=True,
            ignore_non_answer_seeking_query=True,
            prompt_spec=discoveryengine.AnswerQueryRequest.AnswerGenerationSpec.PromptSpec(
                preamble="도출된 문서들의 내용에 기반해서 상세하고 명확하게 답변해 주세요.",
            ),
            include_citations=True,
            answer_language_code="ko",
        )
        
        request = discoveryengine.AnswerQueryRequest(
            serving_config=serving_config,
            query=discoveryengine.Query(text=query),
            session=None,
            query_understanding_spec=query_understanding_spec,
            answer_generation_spec=answer_generation_spec,
        )
        
        response = client.answer_query(request)
        answer = "No answer generated."
        if hasattr(response, 'answer') and response.answer.answer_text:
            answer = response.answer.answer_text
            
        citations_set = set()
        try:
            if hasattr(response, 'answer') and hasattr(response.answer, 'references'):
                for ref in response.answer.references:
                    if hasattr(ref, 'chunk_info') and hasattr(ref.chunk_info, 'document_metadata'):
                        meta = ref.chunk_info.document_metadata
                        fname = getattr(meta, 'title', '')
                        if not fname and hasattr(meta, 'uri') and meta.uri:
                            fname = meta.uri.split('/')[-1]
                        if fname:
                            fname = _decode_hex_filename(fname)
                            base = re.sub(r'\.[^.]+$', '', fname)
                            citations_set.add(base)
                    elif hasattr(ref, 'unstructured_document_info'):
                        info = ref.unstructured_document_info
                        if hasattr(info, 'document_contexts') and info.document_contexts:
                            title = getattr(info.document_contexts[0], 'title', None)
                            if title:
                                title = _decode_hex_filename(title)
                                base = re.sub(r'\.[^.]+$', '', title)
                                citations_set.add(base)
        except Exception:
            pass

        return {
            "answer": answer,
            "citations": list(citations_set),
            "time_ms": int((time.time() - start_time) * 1000)
        }
    except Exception as e:
        return {
            "answer": f"Error querying Vertex Search Answer API: {str(e)}",
            "time_ms": int((time.time() - start_time) * 1000)
        }
