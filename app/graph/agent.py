import logging
from langgraph.graph import StateGraph, START, END
from app.graph.state import AgentState
from app.clients.llm_client import LocalLLMClient

logger = logging.getLogger(__name__)

# Istanziamento del client LLM per essere riutilizzato nel grafo
llm_client = LocalLLMClient()

async def respond_to_user(state: AgentState) -> dict:
    """
    Nodo del grafo che elabora l'input dell'utente invocando il modello LLM locale.
    
    Args:
        state (AgentState): Lo stato corrente del grafo.
        
    Returns:
        dict: I campi dello stato da aggiornare.
    """
    user_input = state.get("user_input", "")
    logger.info(f"Esecuzione nodo 'respond_to_user' per input: {user_input[:50]}...")
    
    # Generazione asincrona della risposta
    llm_response = await llm_client.agenerate(user_input)
    
    # Restituiamo il dizionario con la chiave da aggiornare nello stato del grafo
    return {"llm_response": llm_response}

# Definizione del workflow basato sullo schema AgentState
workflow = StateGraph(AgentState)

# Aggiunta del nodo respond_to_user al grafo
workflow.add_node("respond_to_user", respond_to_user)

# Definizione del flusso (START -> respond_to_user -> END)
workflow.add_edge(START, "respond_to_user")
workflow.add_edge("respond_to_user", END)

# Compilazione del grafo asincrono stateless
graph = workflow.compile()
