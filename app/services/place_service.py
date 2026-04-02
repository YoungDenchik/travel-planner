from typing import Optional

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.config import MAX_PLACES_PER_PROJECT
from app.external.artic_client import get_artwork
from app.models.place import Place
from app.models.project import Project, ProjectStatus
from app.schemas.place import PlaceCreate, PlaceUpdate
from app.services.project_service import get_project


def _fetch_and_validate_artwork(external_id: int) -> dict:
    artwork = get_artwork(external_id)
    if not artwork:
        raise HTTPException(
            status_code=422,
            detail=f"Artwork ID {external_id} not found in the Art Institute of Chicago API.",
        )
    return artwork


def _get_place_or_404(db: Session, project_id: int, place_id: int) -> Place:
    place = (
        db.query(Place)
        .filter(Place.id == place_id, Place.project_id == project_id)
        .first()
    )
    if not place:
        raise HTTPException(status_code=404, detail="Place not found in this project.")
    return place


def _sync_project_status(db: Session, project: Project) -> None:
    """Mark project completed when all places are visited; active otherwise."""
    all_places = db.query(Place).filter(Place.project_id == project.id).all()
    if all_places and all(p.visited for p in all_places):
        project.status = ProjectStatus.completed
    else:
        project.status = ProjectStatus.active


def add_place(db: Session, project_id: int, data: PlaceCreate) -> Place:
    project = get_project(db, project_id)

    current_count = (
        db.query(Place).filter(Place.project_id == project_id).count()
    )
    if current_count >= MAX_PLACES_PER_PROJECT:
        raise HTTPException(
            status_code=400,
            detail=f"A project cannot have more than {MAX_PLACES_PER_PROJECT} places.",
        )

    existing = (
        db.query(Place)
        .filter(Place.project_id == project_id, Place.external_id == data.external_id)
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=409,
            detail="This place is already in the project.",
        )

    artwork = _fetch_and_validate_artwork(data.external_id)

    place = Place(
        project_id=project_id,
        external_id=data.external_id,
        title=artwork["title"],
    )
    db.add(place)
    db.commit()
    db.refresh(place)
    return place


def list_places(
    db: Session,
    project_id: int,
    page: int = 1,
    size: int = 20,
    visited: Optional[bool] = None,
) -> tuple[list[Place], int]:
    get_project(db, project_id)  # Ensures project exists
    query = db.query(Place).filter(Place.project_id == project_id)
    if visited is not None:
        query = query.filter(Place.visited == visited)
    total = query.count()
    items = query.offset((page - 1) * size).limit(size).all()
    return items, total


def get_place(db: Session, project_id: int, place_id: int) -> Place:
    get_project(db, project_id)  # Ensures project exists
    return _get_place_or_404(db, project_id, place_id)


def update_place(db: Session, project_id: int, place_id: int, data: PlaceUpdate) -> Place:
    project = get_project(db, project_id)
    place = _get_place_or_404(db, project_id, place_id)

    updates = data.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(place, field, value)

    _sync_project_status(db, project)
    db.commit()
    db.refresh(place)
    return place
