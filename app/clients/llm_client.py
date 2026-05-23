import logging
import httpx
from app.core.config import settings

logger = logging.getLogger(__name__)

# Tentativo di importazione di ChatOllama con fallback a più livelli
ChatOllama = None
try:
    from langchain_ollama import ChatOllama
    logger.info("ChatOllama caricato correttamente da 'langchain_ollama'")
except ImportError:
    try:
        from langchain_community.chat_models import ChatOllama
        logger.info("ChatOllama caricato correttamente da 'langchain_community.chat_models'")
    except ImportError:
        try:
            from langchain_community.chat_models.ollama import ChatOllama
            logger.info("ChatOllama caricato correttamente da 'langchain_community.chat_models.ollama'")
        except ImportError:
            logger.warning("Nessuna libreria LangChain trovata per Ollama. Verrà utilizzato il fallback HTTP nativo.")

class LocalLLMClient:
    """
    Client per interagire con l'istanza locale di Ollama.
    Utilizza ChatOllama (LangChain) se disponibile, altrimenti esegue il fallback 
    su chiamate HTTP asincrone dirette tramite httpx (Fattore IV/VIII).
    """
    def __init__(self) -> None:
        self.base_url = settings.OLLAMA_BASE_URL
        self.model = settings.LLM_MODEL
        self.use_fallback = ChatOllama is None
        
        logger.info(
            f"Inizializzazione LocalLLMClient (base_url={self.base_url}, modello={self.model}). "
            f"Modalità: {'HTTP Nativo (Fallback)' if self.use_fallback else 'LangChain ChatOllama'}"
        )
        
        if not self.use_fallback:
            # Inizializziamo ChatOllama se importato con successo
            self.llm = ChatOllama(
                base_url=self.base_url,
                model=self.model,
                temperature=0.7,
            )

    async def agenerate(self, prompt: str) -> str:
        """
        Genera asincronamente una risposta a partire da un prompt testuale.
        """
        if self.use_fallback:
            return await self._generate_native(prompt)
        return await self._generate_langchain(prompt)

    async def _generate_langchain(self, prompt: str) -> str:
        """Generazione tramite ChatOllama di LangChain."""
        try:
            logger.debug(f"Invio prompt a Ollama via LangChain: {prompt[:100]}...")
            response = await self.llm.ainvoke(prompt)
            return str(response.content)
        except Exception as e:
            logger.error(f"Errore generazione LangChain: {e}. Tento il fallback HTTP...", exc_info=True)
            return await self._generate_native(prompt)

    async def _generate_native(self, prompt: str) -> str:
        """Generazione tramite chiamata HTTP asincrona nativa all'API di Ollama."""
        try:
            logger.debug(f"Invio prompt a Ollama via HTTP nativo: {prompt[:100]}...")
            
            # Utilizziamo httpx asincrono per non bloccare il loop di eventi di FastAPI
            async with httpx.AsyncClient(timeout=120.0) as client:
                url = f"{self.base_url}/api/generate"
                payload = {
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.7
                    }
                }
                
                response = await client.post(url, json=payload)
                response.raise_for_status()
                
                data = response.json()
                return str(data.get("response", ""))
                
        except Exception as e:
            logger.error(f"Errore durante la generazione HTTP con Ollama: {e}", exc_info=True)
            raise RuntimeError(f"Impossibile comunicare con Ollama locale via HTTP: {e}")

