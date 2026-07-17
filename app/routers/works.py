import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db

router = APIRouter(prefix='/works', tags=['works'])


@router.get('', response_model=list[schemas.WorkRead])
def read_works(db: Annotated[Session, Depends(get_db)]) -> list[schemas.WorkRead]:
    works = (
        db.execute(select(models.Work).order_by(models.Work.created_at.desc()))
        .scalars()
        .all()
    )
    return works


@router.post('', response_model=schemas.WorkRead, status_code=201)
def create_work(
    work_create: schemas.WorkCreate, db: Annotated[Session, Depends(get_db)]
) -> schemas.WorkRead:
    work = models.Work(**work_create.model_dump())
    db.add(work)
    db.commit()
    db.refresh(work)
    return work


@router.get('/{work_id}', response_model=schemas.WorkRead)
def read_work(
    work_id: uuid.UUID, db: Annotated[Session, Depends(get_db)]
) -> schemas.WorkRead:
    work = db.get(models.Work, work_id)
    if not work:
        raise HTTPException(status_code=404, detail='Work not found')
    return work


@router.patch('/{work_id}', response_model=schemas.WorkRead)
def update_work(
    work_id: uuid.UUID,
    work_update: schemas.WorkCreate,
    db: Annotated[Session, Depends(get_db)],
) -> schemas.WorkRead:
    work = db.get(models.Work, work_id)
    if not work:
        raise HTTPException(status_code=404, detail='Work not found')
    for key, value in work_update.model_dump().items():
        setattr(work, key, value)
    db.commit()
    db.refresh(work)
    return work


@router.delete('/{work_id}', status_code=204)
def delete_work(work_id: uuid.UUID, db: Annotated[Session, Depends(get_db)]) -> None:
    work = db.get(models.Work, work_id)
    if not work:
        raise HTTPException(status_code=404, detail='Work not found')
    db.delete(work)
    db.commit()
