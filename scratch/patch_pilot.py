with open('src/core/wave1_p3_pilot.py', 'r') as f:
    content = f.read()

content = content.replace('run_controlled_pilot()', 'run_p3_pilot()')

with open('src/core/wave1_p3_pilot.py', 'w') as f:
    f.write(content)
