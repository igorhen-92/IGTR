import os

path = "requirements.txt"
with open(path, "rb") as f:
    raw = f.read()

# Replace UTF-16LE null bytes
clean = raw.replace(b'\x00', b'')
text = clean.decode('utf-8', errors='ignore')

# Remove the bad markdown lines
lines = text.split('\n')
good_lines = []
for line in lines:
    line = line.strip()
    if 'm a r k d o w n' in line or 'markdown' in line:
        continue
    if line:
        good_lines.append(line)

good_lines.append("markdown>=3.5.2")

with open(path, "w", encoding="utf-8") as f:
    f.write("\n".join(good_lines) + "\n")

print("Fixed requirements.txt")
