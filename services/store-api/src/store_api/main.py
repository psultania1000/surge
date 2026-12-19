import logging
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from store_api.database import get_db
from store_api.metrics import MetricsMiddleware

logger = logging.getLogger("uvicorn.error")

app = FastAPI(title="Surge store API")
app.add_middleware(MetricsMiddleware)


@app.get("/health")
def health() -> dict[str, str]:
    """The process is up. Checks nothing else, so a database outage doesn't restart the API."""
    return {"status": "ok"}


@app.get("/ready")
def ready(db: Annotated[Session, Depends(get_db)]) -> dict[str, str]:
    """The API can serve traffic, which means it can reach the database."""
    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError as error:
        logger.warning("database not reachable: %s", type(error).__name__)
        raise HTTPException(status_code=503, detail="database not reachable") from error
    return {"status": "ready"}


@app.get("/metrics", include_in_schema=False)
def metrics() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
