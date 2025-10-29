# utils/pagination.py
from typing import Any
from sqlalchemy.orm import Query

def paginate_query(query: Query, page: int = 1, page_size: int = 10) -> dict[str, Any]:
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return {"total": total, "payments": items}
