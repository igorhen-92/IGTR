import os

with open('src/models/wave1.py', 'r') as f:
    content = f.read()

models_p8_str = """
class SystemHealthSnapshot(Base, Wave1Mixin):
    __tablename__ = "system_health_snapshots"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    snapshot_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    
    global_health_score: Mapped[str] = mapped_column(String(50), default="HEALTHY") # HEALTHY, DEGRADED, CRITICAL, FROZEN
    quant_health_score: Mapped[str] = mapped_column(String(50), default="HEALTHY")
    ai_health_score: Mapped[str] = mapped_column(String(50), default="HEALTHY")
    queue_health_score: Mapped[str] = mapped_column(String(50), default="HEALTHY")
    db_health_score: Mapped[str] = mapped_column(String(50), default="HEALTHY")
    
    vitals_jsonb: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True) # queue_depth, retry_rate, token_burn_rate, etc.
    
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

class SetupCircuitBreakerEvent(Base, Wave1Mixin):
    __tablename__ = "setup_circuit_breaker_events"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    event_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    breaker_name: Mapped[str] = mapped_column(String(100), index=True) # AI_HALLUCINATION_BREAKER, QUEUE_SATURATION_BREAKER, etc.
    
    status: Mapped[str] = mapped_column(String(50)) # TRIPPED, RECOVERED, IGNORED
    threshold_value: Mapped[str] = mapped_column(String(100))
    current_value: Mapped[str] = mapped_column(String(100))
    
    tripped_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    recovered_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    
    metadata_jsonb: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
"""

if "class SystemHealthSnapshot" not in content:
    content += models_p8_str

with open('src/models/wave1.py', 'w') as f:
    f.write(content)

print("wave1.py patched for P8!")
