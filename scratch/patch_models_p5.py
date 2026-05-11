import os

with open('src/models/wave1.py', 'r') as f:
    content = f.read()

models_p5_str = """
class SetupSearchPolicy(Base, Wave1Mixin):
    __tablename__ = "setup_search_policies"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    policy_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    instance_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_instances.instance_id"), index=True)
    
    mutation_budget: Mapped[int] = mapped_column(Integer, default=50)
    compute_budget: Mapped[int] = mapped_column(Integer, default=100)
    max_generations: Mapped[int] = mapped_column(Integer, default=10)
    exploration_rate: Mapped[float] = mapped_column(Float, default=0.2)
    stopping_criteria: Mapped[str] = mapped_column(String(200))

class SetupParameterBound(Base, Wave1Mixin):
    __tablename__ = "setup_parameter_bounds"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    bound_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    instance_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_instances.instance_id"), index=True)
    
    parameter_name: Mapped[str] = mapped_column(String(100), index=True)
    min_value: Mapped[float] = mapped_column(Float)
    max_value: Mapped[float] = mapped_column(Float)
    step_size: Mapped[float] = mapped_column(Float)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

class SetupExperiment(Base, Wave1Mixin):
    __tablename__ = "setup_experiments"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    experiment_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    parent_version_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_versions.version_id"), index=True)
    child_version_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True) # Will link to SetupVersion later
    policy_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_search_policies.policy_id"), index=True)
    
    hypothesis_rationale: Mapped[str] = mapped_column(String(2000))
    parameter_delta: Mapped[dict] = mapped_column(JSON)
    
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    
    result_status: Mapped[str] = mapped_column(String(50), default="RUNNING") # COMPLETED, REJECTED, OVERFIT_RISK
    evidence_ref: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
"""

if "class SetupSearchPolicy" not in content:
    content += models_p5_str

with open('src/models/wave1.py', 'w') as f:
    f.write(content)

print("wave1.py patched for P5!")
