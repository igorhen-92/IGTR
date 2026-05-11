import importlib.util

for lib in ['google.generativeai', 'openai', 'anthropic']:
    print(f"{lib}: {importlib.util.find_spec(lib) is not None}")
