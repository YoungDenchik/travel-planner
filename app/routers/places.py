from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.auth import require_auth
from app.database import get_db
from app.schemas.pagination import Page
from app.schemas.place import PlaceCreate, PlaceResponse, PlaceUpdate
from app.services import place_service

router = APIRouter(
    prefix="/projects/{project_id}/places",
    tags=["places"],
    dependencies=[Depends(require_auth)],
)


@router.post("", response_model=PlaceResponse, status_code=status.HTTP_201_CREATED)
def add_place(project_id: int, body: PlaceCreate, db: Session = Depends(get_db)):
    return place_service.add_place(db, project_id, body)


@router.get("", response_model=Page[PlaceResponse])
def list_places(
    project_id: int,
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Items per page"),
    visited: Optional[bool] = Query(None, description="Filter by visited status"),
    db: Session = Depends(get_db),
):
    items, total = place_service.list_places(
        db, project_id, page=page, size=size, visited=visited
    )
    return Page.build(items=items, total=total, page=page, size=size)


@router.get("/{place_id}", response_model=PlaceResponse)
def get_place(project_id: int, place_id: int, db: Session = Depends(get_db)):
    return place_service.get_place(db, project_id, place_id)


@router.patch("/{place_id}", response_model=PlaceResponse)
def update_place(
    project_id: int, place_id: int, body: PlaceUpdate, db: Session = Depends(get_db)
):
    return place_service.update_place(db, project_id, place_id, body)
