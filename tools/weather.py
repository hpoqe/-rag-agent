# 天气工具
from core.registry import tool

@tool("get_weather", "查询指定城市的实时天气", {
    "type": "object",
    "properties": {"city": {"type": "string", "description": "城市名"}},
    "required": ["city"],
})
def get_weather(city: str) -> str:
    db = {"北京": "晴，28°C", "上海": "多云，32°C"}
    return db.get(city, f"没有 {city} 的数据")