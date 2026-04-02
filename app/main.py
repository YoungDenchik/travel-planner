from fastapi import FastAPI

from app.database import engine
from app.models import Base  # Imports all models so tables are registered
from app.routers import places, projects

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Travel Planner API",
    description="Manage travel projects and places from the Art Institute of Chicago.",
    version="1.0.0",
    redirect_slashes=False,
)

app.include_router(projects.router)
app.include_router(places.router)


@app.get("/health", tags=["health"])
def health():
    return {"status": "ok"}
