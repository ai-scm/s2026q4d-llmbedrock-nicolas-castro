"""Lee la configuración desde variables de entorno (o desde un archivo .env)."""

import os

from dotenv import load_dotenv

load_dotenv(override=True)

AWS_REGION = os.getenv("AWS_DEFAULT_REGION", "us-east-1")
MODEL_ID = os.getenv("BEDROCK_MODEL_ID", "amazon.nova-micro-v1:0")
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "1024"))
SYSTEM_PROMPT = os.getenv(
    "SYSTEM_PROMPT",
    "Eres un asistente cordial y profesional. Responde en español, "
    "con un tono medio formal, de forma clara y breve.",
)
KNOWLEDGE_BASE_ID = os.getenv("KNOWLEDGE_BASE_ID")
