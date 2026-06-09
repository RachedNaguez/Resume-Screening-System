import numpy as np

_model = None


def _get_model():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


def embed_text(text: str) -> np.ndarray:
    return _get_model().encode(text, normalize_embeddings=True)


def semantic_similarity(text_a: str, text_b: str) -> float:
    emb_a = embed_text(text_a)
    emb_b = embed_text(text_b)
    return float(np.dot(emb_a, emb_b))


def rank_resumes_by_semantic(resumes: dict[str, str], jd_text: str) -> list[tuple[str, float]]:
    jd_emb = embed_text(jd_text)
    results = []
    for name, text in resumes.items():
        sim = semantic_similarity(text, jd_text)
        results.append((name, round(sim * 100, 2)))
    results.sort(key=lambda x: x[1], reverse=True)
    return results
