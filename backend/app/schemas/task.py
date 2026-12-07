from datetime import date

from pydantic import BaseModel, Field


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=100)
    description: str | None = Field(None, max_length=500)
    category: str = Field("低碳行动", max_length=30)
    points: int = Field(10, ge=1, le=1000)
    target_count: int = Field(1, ge=1, le=100)
    start_date: date
    end_date: date
