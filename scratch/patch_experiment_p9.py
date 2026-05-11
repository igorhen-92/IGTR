with open('src/models/wave1.py', 'r') as f:
    content = f.read()

# Add parameter_hash: Mapped[Optional[str]] = mapped_column(String(128), index=True, nullable=True)
if "parameter_hash: Mapped" not in content:
    content = content.replace(
        "parameter_delta: Mapped[dict] = mapped_column(JSON)",
        "parameter_delta: Mapped[dict] = mapped_column(JSON)\n    parameter_hash: Mapped[Optional[str]] = mapped_column(String(128), index=True, nullable=True)"
    )

with open('src/models/wave1.py', 'w') as f:
    f.write(content)

print("wave1.py patched for P9!")
