import re

path = 'infra/migrations/versions/62d3121b17ca_wave_1_sovereign_p0_architecture.py'
with open(path, 'r') as f:
    lines = f.readlines()

new_lines = []
for line in lines:
    if 'op.drop_table' in line and ('climb_' in line or 'quant.' in line or 'market.' in line or 'ai.' in line or 'ops.' in line or 'delivery.' in line or 'evidence.' in line):
        continue
    if 'op.drop_index' in line and not 'igtr' in line:
        continue
    if 'op.drop_constraint' in line and not 'igtr' in line:
        continue
    if 'op.create_unique_constraint' in line and not 'igtr' in line:
        continue
    if 'op.create_index' in line and not 'igtr' in line:
        continue
    if 'op.alter_column' in line and not 'igtr' in line:
        continue
    # Just to be extremely safe, exclude any drop operations that don't explicitly mention igtr
    if 'op.drop_' in line and 'igtr' not in line:
        continue
    new_lines.append(line)

with open(path, 'w') as f:
    f.writelines(new_lines)

print('Migration sanitized')
