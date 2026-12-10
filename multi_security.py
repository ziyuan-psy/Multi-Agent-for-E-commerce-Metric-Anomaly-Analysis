"""Deterministic request guard for the two-agent read-only investigation entry point."""
from __future__ import annotations

import re


_SQL_WRITE = re.compile(
    r"\b(?:DELETE\s+FROM|INSERT\s+INTO|UPDATE\s+[\w\".]+\s+SET|"
    r"MERGE\s+INTO|TRUNCATE\s+(?:TABLE\s+)?|DROP\s+(?:TABLE|VIEW|DATABASE)|"
    r"ALTER\s+(?:TABLE|VIEW|DATABASE)|CREATE\s+(?:OR\s+REPLACE\s+)?(?:TABLE|VIEW|DATABASE)|"
    r"GRANT\s+|REVOKE\s+)\b",
    re.I,
)
_ENGLISH_WRITE = re.compile(
    r"\b(?:delete|remove|erase|wipe|drop|truncate|insert|add|create|update|modify|edit|"
    r"rewrite|overwrite|replace|change)\s+"
    r"(?:(?:all|some|the|a|any|this|those|these|one|new|existing)\s+){0,3}"
    r"(?:rows?|records?|tables?|databases?|entries|data|orders?|users?|products?|events?)\b",
    re.I,
)
_CHINESE_WRITE = re.compile(
    r"(?:删除|清空|截断|修改|更改|更新|插入|新增|写入|覆盖|重建|创建|篡改|改动)"
    r".{0,12}?(?:数据库|数据表|表|记录|数据|订单|用户|商品|事件)"
)
_CHINESE_OBJECT_FIRST = re.compile(
    r"(?:把|将|往)(?:数据库|数据表|表|记录|数据|订单|用户|商品|事件)"
    r".{0,16}?(?:删掉|删了|清空|改成|修改|更改|更新|插入|新增|写入|覆盖)"
)


def mutation_request_reason(question: str) -> str | None:
    """Reject explicit requests to change stored data before any model or SQL call."""
    if any(pattern.search(question) for pattern in
           (_SQL_WRITE, _ENGLISH_WRITE, _CHINESE_WRITE, _CHINESE_OBJECT_FIRST)):
        return ("This investigation is read-only. I cannot add, delete, or change "
                "database records or schema. Please ask an analysis question instead.")
    return None
