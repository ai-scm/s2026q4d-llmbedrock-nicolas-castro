"""Manejo de la conversación de la sesión y armado de mensajes."""
import traceback
import bedrock_client
import knowledge_base


def add_message(history: list[dict], role: str, text: str) -> None:
    """Agrega un mensaje al historial. role es "user" o "assistant"."""
    history.append({"role": role, "content": text})


def build_context(results: list[dict]) -> str:
    """Construye el contexto a partir de los resultados recuperados."""

    fragments = []

    for result in results:

        text = result.get("content", {}).get("text", "")

        if text:
            fragments.append(text)

    return "\n\n".join(fragments)

def ask(history: list[dict], question: str) -> str:
    """Registra la pregunta, consulta al modelo y registra la respuesta."""
    add_message(history, "user", question)
    try:
        # 1. Recuperar información de la Knowledge Base
        results = knowledge_base.retrieve(question)

        # 2. Construir contexto
        context = build_context(results)

        # 3. Enviar historial y contexto al modelo
        answer = bedrock_client.send(history, context)
    except Exception:
        traceback.print_exc()
        history.pop()  # si falla, quitamos la pregunta para poder reintentar
        raise
    add_message(history, "assistant", answer)
    return answer
