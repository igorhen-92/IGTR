with open('src/core/wave1_orchestrator.py', 'r') as f:
    content = f.read()

old = "                session.commit()\n                return job\n            return None"
new = "                session.commit()\n                session.refresh(job)\n                session.expunge(job)\n                return job\n            return None"
content = content.replace(old, new)

with open('src/core/wave1_orchestrator.py', 'w') as f:
    f.write(content)
