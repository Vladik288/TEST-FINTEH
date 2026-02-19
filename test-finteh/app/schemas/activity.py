from __future__ import annotations

from typing import Optional

from pydantic import BaseModel


class ActivityResponse(BaseModel):
    id: int
    name: str
    parent_id: Optional[int] = None

    model_config = {"from_attributes": True}


class ActivityTreeResponse(BaseModel):
    id: int
    name: str
    children: list[ActivityTreeResponse] = []

    model_config = {"from_attributes": True}
