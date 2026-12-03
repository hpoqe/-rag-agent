# 工具注册器
from dataclasses import dataclass
from typing import Any, Callable

@dataclass
class Tool:
    name: str
    description: str
    parameters: dict
    func: Callable[..., Any]
    risk: str = "auto"

TOOLS: dict = {}

def tool(name: str, description: str, parameters: dict, risk: str = "auto"):
    def deco(fn):
        TOOLS[name] = Tool(name, description, parameters, fn, risk)
        return fn
    return deco