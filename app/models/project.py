import enum

from sqlalchemy import Column, Date, Enum, Integer, String
from sqlalchemy.orm import relationship

from app.database import Base


class ProjectStatus(str, enum.Enum):
    active = "active"
    completed = "completed"


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(String, nullable=True)
    start_date = Column(Date, nullable=True)
    status = Column(
        Enum(ProjectStatus),
        default=ProjectStatus.active,
        nullable=False,
    )

    places = relationship(
        "Place",
        back_populates="project",
        cascade="all, delete-orphan",
    )
