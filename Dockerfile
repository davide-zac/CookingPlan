# ==========================================
# STAGE 1: Builder (Compilazione dipendenze)
# ==========================================
FROM python:3.11-slim AS builder

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Installazione dei pacchetti necessari per compilare eventuali librerie C/C++
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Creazione di un virtual environment isolato
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Copia e installazione dipendenze tramite pip
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt


# ==========================================
# STAGE 2: Runner (Runtime leggero e sicuro)
# ==========================================
FROM python:3.11-slim AS runner

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH"

# Copia del virtual environment dallo stage builder
COPY --from=builder /opt/venv /opt/venv

# Copia esclusiva del codice dell'applicazione
COPY main.py .
COPY app/ ./app

# Creazione di un utente e gruppo di sistema non-root per motivi di sicurezza
RUN groupadd -g 10001 appgroup && \
    useradd -u 10001 -g appgroup -d /app -s /sbin/nologin appuser && \
    chown -R appuser:appgroup /app /opt/venv

# Eseguiamo il container con l'utente non-root
USER appuser

# Esposizione della porta dell'API FastAPI
EXPOSE 8000

# Comando di avvio del server asincrono Uvicorn
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
