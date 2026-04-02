import math
from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class Page(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    size: int
    pages: int

    @classmethod
    def build(cls, items: list, total: int, page: int, size: int) -> "Page":
        pages = math.ceil(total / size) if total > 0 else 1
        return cls(items=items, total=total, page=page, size=size, pages=pages)
