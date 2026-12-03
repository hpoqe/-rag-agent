# 程序唯一入口
import sys, json, uuid, os
from core.agent import run_loop
from rag.loader import build_index
from core.observability import PENDING_DIR

# 【关键】：导入工具模块，触发装饰器，将工具注册进 TOOLS
import tools.weather
import tools.oa_system
import tools.knowledge_base

def main():
    trace_id = str(uuid.uuid4())[:8]
    
    if len(sys.argv) > 2 and sys.argv[1] == "--approve":
        tid = sys.argv[2]
        filepath = os.path.join(PENDING_DIR, f"pending_{tid}.json")
        if not os.path.exists(filepath):
            print(f"❌ 找不到待审批记录: {filepath}")
            return
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        print(f"[*] 恢复 Trace ID: {tid}，正在执行审批动作...")
        approved_id = data["queue"][0]["id"]
        res = run_loop(data["msgs"], tid, data["queue"], approved_id=approved_id)
        os.remove(filepath)
    
    elif len(sys.argv) > 1 and not sys.argv[1].startswith("--"):
        query = " ".join(sys.argv[1:])
        print(f"[*] 新任务 ({trace_id}): {query}")
        build_index() # 启动时建库
        res = run_loop([{"role": "user", "content": query}], trace_id)
    else:
        print("用法: \n 1. python main.py \"北京天气怎么样\" \n 2. python main.py --approve <trace_id>")
        return

    print("\n--- 最终结果 ---")
    print(json.dumps(res, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()