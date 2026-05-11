import re

app_path = r'C:\Projetos\IGTR\src\core\database_manager.py'
with open(app_path, 'r', encoding='utf-8') as f:
    content = f.read()

bad_block = '''class ReserveFunds(Base):
    \"\"\"V10: Tabela para regra de Spillover (Lucros > 15K da Alocao)\"\"\"
    __tablename__ = 'reserve_funds'
    __table_args__ = {"schema": "quant", "extend_existing": True}
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    transaction_date = Column(DateTime, default=get_now_brt)
    decision_id = Column(String)
    spillover_amount = Column(Float, nullable=False)
    reason = Column(String)'''

# Using regex because of encoding issues in 'Alocação'
content = re.sub(r'class ReserveFunds\(Base\):\s*\"\"\"V10.*?reason = Column\(String\)', '', content, flags=re.DOTALL)

with open(app_path, 'w', encoding='utf-8') as f:
    f.write(content)
print('Fixed duplicate ReserveFunds')
