"""Conexión con Amazon Bedrock.

Las credenciales de AWS (AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY y,
si aplica, AWS_SESSION_TOKEN) se toman automáticamente del entorno.
"""

from anthropic import AnthropicBedrockMantle

import config

client = AnthropicBedrockMantle(aws_region=config.AWS_REGION)


def send(messages: list[dict]) -> str:
    """Envía la conversación al modelo y devuelve el texto de la respuesta."""
    response = client.messages.create(
        model=config.MODEL_ID,
        max_tokens=config.MAX_TOKENS,
        system=config.SYSTEM_PROMPT,
        messages=messages,
    )
    return "".join(block.text for block in response.content if block.type == "text")
