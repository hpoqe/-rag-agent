# 检索与相似度计算
import numpy as np
from rag.loader import KNOWLEDGE_BASE
from rag.embedder import get_embedding

def search(query: str) -> str:
    if not KNOWLEDGE_BASE: return "知识库为空，请先建库。"
    q_vec = get_embedding(query)
    scores = [(np.dot(q_vec, item["vector"]) / (np.linalg.norm(q_vec) * np.linalg.norm(item["vector"])), item["text"]) for item in KNOWLEDGE_BASE]
    scores.sort(key=lambda x: x[0], reverse=True)
    return "\n---\n".join([text for _, text in scores[:2]])