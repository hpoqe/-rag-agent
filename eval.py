import json
from rag.retriever import search
from core.agent import run_loop

def eval_rag_case(question, expected_keywords, trace_id="eval-rag"):
    """结果层 + 检索关键词命中"""
    context = search(question)
    hit = all(kw in context for kw in expected_keywords)
    return {"question": question, "context_hit": hit, "passed": hit}

def eval_agent_trajectory(question, expected_tools, trace_id="eval-agent"):
    """运行一次 Agent，然后检查轨迹"""
    res = run_loop([{"role": "user", "content": question}], trace_id)
    # 从 trace.jsonl 中读取该 trace_id 的工具调用序列
    tool_calls = []
    with open("trace.jsonl", "r", encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            if rec.get("trace_id") == trace_id and rec.get("event") == "model_tool_calls":
                tool_calls += [tc["function"]["name"] for tc in rec.get("raw", [])]

    missing = [t for t in expected_tools if t not in tool_calls]
    unexpected = [t for t in tool_calls if t not in expected_tools]
    return {
        "question": question,
        "tool_calls": tool_calls,
        "missing": missing,
        "unexpected": unexpected,
        "passed": len(missing) == 0 and len(unexpected) == 0,
        "final_status": res.get("status"),
    }

if __name__ == "__main__":
    # RAG 用例
    rag_cases = [
        {"question": "RAG系统检索不到文档怎么排障？", "expected_keywords": ["向量模型", "切块"]},
    ]
    for c in rag_cases:
        print(eval_rag_case(**c))

    # Agent 轨迹用例
    agent_cases = [
        {"question": "北京天气怎么样", "expected_tools": ["get_weather"]},
        {"question": "RAG排障手册里说了什么", "expected_tools": ["search_knowledge_base"]},
    ]
    for c in agent_cases:
        print(eval_agent_trajectory(**c))