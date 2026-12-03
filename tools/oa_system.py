# 出差申请工具
from core.registry import tool

@tool("submit_request", "提交出差申请到OA系统", {
    "type": "object",
    "properties": {"city": {"type": "string"}, "days": {"type": "integer"}},
    "required": ["city", "days"],
}, risk="confirm")
def submit_request(city: str, days: int) -> str:
    return f"✅ 已成功提交 OA：{city} {days} 天"