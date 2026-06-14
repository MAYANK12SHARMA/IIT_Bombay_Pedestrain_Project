from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import DateTime
from sqlalchemy import JSON
from sqlalchemy import Boolean

from datetime import datetime

from sqlalchemy.orm import relationship

from app.database.base import Base


class Job(Base):

    __tablename__ = "jobs"

    # Primary key
    id = Column(Integer, primary_key=True, index=True)

    alerts = relationship("Alert", back_populates="job", cascade="all, delete")

    # Job display name
    name = Column(String, nullable=False)

    # Source path / RTSP URL / webcam index
    source = Column(String, nullable=False)

    # Source type:
    # video / rtsp / webcam
    source_type = Column(String, nullable=False)

    # ROI polygon points
    # Example:
    # [[100,100],[500,100],...]
    # roi_points = Column(JSON, nullable=True)
    roi = Column(JSON, nullable=True)

    # Crowd threshold
    threshold = Column(Integer, default=5)

    # Current job status
    # pending
    # processing
    # completed
    # failed
    # stopped
    # active
    status = Column(String, default="pending")

    # Output processed video
    output_video_path = Column(String, nullable=True)

    # Whether job is currently active
    is_active = Column(Boolean, default=True)

    # Error message if failed
    error_message = Column(String, nullable=True)

    # Created timestamp
    created_at = Column(DateTime, default=datetime.utcnow)

    # Updated timestamp
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
