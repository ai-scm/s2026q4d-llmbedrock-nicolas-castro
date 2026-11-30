"""Consulta de información en Amazon Bedrock Knowledge Bases."""

import boto3
import config


client = boto3.client(
    "bedrock-agent-runtime",
    region_name=config.AWS_REGION
)


def retrieve(question: str, number_of_results: int = 5) -> list[dict]:
    """Recupera fragmentos relevantes de la Knowledge Base."""
    knowledge_base_id = (config.KNOWLEDGE_BASE_ID or "").strip()
    if not knowledge_base_id:
        raise RuntimeError(
            "La variable de entorno KNOWLEDGE_BASE_ID no está configurada."
        )


    response = client.retrieve(
        knowledgeBaseId=knowledge_base_id,
        retrievalQuery={"text": question},
        retrievalConfiguration={
            "managedSearchConfiguration": {
                "numberOfResults": number_of_results,
            }
        },
    )

    return response["retrievalResults"]