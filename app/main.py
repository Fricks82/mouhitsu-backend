from typing import Annotated

from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.routers import histories, works

Base.metadata.create_all(bind=engine)

app = FastAPI(title='mouhitsu API')

app.include_router(works.router)
app.include_router(histories.router)


@app.get('/')
def read_root() -> dict[str, str]:
    return {'message': 'Hello, mouhitsu!'}


@app.get('/health')
def health_check() -> dict[str, str]:
    return {'status': 'ok'}


@app.get('/health/db')
def health_check_db(db: Annotated[Session, Depends(get_db)]) -> dict[str, str]:
    db.execute(text('SELECT 1'))
    return {'status': 'ok', 'database': 'connected'}
