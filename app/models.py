import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


# Workクラスの定義
class Work(Base):
    __tablename__ = 'works'

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    image_url: Mapped[str] = mapped_column()
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


# Historyクラスの定義
class History(Base):
    __tablename__ = 'histories'

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    work_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey('works.id', ondelete='CASCADE'), index=True
    )
    order_index: Mapped[int] = mapped_column()
    alpha: Mapped[float] = mapped_column()
    color_r: Mapped[int] = mapped_column()
    color_g: Mapped[int] = mapped_column()
    color_b: Mapped[int] = mapped_column()
    size: Mapped[float] = mapped_column()
    points: Mapped[list[list[float]]] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    __table_args__ = (UniqueConstraint('work_id', 'order_index'),)
