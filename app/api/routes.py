import logging
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
from app.graph.agent import graph

logger = logging.getLogger(__name__)

router = APIRouter()

class ChatRequest(BaseModel):
    """
    Schema di input per la richiesta di chat.
    """
    message: str = Field(..., description="Il messaggio testuale inviato dall'utente al bot")

class ChatResponse(BaseModel):
    """
    Schema di output per la risposta di chat.
    """
    response: str = Field(..., description="La risposta generata dall'agente LLM")

@router.post(
    "/chat", 
    response_model=ChatResponse, 
    status_code=status.HTTP_200_OK,
    summary="Invia un messaggio all'agente LangGraph",
    description="Invia asincronamente un messaggio utente, lo fa elaborare dal grafo LangGraph e restituisce la risposta generata."
)
async def chat_endpoint(payload: ChatRequest) -> ChatResponse:
    """
    Endpoint per interagire con l'agente di pianificazione dei menù.
    """
    if not payload.message.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Il messaggio dell'utente non può essere vuoto."
        )
    
    try:
        logger.info(f"Ricevuta richiesta di chat. Messaggio: '{payload.message[:50]}...'")
        
        # Prepariamo lo stato iniziale per il grafo
        initial_state = {
            "user_input": payload.message,
            "llm_response": ""
        }
        
        # Invocazione asincrona del grafo LangGraph (Fattore VIII - Concorrenza)
        result = await graph.ainvoke(initial_state)
        
        # Estraiamo la risposta generata dal nodo del grafo
        llm_response = result.get("llm_response", "")
        
        return ChatResponse(response=llm_response)
        
    except Exception as e:
        logger.error(f"Errore durante l'elaborazione del grafo: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Errore interno del server durante l'elaborazione: {str(e)}"
        )
