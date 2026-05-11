import os

with open('src/models/wave1.py', 'r') as f:
    content = f.read()

# Add Registries
registries_str = """
class SkillRegistry(Base, Wave1Mixin):
    __tablename__ = "skill_registry"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    skill_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    name: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    version: Mapped[str] = mapped_column(String(50))
    origin_path: Mapped[str] = mapped_column(String(500))
    status: Mapped[str] = mapped_column(String(50)) # e.g. APPROVED_FOR_IGTR, DEPRECATED, BLOCKED
    allowed_scope: Mapped[str] = mapped_column(String(1000))
    prohibited_scope: Mapped[str] = mapped_column(String(1000))
    risks: Mapped[str] = mapped_column(String(1000))
    last_audit: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

class AgentRegistry(Base, Wave1Mixin):
    __tablename__ = "agent_registry"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    agent_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    name: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    mandate: Mapped[str] = mapped_column(String(1000))
    status: Mapped[str] = mapped_column(String(50)) # e.g. ACTIVE, DEACTIVATED
    permissions: Mapped[str] = mapped_column(String(1000))
    limits: Mapped[str] = mapped_column(String(1000))
"""

if "class SkillRegistry" not in content:
    content += registries_str

with open('src/models/wave1.py', 'w') as f:
    f.write(content)
print("wave1.py patched for P2!")
