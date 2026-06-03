import os
from qdrant_client import AsyncQdrantClient
from qdrant_client.http.models import Distance, VectorParams

QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")

qdrant_client = AsyncQdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)

COLLECTION_NAME = "philosopher_knowledge"
EMBEDDING_DIM = 1536 # Default for OpenAI text-embedding-ada-002

async def init_qdrant():
    collections = await qdrant_client.get_collections()
    collection_names = [c.name for c in collections.collections]
    
    if COLLECTION_NAME not in collection_names:
        await qdrant_client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(size=EMBEDDING_DIM, distance=Distance.COSINE),
        )
        # Create payload index for philosopher_id to optimize filtering
        await qdrant_client.create_payload_index(
            collection_name=COLLECTION_NAME,
            field_name="philosopher_id",
            field_schema="keyword"
        )
        print(f"Created Qdrant collection: {COLLECTION_NAME}")

async def get_qdrant_client():
    return qdrant_client
