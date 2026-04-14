# IGTR Institutional Dockerfile (Wave 4.0)
FROM python:3.12-slim

WORKDIR /app

# Instalar dependências de sistema
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copiar e instalar requisitos
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código fonte
COPY . .

# Criar diretórios de evidência
RUN mkdir -p evidence/diario evidence/evolution_audit evidence/ai_audit

# Expor porta do dashboard
EXPOSE 8000

# O comando de início padrão no momento é o App de Sanidade
CMD ["uvicorn", "src.dashboard.app_sanity:app", "--host", "0.0.0.0", "--port", "8000"]


