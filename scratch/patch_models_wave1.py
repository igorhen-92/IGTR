import os
import re

with open('src/models/wave1.py', 'r') as f:
    content = f.read()

# Add SetupEventLog
event_log_model = """
class SetupEventLog(Base, Wave1Mixin):
    __tablename__ = "setup_event_logs"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    event_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    correlation_id: Mapped[str] = mapped_column(String(128), index=True)
    event_type: Mapped[str] = mapped_column(String(100), index=True)
    payload_jsonb: Mapped[dict] = mapped_column(JSON)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
"""

if "class SetupEventLog" not in content:
    content += event_log_model

# Modify SetupMutationJob to include lock semantics
job_str_old = """    job_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    status: Mapped[str] = mapped_column(String(50), default="QUEUED")
    target_instance_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_instances.instance_id"), index=True)
    idempotency_key: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    correlation_id: Mapped[str] = mapped_column(String(128), index=True)"""

job_str_new = """    job_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    status: Mapped[str] = mapped_column(String(50), default="QUEUED")
    target_instance_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_instances.instance_id"), index=True)
    idempotency_key: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    correlation_id: Mapped[str] = mapped_column(String(128), index=True)
    
    locked_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    locked_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    retry_count: Mapped[int] = mapped_column(Integer, default=0)
    last_error: Mapped[Optional[str]] = mapped_column(String(2000), nullable=True)
    dead_letter_reason: Mapped[Optional[str]] = mapped_column(String(2000), nullable=True)"""

content = content.replace(job_str_old, job_str_new)

with open('src/models/wave1.py', 'w') as f:
    f.write(content)
print("wave1.py patched successfully!")
