with open('src/models/wave1.py', 'r') as f:
    for line in f:
        if 'class SetupExperiment' in line:
            break
    
    for i in range(15):
        print(f.readline().strip())
