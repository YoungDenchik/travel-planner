from typing import Optional

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.config import MAX_PLACES_PER_PROJECT
from app.external.artic_client import get_artwork
from app.models.place import Place
from app.models.project import Project, ProjectStatus
from app.schemas.project import ProjectCreate, ProjectUpdate


def _fetch_and_validate_artwork(external_id: int) -> dict:
    artwork = get_artwork(external_id)
    if not artwork:
        raise HTTPException(
            status_code=422,
            detail=f"Artwork ID {external_id} not found in the Art Institute of Chicago API.",
        )
    return artwork


def create_project(db: Session, data: ProjectCreate) -> Project:
    places_input = data.places or []

    if len(places_input) > MAX_PLACES_PER_PROJECT:
        raise HTTPException(
            status_code=400,
            detail=f"A project cannot have more than {MAX_PLACES_PER_PROJECT} places.",
        )

    # Detect duplicates within the request itself
    external_ids = [p.external_id for p in places_input]
    if len(external_ids) != len(set(external_ids)):
        raise HTTPException(
            status_code=400,
            detail="Duplicate external place IDs in the request.",
        )

    # Validate all places with the external API before touching the DB
    artworks: dict[int, dict] = {}
    for p in places_input:
        artworks[p.external_id] = _fetch_and_validate_artwork(p.external_id)

    project = Project(
        name=data.name,
        description=data.description,
        start_date=data.start_date,
        status=ProjectStatus.active,
    )
    db.add(project)
    db.flush()  # Populate project.id before inserting places

    for p in places_input:
        place = Place(
            project_id=project.id,
            external_id=p.external_id,
            title=artworks[p.external_id]["title"],
        )
        db.add(place)

    db.commit()
    db.refresh(project)
    return project


def list_projects(
    db: Session,
    page: int = 1,
    size: int = 20,
    status: Optional[ProjectStatus] = None,
) -> tuple[list[Project], int]:
    query = db.query(Project)
    if status is not None:
        query = query.filter(Project.status == status)
    total = query.count()
    items = query.offset((page - 1) * size).limit(size).all()
    return items, total


def get_project(db: Session, project_id: int) -> Project:
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found.")
    return project


def update_project(db: Session, project_id: int, data: ProjectUpdate) -> Project:
    project = get_project(db, project_id)

    updates = data.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(project, field, value)

    db.commit()
    db.refresh(project)
    return project


def delete_project(db: Session, project_id: int) -> None:
    project = get_project(db, project_id)

    has_visited = (
        db.query(Place)
        .filter(Place.project_id == project_id, Place.visited.is_(True))
        .first()
    )
    if has_visited:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete a project that has visited places.",
        )

    db.delete(project)
    db.commit()
