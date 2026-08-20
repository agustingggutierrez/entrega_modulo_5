from langchain_core.tools import tool


CLIENTES = {
    102: {"cliente_id": 102, "nombre": "Ana Pérez", "estado": "activo"},
    205: {"cliente_id": 205, "nombre": "Bruno Díaz", "estado": "activo"},
}

PEDIDOS = {
    102: [
        {"pedido_id": "P-1001", "total": 4200},
        {"pedido_id": "P-1048", "total": 3800},
        {"pedido_id": "P-1099", "total": 6500},
    ],
    205: [{"pedido_id": "P-1110", "total": 9100}],
}


@tool
def buscar_cliente(cliente_id: int) -> dict:
    """Busca los datos básicos de un cliente por su identificador numérico."""
    return CLIENTES.get(cliente_id, {"error": "cliente no encontrado"})


@tool
def buscar_pedidos(cliente_id: int) -> dict:
    """Busca los pedidos de un cliente y calcula cantidad, total y último pedido."""
    pedidos = PEDIDOS.get(cliente_id, [])
    return {
        "cliente_id": cliente_id,
        "cantidad": len(pedidos),
        "total": sum(pedido["total"] for pedido in pedidos),
        "ultimo_pedido": pedidos[-1] if pedidos else None,
    }


TOOLS = [buscar_cliente, buscar_pedidos]

