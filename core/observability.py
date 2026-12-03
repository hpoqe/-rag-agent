# 日志与状态持久化
import json, time, os

TRACE_FILE = "trace.jsonl"
PENDING_DIR = "data/pending"

def _log(trace_id: str, step: int, event: str, payload: dict):
    os.makedirs(os.path.dirname(TRACE_FILE) or ".", exist_ok=True)
    rec = {"ts": round(time.time(), 3), "trace_id": trace_id, "step": step, "event": event}
    rec.update(payload)
    with open(TRACE_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False, default=str) + "\n")

def _save_pending(trace_id: str, msgs: list, queue: list):
    os.makedirs(PENDING_DIR, exist_ok=True)
    filepath = os.path.join(PENDING_DIR, f"pending_{trace_id}.json")
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump({"msgs": msgs, "queue": queue}, f, ensure_ascii=False, indent=2)