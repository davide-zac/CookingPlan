from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    """
    Configurazione globale dell'applicazione basata su Pydantic Settings.
    Carica le variabili d'ambiente da un file `.env` o dall'ambiente di sistema.
    """
    # MongoDB Atlas connection string (richiesta)
    MONGO_URI: str = Field(..., validation_alias="MONGO_URI")
    
    # URL di Ollama (default puntato a localhost, sovrascritto in Docker Compose)
    OLLAMA_BASE_URL: str = Field("http://localhost:11434", validation_alias="OLLAMA_BASE_URL")
    
    # Modello LLM da utilizzare su Ollama (default: llama3:8b)
    LLM_MODEL: str = Field("llama3:8b", validation_alias="LLM_MODEL")

    # Configurazione per la lettura delle variabili
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

# Istanza singleton delle impostazioni
settings = Settings()
