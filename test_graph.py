from collections import deque

from langchain_core.messages import AIMessage, HumanMessage
from langgraph.checkpoint.sqlite import SqliteSaver

from agente_pedidos.graph import build_graph


class ScriptedLLM:
    """Doble de prueba que conserva la interfaz bind_tools/invoke."""

    def __init__(self, responses):
        self.responses = deque(responses)
        self.bound_tools = None

    def bind_tools(self, tools):
        self.bound_tools = tools
        return self

    def invoke(self, _messages):
        return self.responses.popleft()


def test_invoca_dos_herramientas_y_recuerda_el_thread(tmp_path):
    llm = ScriptedLLM(
        [
            AIMessage(
                content="",
                tool_calls=[
                    {"name": "buscar_cliente", "args": {"cliente_id": 102}, "id": "c1"}
                ],
            ),
            AIMessage(
                content="",
                tool_calls=[
                    {"name": "buscar_pedidos", "args": {"cliente_id": 102}, "id": "c2"}
                ],
            ),
            AIMessage(content="Ana Pérez tuvo 3 pedidos por un total de $14.500."),
            AIMessage(content="El último pedido fue P-1099 por $6.500."),
        ]
    )
    config = {"configurable": {"thread_id": "prueba-102"}, "recursion_limit": 12}

    with SqliteSaver.from_conn_string(str(tmp_path / "test.sqlite")) as checkpointer:
        graph = build_graph(llm, checkpointer)
        first = graph.invoke(
            {"messages": [HumanMessage(content="¿Cuántos pedidos tuvo el cliente 102?")]},
            config,
        )
        second = graph.invoke(
            {"messages": [HumanMessage(content="¿Y cuál fue el último?")]}, config
        )

    tool_messages = [message for message in first["messages"] if message.type == "tool"]
    assert [message.name for message in tool_messages] == [
        "buscar_cliente",
        "buscar_pedidos",
    ]
    assert "$14.500" in first["messages"][-1].content
    assert "P-1099" in second["messages"][-1].content
    assert len(second["messages"]) > len(first["messages"])
