# -rag-agent

工业级 RAG 系统的设计与语料基线。

> 仓库初始提交：`第一次提交  最简单agent版本`

## 目录结构

```
├── RAG-系统设计与排障手册.md      # 唯一事实源：设计说明 + 决策日志 + 排障手册
└── rag_corpus/
    ├── README.md                  # 语料来源、许可、格式说明
    ├── build_corpus.py            # MRC -> RAG 语料转换脚本
    ├── raw_dureader_demo/         # DuReader 2.0 demo 原始数据
    │   ├── search.train.json
    │   └── search.dev.json
    └── processed/
        ├── documents.jsonl        # 886 篇文档 / 7964 个 chunk
        ├── eval_set.jsonl         # 195 条评测 query（含答案与相关文档 ID）
        └── manifest.json          # 统计与字段说明
```

## 语料来源

百度 **DuReader 2.0 demo** 分片（Apache 2.0），从 GitHub raw 下载。
每个问题带 5 篇真实网页文档、段落结构、人工答案，以及
`question_type` × `fact_or_opinion` 分层标签，可同时用作知识库和评测集。

## 使用约定

与 AI 协作时，把《RAG-系统设计与排障手册》全文贴入或作为附件，并说明：

> 基于这份手册工作。改动前先输出计划并指出会影响哪些小节；
> 改完同步更新第 7 节；参数标"待验证"的地方要么说明验证方法要么明说没验证。

## 注意

- 语料来自真实搜索数据，含少量不适宜的 query（如涉及自伤的问题），仅用于本地技术研究，对外演示前需过滤。
- `RAG-系统设计与排障手册.md` 中的 chunk 参数（500/60）是未验证起点，需先用评测集跑出基线再回填。
