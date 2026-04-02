import secrets

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials

from app.config import AUTH_PASSWORD, AUTH_USERNAME

security = HTTPBasic()


def require_auth(credentials: HTTPBasicCredentials = Depends(security)) -> str:
    """FastAPI dependency that enforces HTTP Basic Auth on any route it is applied to."""
    valid_username = secrets.compare_digest(
        credentials.username.encode(), AUTH_USERNAME.encode()
    )
    valid_password = secrets.compare_digest(
        credentials.password.encode(), AUTH_PASSWORD.encode()
    )
    if not (valid_username and valid_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials.",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username
