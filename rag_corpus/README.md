# RAG 起步语料库（DuReader 2.0 demo）

为中文 RAG 练手准备的公开语料，已转换成可直接建索引的格式。

## 数据来源

- **数据集**：DuReader 2.0 demo（百度公开的中文机器阅读理解数据集）
- **主页**：https://github.com/baidu/DuReader/tree/master/DuReader-2.0
- **论文**：https://www.aclweb.org/anthology/W18-2605.pdf
- **许可**：仓库标注 Apache 2.0（详见 `DuReader-2.0/LICENSE`）；部分数据源自百度搜索/百度知道，仅用于研究学习
- **内容提示**：真实搜索数据可能包含不适宜的问题（如涉及自伤的 query）。数据仅用于本地技术研究，请勿用于对外演示或产品；如需对外，先过滤敏感样本
- **下载方式**：demo 分片通过 GitHub raw 直连下载；全量包见下方

## 目录结构

```
rag_corpus/
├── README.md                    # 本文件
├── build_corpus.py              # 转换脚本（可复现）
├── raw_dureader_demo/           # 原始数据
│   ├── search.train.json        # 100 条问题
│   └── search.dev.json          # 100 条问题
└── processed/                   # 转换后的 RAG 语料
    ├── documents.jsonl          # 文档库：7964 个 chunk
    ├── eval_set.jsonl           # 评测集：195 条 query
    └── manifest.json            # 统计与字段说明
```

## 数据规模

| 项目 | 数值 |
|---|---|
| 原始问题数 | 200（train 100 + dev 100） |
| 去重文档数 | 886 |
| chunk 数 | 7964（500 字符上限，60 字符重叠，按句子边界切） |
| 评测 query 数 | 195 |
| 分层标签 | question_type: DESCRIPTION / ENTITY / YES_NO；fact_or_opinion: FACT / OPINION |

## 数据格式

**documents.jsonl**（一行一个 chunk）：
```json
{
  "chunk_id": "ck_xxxx",
  "doc_id": "doc_xxxx",
  "title": "文档标题",
  "text": "切块正文",
  "para_index": 0,
  "chunk_index": 0,
  "is_selected": 1,
  "metadata": {
    "source": "DuReader-2.0-demo",
    "question_id": "...",
    "question_type": "DESCRIPTION",
    "fact_or_opinion": "FACT"
  }
}
```

**eval_set.jsonl**（一行一个评测问题）：
```json
{
  "query_id": "...",
  "query": "微信分享链接打开app",
  "answers": ["人工答案1", "人工答案2"],
  "reference_doc_ids": ["doc_xxx", "doc_yyy"],
  "question_type": "DESCRIPTION",
  "fact_or_opinion": "FACT"
}
```

## 复现 / 修改

```bash
# 改 chunk 策略后重新生成
# 编辑 build_corpus.py 顶部的 CHUNK_MAX_CHARS / CHUNK_OVERLAP
python build_corpus.py
```

## 升级到全量数据

demo 只用于跑通流程。稳定后换成全量包（1.4 GB），转换流程不变：

```bash
wget https://dataset-bj.cdn.bcebos.com/dureader/dureader_raw.zip
# 解压后把 JSON 文件放进 raw_dureader_demo/，调整 build_corpus.py 的文件列表
```

## 与 RAG 手册的关系

本语料对应 `RAG-系统设计与排障手册.md` 的第 2 节（语料治理）和第 4 节（评测集）。
所有基于此语料的实验结论，请回填到那份手册里，保持"单一事实源"。
