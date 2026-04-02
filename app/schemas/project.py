from datetime import date
from typing import Optional

from pydantic import BaseModel, Field

from app.models.project import ProjectStatus
from app.schemas.place import PlaceResponse


class PlaceInProjectCreate(BaseModel):
    external_id: int = Field(..., gt=0)


class ProjectCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    start_date: Optional[date] = None
    places: Optional[list[PlaceInProjectCreate]] = None


class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    start_date: Optional[date] = None


class ProjectResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    start_date: Optional[date]
    status: ProjectStatus

    model_config = {"from_attributes": True}


class ProjectDetailResponse(ProjectResponse):
    places: list[PlaceResponse] = []
