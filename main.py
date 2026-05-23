import logging
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router as api_router

# Configurazione standard del logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

# Inizializzazione di FastAPI con metadati SEO/Documentazione
app = FastAPI(
    title="CookingPlan Telegram Bot API",
    description="Servizio API backend asincrono e stateless per la generazione di menù settimanali, basato su FastAPI e LangGraph con LLM locale Ollama.",
    version="1.0.0",
)

# Middleware CORS (utile per debugging e integrazioni future)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registrazione delle rotte API
app.include_router(api_router, prefix="/api", tags=["Chat & Agent"])

@app.get("/health", tags=["Monitoring"])
async def health_check() -> dict:
    """
    Endpoint di health-check per monitorare lo stato del servizio (Liveness/Readiness probe).
    """
    logger.debug("Esecuzione health check")
    return {
        "status": "healthy",
        "service": "CookingPlan API Scaffold"
    }

if __name__ == "__main__":
    # Avvio di Uvicorn per sviluppo locale. Puntiamo a "main:app" per evitare collisioni con la cartella "app"
    logger.info("Avvio del server di sviluppo locale con Uvicorn...")
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
