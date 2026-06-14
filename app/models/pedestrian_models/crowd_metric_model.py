from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import Float
from sqlalchemy import ForeignKey
from sqlalchemy import DateTime

from sqlalchemy.orm import relationship

from datetime import datetime

from app.database.base import Base


class CrowdMetric(Base):

    __tablename__ = "crowd_metrics"

    # =====================================
    # PRIMARY KEY
    # =====================================

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    # =====================================
    # FOREIGN KEY
    # =====================================

    job_id = Column(
        Integer,
        ForeignKey("jobs.id"),
        nullable=False,
    )

    # =====================================
    # ANALYTICS DATA
    # =====================================

    frame_number = Column(
        Integer,
        nullable=False,
    )

    timestamp_seconds = Column(
        Float,
        nullable=False,
    )

    crowd_count = Column(
        Integer,
        nullable=False,
    )

    # =====================================
    # TIMESTAMP
    # =====================================

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
    )

    # =====================================
    # RELATIONSHIP
    # =====================================

    job = relationship("Job")
