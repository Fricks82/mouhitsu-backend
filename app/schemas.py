import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class WorkCreate(BaseModel):
    image_url: str


class WorkRead(BaseModel):
    id: uuid.UUID
    image_url: str
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)


class HistoryCreate(BaseModel):
    order_index: int
    alpha: float = Field(ge=0.0, le=1.0)
    color_r: int = Field(ge=0, le=255)
    color_g: int = Field(ge=0, le=255)
    color_b: int = Field(ge=0, le=255)
    size: float = Field(gt=0)
    points: list[list[float]]


class HistoryRead(BaseModel):
    id: uuid.UUID
    work_id: uuid.UUID
    order_index: int
    alpha: float = Field(ge=0.0, le=1.0)
    color_r: int = Field(ge=0, le=255)
    color_g: int = Field(ge=0, le=255)
    color_b: int = Field(ge=0, le=255)
    size: float = Field(gt=0)
    points: list[list[float]]
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)
