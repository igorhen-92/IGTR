import os

with open('src/models/wave1.py', 'r') as f:
    content = f.read()

models_p7_str = """
class SetupLLMInferenceLog(Base, Wave1Mixin):
    __tablename__ = "setup_llm_inference_logs"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    llm_request_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    experiment_id: Mapped[Optional[str]] = mapped_column(ForeignKey("igtr.setup_experiments.experiment_id"), index=True, nullable=True)
    job_id: Mapped[Optional[str]] = mapped_column(String(36), index=True, nullable=True)
    setup_version_id: Mapped[Optional[str]] = mapped_column(ForeignKey("igtr.setup_versions.version_id"), index=True, nullable=True)
    
    model_name: Mapped[str] = mapped_column(String(100))
    prompt_version: Mapped[str] = mapped_column(String(50))
    system_prompt_hash: Mapped[str] = mapped_column(String(128))
    user_prompt_hash: Mapped[str] = mapped_column(String(128))
    payload_hash: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    
    token_input: Mapped[int] = mapped_column(Integer, default=0)
    token_output: Mapped[int] = mapped_column(Integer, default=0)
    estimated_cost: Mapped[float] = mapped_column(Float, default=0.0)
    latency_ms: Mapped[int] = mapped_column(Integer, default=0)
    
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    
    status: Mapped[str] = mapped_column(String(50), default="RUNNING") # COMPLETED, FAILED, HALLUCINATION_REJECTED
    failure_reason: Mapped[Optional[str]] = mapped_column(String(2000), nullable=True)
    retry_count: Mapped[int] = mapped_column(Integer, default=0)
    worker_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
"""

if "class SetupLLMInferenceLog" not in content:
    content += models_p7_str

with open('src/models/wave1.py', 'w') as f:
    f.write(content)

print("wave1.py patched for P7!")
