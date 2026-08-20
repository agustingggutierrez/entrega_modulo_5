from typing import Any

from langchain_core.messages import SystemMessage
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from agente_pedidos.tools import TOOLS


SYSTEM_PROMPT = """Sos un asistente de operaciones y respondés en español.
Para contestar consultas sobre pedidos de un cliente, primero debés verificar al
cliente con buscar_cliente y luego consultar buscar_pedidos. No inventes datos.
Si ya hay resultados de ambas herramientas en la conversación, resumilos y no
vuelvas a llamar herramientas. Formateá importes en pesos argentinos.
"""


def build_graph(llm: Any, checkpointer: Any = None):
    """Construye un StateGraph basado en MessagesState y herramientas."""
    llm_with_tools = llm.bind_tools(TOOLS)

    def call_model(state: MessagesState) -> dict[str, list[Any]]:
        response = llm_with_tools.invoke(
            [SystemMessage(content=SYSTEM_PROMPT), *state["messages"]]
        )
        return {"messages": [response]}

    builder = StateGraph(MessagesState)
    builder.add_node("modelo", call_model)
    builder.add_node("herramientas", ToolNode(TOOLS))
    builder.add_edge(START, "modelo")
    builder.add_conditional_edges(
        "modelo", tools_condition, {"tools": "herramientas", END: END}
    )
    builder.add_edge("herramientas", "modelo")
    return builder.compile(checkpointer=checkpointer)
