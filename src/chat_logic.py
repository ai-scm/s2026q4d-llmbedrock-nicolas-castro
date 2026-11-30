"""Manejo de la conversación de la sesión y armado de mensajes."""

import bedrock_client


def add_message(history: list[dict], role: str, text: str) -> None:
    """Agrega un mensaje al historial. role es "user" o "assistant"."""
    history.append({"role": role, "content": text})


def ask(history: list[dict], question: str) -> str:
    """Registra la pregunta, consulta al modelo y registra la respuesta."""
    add_message(history, "user", question)
    try:
        answer = bedrock_client.send(history)
    except Exception:
        print("Error 404")
        history.pop()  # si falla, quitamos la pregunta para poder reintentar
        raise
    add_message(history, "assistant", answer)
    return answer
