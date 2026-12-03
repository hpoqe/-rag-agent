# 文档读取与切块
import os
from rag.embedder import get_embedding

# 把加载好的数据存在内存里
KNOWLEDGE_BASE = []

def build_index(corpus_dir="data/rag_corpus"):
    print("📚 正在读取本地文档建立知识库...")
    if not os.path.exists(corpus_dir):
        os.makedirs(corpus_dir)
        with open(os.path.join(corpus_dir, "test.md"), "w", encoding="utf-8") as f:
            f.write("# 测试手册\n\nRAG检索失败时，请检查向量模型是否加载。")

    for file in os.listdir(corpus_dir):
        if file.endswith(".md"):
            with open(os.path.join(corpus_dir, file), "r", encoding="utf-8") as f:
                content = f.read()
                for i in range(0, len(content), 300):
                    chunk = content[i:i+300]
                    if chunk.strip():
                        KNOWLEDGE_BASE.append({"text": chunk, "vector": get_embedding(chunk)})
    print(f"✅ 建库完成，共加载 {len(KNOWLEDGE_BASE)} 个文本块。\n")