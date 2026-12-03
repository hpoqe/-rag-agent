# 向量化封装
from openai import OpenAI

client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
EMBED_MODEL = "nomic-embed-text"

def get_embedding(text: str) -> list:
    res = client.embeddings.create(model=EMBED_MODEL, input=text)
    return res.data[0].embedding