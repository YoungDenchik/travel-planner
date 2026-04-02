from typing import Optional

from pydantic import BaseModel, Field


class PlaceCreate(BaseModel):
    external_id: int = Field(..., gt=0)


class PlaceUpdate(BaseModel):
    notes: Optional[str] = None
    visited: Optional[bool] = None


class PlaceResponse(BaseModel):
    id: int
    project_id: int
    external_id: int
    title: str
    notes: Optional[str]
    visited: bool

    model_config = {"from_attributes": True}
