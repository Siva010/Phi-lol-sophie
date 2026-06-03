from qdrant_client.http.models import Filter, FieldCondition, MatchValue
from .embeddings import get_embeddings
from .qdrant_client import get_qdrant_client, COLLECTION_NAME

async def retrieve_for_philosopher(query: str, philosopher_id: str, limit: int = 5) -> list[dict]:
    """
    Retrieves the most relevant document chunks for a specific philosopher.
    """
    # 1. Embed query
    query_vector = (await get_embeddings([query]))[0]

    # 2. Set up Qdrant client
    q_client = await get_qdrant_client()

    # 3. Search with filter
    search_result = await q_client.search(
        collection_name=COLLECTION_NAME,
        query_vector=query_vector,
        query_filter=Filter(
            must=[
                FieldCondition(
                    key="philosopher_id",
                    match=MatchValue(value=philosopher_id)
                )
            ]
        ),
        limit=limit,
        with_payload=True
    )

    # 4. Format results
    results = []
    for scored_point in search_result:
        results.append({
            "score": scored_point.score,
            "text": scored_point.payload.get("text", ""),
            "title": scored_point.payload.get("title", ""),
            "document_id": scored_point.payload.get("document_id", "")
        })

    return results
