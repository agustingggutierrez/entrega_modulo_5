import json
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.sqlite import SqliteSaver

from agente_pedidos.graph import build_graph


def message_to_dict(message: Any) -> dict[str, Any]:
    data: dict[str, Any] = {"type": message.type, "content": message.content}
    if getattr(message, "tool_calls", None):
        data["tool_calls"] = message.tool_calls
    if getattr(message, "name", None):
        data["name"] = message.name
    return data


def run(question: str, thread_id: str, trace_path: Path | None = None) -> str:
    load_dotenv()
    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    db_path = os.getenv("DB_PATH", "checkpoints.sqlite")
    llm = ChatOpenAI(model=model, temperature=0)
    config = {"configurable": {"thread_id": thread_id}, "recursion_limit": 12}

    with SqliteSaver.from_conn_string(db_path) as checkpointer:
        graph = build_graph(llm, checkpointer)
        result = graph.invoke({"messages": [HumanMessage(content=question)]}, config)

    if trace_path:
        trace_path.parent.mkdir(parents=True, exist_ok=True)
        trace_path.write_text(
            json.dumps(
                {
                    "thread_id": thread_id,
                    "question": question,
                    "messages": [message_to_dict(m) for m in result["messages"]],
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
    return str(result["messages"][-1].content)


def main() -> None:
    question = input("Pregunta: ").strip()
    answer = run(question, "demo-cliente-102", Path("traces/ultima_ejecucion.json"))
    print(f"Respuesta: {answer}")


if __name__ == "__main__":
    main()

