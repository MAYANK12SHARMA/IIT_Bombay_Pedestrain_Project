from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import Boolean
from sqlalchemy import ForeignKey
from sqlalchemy import DateTime

from sqlalchemy.orm import relationship

from datetime import datetime

from app.database.base import Base


class Alert(Base):

    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)

    # =========================
    # FOREIGN KEY
    # =========================

    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False)

    person_count = Column(Integer, nullable=False)

    threshold = Column(Integer, nullable=False)

    message = Column(String, nullable=False)

    frame_path = Column(String, nullable=True)

    is_resolved = Column(Boolean, default=False)

    created_at = Column(DateTime, default=datetime.utcnow)

    # =========================
    # RELATIONSHIP
    # =========================

    job = relationship("Job", back_populates="alerts")
