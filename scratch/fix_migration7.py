import sys

path = 'infra/migrations/versions/451051cc87f0_wave_1_p7_live_llm_contract.py'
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
    if 'op.drop_' in line and 'igtr' not in line:
        continue
    new_lines.append(line)

with open(path, 'w') as f:
    f.writelines(new_lines)

print('Migration sanitized')
