from sqlalchemy import Column, Integer, String, DateTime, JSON, ForeignKey, Float
from sqlalchemy.orm import relationship
from datetime import datetime, timezone

from app.database import Base


class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    input_features = Column(JSON, nullable=False)
    outputs = Column(JSON, nullable=False)
    model_name = Column(String, nullable=False)
    notes = Column(String, nullable=True)
    avg_risk = Column(Float, nullable=True)

    patient = relationship("Patient", backref="predictions")

