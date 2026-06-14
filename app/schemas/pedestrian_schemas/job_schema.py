from pydantic import BaseModel
from datetime import datetime

from typing import Optional
from typing import List

# ==============================
# ROI Point Schema
# ==============================


class ROIPoint(BaseModel):

    x: int
    y: int


class ROI(BaseModel):
    points: list[ROIPoint]


# ==============================
# Create Job Request
# ==============================


class JobCreate(BaseModel):

    # Job display name
    name: str

    # Source path / RTSP / webcam
    source: str

    # video / rtsp / webcam
    source_type: str

    # Crowd threshold
    threshold: int = 5

    # ROI polygon points
    # roi_points: Optional[List[ROIPoint]] = None
    roi: Optional[ROI] = None


# ==============================
# Update Job Request
# ==============================


class JobUpdate(BaseModel):

    name: Optional[str] = None

    threshold: Optional[int] = None

    # roi_points: Optional[List[ROIPoint]] = None
    roi: Optional[ROI] = None

    is_active: Optional[bool] = None


# ==============================
# Job Response
# ==============================


class JobResponse(BaseModel):

    id: int

    name: str

    source: str

    source_type: str

    threshold: int

    roi: Optional[ROI] = None

    status: str

    output_video_path: Optional[str]

    is_active: bool

    error_message: Optional[str]

    created_at: datetime

    updated_at: datetime

    class Config:

        from_attributes = True


roi_points: Optional[List[ROIPoint]] = None
