import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db

router = APIRouter(prefix='/works/{work_id}/histories', tags=['histories'])


@router.get('', response_model=list[schemas.HistoryRead])
def read_histories(
    work_id: uuid.UUID, db: Annotated[Session, Depends(get_db)]
) -> list[schemas.HistoryRead]:
    work = db.get(models.Work, work_id)
    if not work:
        raise HTTPException(status_code=404, detail='Work not found')
    histories = (
        db.execute(
            select(models.History)
            .where(models.History.work_id == work_id)
            .order_by(models.History.order_index.asc())
        )
        .scalars()
        .all()
    )
    return histories


@router.post('', response_model=list[schemas.HistoryRead], status_code=201)
def create_history(
    work_id: uuid.UUID,
    history_create: list[schemas.HistoryCreate],
    db: Annotated[Session, Depends(get_db)],
) -> list[schemas.HistoryRead]:
    work = db.get(models.Work, work_id)
    if not work:
        raise HTTPException(status_code=404, detail='Work not found')
    histories = []
    for order_index, history_data in enumerate(history_create):
        history = models.History(
            work_id=work_id, order_index=order_index, **history_data.model_dump()
        )
        db.add(history)
        histories.append(history)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409, detail='order_index が重複しています'
        ) from None
    for history in histories:
        db.refresh(history)
    return histories
