from litellm import embedding
import os

async def get_embeddings(texts: list[str], model: str = "text-embedding-ada-002") -> list[list[float]]:
    """
    Generate embeddings for a list of texts.
    Using litellm to support multiple providers (OpenAI, Gemini, etc.) based on the model string.
    """
    response = await embedding(
        model=model,
        input=texts
    )
    # Extract embeddings from litellm response
    return [data["embedding"] for data in response["data"]]
