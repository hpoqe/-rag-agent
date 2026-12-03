import os

# 定义所有的目录结构
dirs = [
    "core",
    "rag",
    "tools",
    "data/rag_corpus",
    "data/pending"
]

# 定义需要生成的文件及初始内容
files = {
    "main.py": "# 程序唯一入口\n",
    ".gitignore": "__pycache__/\n*.pyc\ntrace.jsonl\npending_*.json\n.env\n",
    "requirements.txt": "openai\nnumpy\n",
    "README.md": "# Industrial RAG Agent\n",
    "core/__init__.py": "",
    "core/agent.py": "# ReAct 循环与主逻辑\n",
    "core/observability.py": "# 日志与状态持久化\n",
    "core/registry.py": "# 工具注册器\n",
    "rag/__init__.py": "",
    "rag/loader.py": "# 文档读取与切块\n",
    "rag/embedder.py": "# 向量化封装\n",
    "rag/retriever.py": "# 检索与相似度计算\n",
    "tools/__init__.py": "",
    "tools/weather.py": "# 天气工具\n",
    "tools/oa_system.py": "# 出差申请工具\n",
    "tools/knowledge_base.py": "# RAG 检索工具封装\n"
}

def create_scaffold():
    print("🚀 开始生成工程骨架...")
    
    # 1. 创建目录
    for d in dirs:
        os.makedirs(d, exist_ok=True)
        print(f"📁 创建目录: {d}")
        
    # 2. 创建文件
    for fpath, content in files.items():
        with open(fpath, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"📄 创建文件: {fpath}")
        
    print("\n✅ 工程骨架生成完毕！请把你的 RAG-系统设计与排障手册.md 移动到 data/rag_corpus/ 目录下。")

if __name__ == "__main__":
    create_scaffold()