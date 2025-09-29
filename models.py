# models.py
from sqlalchemy import Column, Integer, String, DateTime, JSON, func, Index
from db import Base

class Telemetry(Base):
    __tablename__ = 'telemetry'
    id = Column(Integer, primary_key=True, index=True)
    node_id = Column(String, index=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    payload = Column(JSON)

# Composite index for frequent queries by node and time
Index('idx_telemetry_node_time', Telemetry.node_id, Telemetry.timestamp.desc())

