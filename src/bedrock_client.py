"""Conexión con Amazon Bedrock.

Las credenciales de AWS (AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY y,
si aplica, AWS_SESSION_TOKEN) se toman automáticamente del entorno.
"""

import boto3

import config

client = boto3.client("bedrock-runtime", region_name=config.AWS_REGION)


def send(messages: list[dict]) -> str:
    """Envía la conversación al modelo y devuelve el texto de la respuesta."""
    response = client.converse(
        modelId=config.MODEL_ID,
        system=[{"text": config.SYSTEM_PROMPT}],
        messages=[
            {"role": message["role"], "content": [{"text": message["content"]}]}
            for message in messages
        ],
        inferenceConfig={"maxTokens": config.MAX_TOKENS},
    )

    return "".join(
        block["text"]
        for block in response["output"]["message"]["content"]
        if "text" in block
    )
