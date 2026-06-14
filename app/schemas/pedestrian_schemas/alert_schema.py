from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class AlertCreate(BaseModel):

    job_id: int

    alert_type: str

    person_count: int

    threshold: int

    message: str

    frame_path: Optional[str] = None


class AlertResponse(BaseModel):

    id: int

    job_id: int

    person_count: int

    threshold: int

    message: str

    frame_path: Optional[str]

    is_resolved: bool

    created_at: datetime

    class Config:

        from_attributes = True
