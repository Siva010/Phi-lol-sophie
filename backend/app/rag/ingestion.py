import os
import uuid
from unstructured.partition.auto import partition
from langchain.text_splitter import RecursiveCharacterTextSplitter
from qdrant_client.http.models import PointStruct
from .embeddings import get_embeddings
from .qdrant_client import get_qdrant_client, COLLECTION_NAME

async def ingest_document(file_path: str, philosopher_id: str, document_id: str, title: str):
    """
    Parses a document, chunks it, generates embeddings, and uploads to Qdrant.
    """
    # 1. Parse document using unstructured
    elements = partition(filename=file_path)
    text_content = "\n\n".join([str(el) for el in elements if str(el).strip()])

    # 2. Split into chunks
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        length_function=len
    )
    chunks = text_splitter.split_text(text_content)

    if not chunks:
        return

    # 3. Generate Embeddings (process in batches to avoid rate limits/timeouts)
    # Using text-embedding-ada-002 as default in embeddings.py
    embeddings = await get_embeddings(chunks)

    # 4. Upload to Qdrant
    q_client = await get_qdrant_client()
    
    points = []
    for i, (chunk, vector) in enumerate(zip(chunks, embeddings)):
        points.append(
            PointStruct(
                id=str(uuid.uuid4()),
                vector=vector,
                payload={
                    "philosopher_id": philosopher_id,
                    "document_id": document_id,
                    "title": title,
                    "text": chunk,
                    "chunk_index": i
                }
            )
        )
    
    # Upload points
    await q_client.upsert(
        collection_name=COLLECTION_NAME,
        points=points
    )
    
    # Optionally, remove the local file after processing if it was uploaded temporarily
    if os.path.exists(file_path):
        os.remove(file_path)
