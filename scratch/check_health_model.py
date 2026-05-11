with open('src/models/wave1.py', 'r') as f:
    content = f.read()
    if 'SetupComponentHealthCheck' in content:
        print('SetupComponentHealthCheck exists!')
    else:
        print('SetupComponentHealthCheck does not exist.')
