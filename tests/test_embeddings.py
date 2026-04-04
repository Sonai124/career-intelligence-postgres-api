from app.services.embeddings import SentenceTransformerEmbedder


def test_embedder_can_be_disabled_explicitly():
    embedder = SentenceTransformerEmbedder(enabled=False)
    assert embedder.is_enabled is False
    assert embedder.is_available is False
    assert embedder.similarity("resume", "job") is None
