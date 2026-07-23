import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas, storage
from app.database import get_db

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB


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
    db: Annotated[Session, Depends(get_db)],
    image: Annotated[UploadFile, File()],
) -> schemas.WorkRead:
    file_bytes = _validate_image(image)
    image_url = storage.upload_image(file_bytes, image.content_type)

    work = models.Work(image_url=image_url)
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
    db: Annotated[Session, Depends(get_db)],
    image: Annotated[UploadFile, File()],
) -> schemas.WorkRead:
    work = db.get(models.Work, work_id)
    if not work:
        raise HTTPException(status_code=404, detail='Work not found')

    file_bytes = _validate_image(image)
    old_image_url = work.image_url
    work.image_url = storage.upload_image(file_bytes, image.content_type)
    db.commit()
    db.refresh(work)
    storage.delete_image(old_image_url)
    return work


@router.delete('/{work_id}', status_code=204)
def delete_work(work_id: uuid.UUID, db: Annotated[Session, Depends(get_db)]) -> None:
    work = db.get(models.Work, work_id)
    if not work:
        raise HTTPException(status_code=404, detail='Work not found')
    db.delete(work)
    db.commit()


def _validate_image(image: UploadFile) -> bytes:
    if image.content_type not in storage.EXTENSIONS:
        raise HTTPException(status_code=415, detail='対応していない画像形式です')
    file_bytes = image.file.read()
    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail='画像サイズが大きすぎます')
    return file_bytes
