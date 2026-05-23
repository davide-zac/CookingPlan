from typing import TypedDict

class AgentState(TypedDict):
    """
    Definizione dello stato dell'agente LangGraph.
    Questo dizionario tipizzato rappresenta lo stato che fluisce tra i nodi del grafo.
    """
    # L'input testuale fornito dall'utente
    user_input: str
    
    # La risposta testuale generata dal modello LLM
    llm_response: str
