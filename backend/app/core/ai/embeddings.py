"""Geração de embeddings, usada na ingestão (chunks) e na busca (perguntas)."""

from app.config.settings import get_settings
from app.core.ai.clients import get_embedding_client

BATCH_SIZE = 64


async def embed_texts(texts: list[str]) -> list[list[float]]:
    """Gera um vetor para cada texto, mantendo a ordem da entrada."""
    if not texts:
        return []

    client = get_embedding_client()
    model = get_settings().embedding_model
    vectors: list[list[float]] = []

    for start in range(0, len(texts), BATCH_SIZE):
        batch = texts[start : start + BATCH_SIZE]
        response = await client.embeddings.create(model=model, input=batch)
        ordered = sorted(response.data, key=lambda item: item.index)
        vectors.extend(item.embedding for item in ordered)

    return vectors


async def embed_query(text: str) -> list[float]:
    """Gera o vetor de uma única pergunta."""
    [vector] = await embed_texts([text])
    return vector
