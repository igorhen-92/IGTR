import re

with open('src/dashboard/static/js/app_v7.js', 'r', encoding='utf-8') as f:
    text = f.read()

# Fix the specific duplicated string at the end of the metrics render group
bad_string = '''}"text-muted text-center" style="grid-column: span 5; padding: 20px;">Métricas Dinâmicas (120 KPI) Inexistentes no Payload do DB. Executar Evolution!</div>';
        }'''
text = text.replace(bad_string, '')

bad_string_2 = '''}"text-muted text-center" style="grid-column: span 5; padding: 20px;">M\u01f8tricas Din\u01fdmicas (120 KPI) Inexistentes no Payload do DB. Executar Evolution!</div>';
        }'''
text = text.replace(bad_string_2, '')

# Using regex just in case
text = re.sub(r'}"text-muted text-center".*?</div>\';\s*\}', '', text)

with open('src/dashboard/static/js/app_v7.js', 'w', encoding='utf-8') as f:
    f.write(text)
