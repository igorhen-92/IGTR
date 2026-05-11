import os
with open('infra/migrations/env.py', 'r') as f:
    lines = f.readlines()

new_lines = []
for line in lines:
    if "def run_migrations_online() -> None:" in line:
        new_lines.extend([
            "def include_object(object, name, type_, reflected, compare_to):\n",
            "    if type_ == 'table' and object.schema != 'igtr' and object.schema != 'alembic':\n",
            "        return False\n",
            "    return True\n\n"
        ])
    if "include_schemas=True" in line:
        new_lines.append(line.replace("include_schemas=True", "include_schemas=True, include_object=include_object"))
        continue
    new_lines.append(line)

with open('infra/migrations/env.py', 'w') as f:
    f.writelines(new_lines)
