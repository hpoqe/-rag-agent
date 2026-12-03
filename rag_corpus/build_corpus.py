#!/usr/bin/env python3
"""
把 DuReader demo (MRC 格式) 转换成 RAG 可用的语料结构:
  - documents.jsonl : 文档库, 一个段落一个 chunk, 带完整元数据
  - eval_set.jsonl  : 评测集, query + 参考答案 + 相关文档 id
  - manifest.json   : 语料统计与字段说明

用法:
  python build_corpus.py
"""
import json
import re
import hashlib
from pathlib import Path

BASE = Path(__file__).parent
RAW_DIR = BASE / "raw_dureader_demo"
OUT_DIR = BASE / "processed"
OUT_DIR.mkdir(exist_ok=True)

# chunk 策略: 段落按长度再做二次切分
CHUNK_MAX_CHARS = 500
CHUNK_OVERLAP = 60


def stable_id(text: str, prefix: str) -> str:
    h = hashlib.md5(text.encode("utf-8")).hexdigest()[:12]
    return f"{prefix}_{h}"


def split_long_paragraph(text: str, max_chars: int, overlap: int):
    """按句子边界切分长段落, 控制块大小并保留重叠."""
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []
    if len(text) <= max_chars:
        return [text]

    sentences = re.split(r"(?<=[。！？.!?])", text)
    chunks, cur = [], ""
    for sent in sentences:
        if len(cur) + len(sent) <= max_chars:
            cur += sent
        else:
            if cur.strip():
                chunks.append(cur.strip())
            # 重叠: 取上一块末尾 overlap 个字符
            tail = cur[-overlap:] if len(cur) > overlap else ""
            cur = tail + sent
    if cur.strip():
        chunks.append(cur.strip())
    return chunks


def iter_samples(files):
    for fp in files:
        with open(fp, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    yield json.loads(line)


def main():
    files = [RAW_DIR / "search.train.json", RAW_DIR / "search.dev.json"]
    files = [f for f in files if f.exists()]
    if not files:
        raise SystemExit("未找到原始文件, 请先下载 demo 数据到 raw_dureader_demo/")

    docs = []       # 文档库
    eval_set = []   # 评测集
    seen_doc = set()

    for idx, sample in enumerate(iter_samples(files)):
        qid = sample.get("question_id", f"q_{idx}")
        question = sample.get("question", "")
        question_type = sample.get("question_type", "")
        fact_or_opinion = sample.get("fact_or_opinion", "")
        answers = sample.get("answers", []) or []
        fake_answers = sample.get("fake_answers", []) or []

        # 正确答案: 优先用 fake_answers (原始答案文本), 否则用 answers
        gold_answers = fake_answers or answers
        if not gold_answers:
            continue

        # --- 文档库: 段落切块 ---
        rel_doc_ids = []
        for doc in sample.get("documents", []):
            title = doc.get("title", "")
            doc_id = stable_id(title, "doc")
            rel_doc_ids.append(doc_id)

            if doc_id in seen_doc:
                continue
            seen_doc.add(doc_id)

            is_selected = doc.get("is_selected", 0)
            most_related_para = doc.get("most_related_para", -1)
            bs_rank_pos = doc.get("bs_rank_pos", -1)

            for p_idx, para in enumerate(doc.get("paragraphs", [])):
                if not para or not para.strip():
                    continue
                for c_idx, chunk in enumerate(split_long_paragraph(
                    para, CHUNK_MAX_CHARS, CHUNK_OVERLAP
                )):
                    docs.append({
                        "chunk_id": stable_id(doc_id + str(p_idx) + str(c_idx) + chunk[:50], "ck"),
                        "doc_id": doc_id,
                        "title": title,
                        "text": chunk,
                        "para_index": p_idx,
                        "chunk_index": c_idx,
                        "is_selected": is_selected,
                        "most_related_para": most_related_para,
                        "source_rank": bs_rank_pos,
                        # 元数据: 支撑过滤与溯源
                        "metadata": {
                            "source": "DuReader-2.0-demo",
                            "question_id": qid,
                            "question_type": question_type,
                            "fact_or_opinion": fact_or_opinion,
                            "split": "train" if "train" in str(files[0]) else "dev",
                        },
                    })

        # --- 评测集 ---
        eval_set.append({
            "query_id": qid,
            "query": question,
            "answers": [str(a) for a in gold_answers],
            "reference_doc_ids": list(dict.fromkeys(rel_doc_ids)),
            "question_type": question_type,
            "fact_or_opinion": fact_or_opinion,
        })

    # 写出
    with open(OUT_DIR / "documents.jsonl", "w", encoding="utf-8") as f:
        for d in docs:
            f.write(json.dumps(d, ensure_ascii=False) + "\n")

    with open(OUT_DIR / "eval_set.jsonl", "w", encoding="utf-8") as f:
        for e in eval_set:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")

    manifest = {
        "source_dataset": "DuReader 2.0 (demo split)",
        "source_url": "https://github.com/baidu/DuReader/tree/master/DuReader-2.0",
        "license": "DuReader Custom / Apache 2.0 (see repo LICENSE)",
        "raw_files": [f.name for f in files],
        "num_documents": len(seen_doc),
        "num_chunks": len(docs),
        "num_queries": len(eval_set),
        "chunk_strategy": {
            "max_chars": CHUNK_MAX_CHARS,
            "overlap_chars": CHUNK_OVERLAP,
            "split_on": "sentence boundary",
        },
        "eval_tags": {
            "question_type": sorted({e["question_type"] for e in eval_set if e["question_type"]}),
            "fact_or_opinion": sorted({e["fact_or_opinion"] for e in eval_set if e["fact_or_opinion"]}),
        },
        "fields": {
            "documents.jsonl": ["chunk_id", "doc_id", "title", "text", "para_index",
                                "chunk_index", "is_selected", "metadata"],
            "eval_set.jsonl": ["query_id", "query", "answers", "reference_doc_ids",
                               "question_type", "fact_or_opinion"],
        },
    }
    with open(OUT_DIR / "manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
