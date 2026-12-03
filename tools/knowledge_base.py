# RAG 检索工具封装
from core.registry import tool
from rag.retriever import search

@tool("search_knowledge_base", "当用户询问专业RAG排障问题时，必须使用此工具", {
    "type": "object",
    "properties": {"query": {"type": "string"}},
    "required": ["query"],
})
def search_knowledge_base(query: str) -> str:
    return search(query)