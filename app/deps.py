from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, Query

from app.config import settings

@dataclass
class PaginationParams:
    limit: int
    offset: int

def get_pagination(
    limit: Annotated[
        int,
        Query(
            ge=1,
            le=settings.page_size_max,
            description=f"Max items to return (1–{settings.page_size_max})",
        ),
    ] = 20,
    offset: Annotated[
        int,
        Query(ge=0, description="Number of items to skip"),
    ] = 0,
) -> PaginationParams:
    return PaginationParams(limit=limit, offset=offset)


PaginationDep = Annotated[PaginationParams, Depends(get_pagination)]