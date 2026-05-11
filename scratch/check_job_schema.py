with open('src/models/wave1.py', 'r') as f:
    for line in f:
        if 'class SetupMutationJob' in line:
            break
    
    for i in range(20):
        print(f.readline().strip())
