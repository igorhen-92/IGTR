import os
import re

def process_file(filepath, schema_map, default_schema):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    def replacer(match):
        table_name = match.group(2)
        schema = schema_map.get(table_name, default_schema)
        
        args = f', "extend_existing": True'
        return f'{match.group(0)}\n    __table_args__ = {{"schema": "{schema}"{args}}}'

    # careful not to double add
    lines = content.split('\n')
    new_lines = []
    i = 0
    while i < len(lines):
        line = lines[i]
        new_lines.append(line)
        if '__tablename__' in line and '__table_args__' not in lines[min(i+1, len(lines)-1)]:
            match = re.search(r'__tablename__\s*=\s*["\'](.*?)["\']', line)
            if match:
                table_name = match.group(1)
                schema = schema_map.get(table_name, default_schema)
                args = f', "extend_existing": True'
                new_lines.append(f'    __table_args__ = {{"schema": "{schema}"{args}}}')
        elif '__tablename__' in line and '__table_args__' in lines[min(i+1, len(lines)-1)]:
             # if already has, let's replace it
             match = re.search(r'__tablename__\s*=\s*["\'](.*?)["\']', line)
             if match:
                 table_name = match.group(1)
                 schema = schema_map.get(table_name, default_schema)
                 args = f', "extend_existing": True'
                 new_lines.append(f'    __table_args__ = {{"schema": "{schema}"{args}}}')
                 i += 1 # skip existing args line
        i += 1
        
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write('\n'.join(new_lines))
    print(f'Processed {filepath}')

mapping = {
    'metric_registry': 'quant',
    'setups': 'quant',
    'setup_versions': 'quant',
    'setup_radar_bindings': 'quant',
    'execution_configs': 'quant',
    'setup_metrics': 'quant',
    'metric_contracts': 'quant',
    'evolution_waves': 'quant',
    'evolution_variants': 'quant',
    'ai_request_logs': 'ai',
}
process_file('src/models/setups.py', mapping, 'quant')

mapping_ops = {
    'pipeline_execution_locks': 'ops',
    'decision_runs': 'ops'
}
process_file('src/models/ops.py', mapping_ops, 'ops')

mapping_market = {
    'instruments': 'market',
    'market_bars': 'market'
}
process_file('src/models/market.py', mapping_market, 'market')
