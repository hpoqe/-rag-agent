import json
from openai import OpenAI
from core.registry import TOOLS
from core.observability import _log, _save_pending

client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
CHAT_MODEL = "qwen2.5:7b"

def run_loop(msgs: list, trace_id: str, queue: list = None, approved_id: str = None, max_steps: int = 5) -> dict:
    queue = list(queue or [])
    
    if not msgs or msgs[0].get("role") != "system":
        msgs.insert(0, {"role": "system", "content": "你是一个智能助手。必须优先使用工具获取真实信息，严禁凭空猜测。"})

    for step in range(max_steps):
        while queue:
            item = queue[0]
            t = TOOLS.get(item["name"])
            
            if t is None:
                msgs.append({"role": "tool", "tool_call_id": item["id"], "content": f"错误：不存在工具 {item['name']}"})
                queue.pop(0)
                continue

            if t.risk == "confirm" and item["id"] != approved_id:
                _save_pending(trace_id, msgs, queue)
                _log(trace_id, step, "pending", {"name": item["name"], "args": item["args"]})
                return {"status": "pending_approval", "trace_id": trace_id, "tool": item["name"], "args": item["args"], "hint": f"⚠️ 需要审批！运行: python main.py --approve {trace_id}"}
            
            try:
                out = t.func(**item["args"])
            except Exception as e:
                out = f"执行报错: {e}"
                
            _log(trace_id, step, "tool_result", {"name": item["name"], "result": out})
            msgs.append({"role": "tool", "tool_call_id": item["id"], "content": str(out)})
            queue.pop(0)

        try:
            r = client.chat.completions.create(
                model=CHAT_MODEL, messages=msgs,
                tools=[{"type": "function", "function": {"name": t.name, "description": t.description, "parameters": t.parameters}} for t in TOOLS.values()],
                stream=False
            )
        except Exception as e:
            return {"status": "error", "message": f"模型调用失败: {e}"}

        m = r.choices[0].message
        
        if not m.tool_calls:
            _log(trace_id, step, "final_answer", {"content": m.content})
            return {"status": "success", "answer": m.content}

        msgs.append(m.model_dump())
        safe_calls = [tc.model_dump() for tc in m.tool_calls]
        _log(trace_id, step, "model_tool_calls", {"raw": safe_calls})
        
        for tc in m.tool_calls:
            try:
                args = json.loads(tc.function.arguments)
                queue.append({"id": tc.id, "name": tc.function.name, "args": args})
            except json.JSONDecodeError:
                msgs.append({"role": "tool", "tool_call_id": tc.id, "content": f"参数格式错误，请重试。你输出了: {tc.function.arguments}"})

    return {"status": "error", "message": "达到最大循环次数"}