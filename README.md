# Chat LLM para AWS Cloud Practitioner

Prototipo de chatbot con un modelo de lenguaje de Amazon Bedrock, especializado en temas de computación en la nube para preparar el examen AWS Certified Cloud Practitioner. La aplicación implementa recuperación aumentada por generación (RAG): busca información relevante en una Knowledge Base de Bedrock y la entrega al modelo junto con el historial de conversación. La interfaz conversacional está construida con Streamlit.

![Diagrama del pipeline de AWS](Pipeline/AwsPipeline.svg)

## Arquitectura del proyecto

- `src/app.py`: crea la interfaz de Streamlit, conserva el historial en la sesión y envía cada pregunta a `chat_logic.ask`.
- `src/chat_logic.py`: orquesta la consulta; recupera fragmentos de la Knowledge Base, los convierte en contexto de texto y los envía al modelo junto con el historial.
- `src/knowledge_base.py`: crea un cliente `bedrock-agent-runtime` con boto3 y consulta la Knowledge Base.
- `src/bedrock_client.py`: crea un cliente `bedrock-runtime` y solicita al modelo una respuesta usando el contexto recuperado, el prompt de sistema y el historial.
- `src/config.py`: carga las variables de entorno (incluido `.env`) y las expone para los clientes y la aplicación.
- `Dockerfile`: construye la imagen y ejecuta la aplicación Streamlit.

## Requisitos

- Una cuenta de AWS con acceso a Amazon S3, Amazon Bedrock y AWS IAM.
- Docker para ejecutar la aplicación en contenedor. Para ejecutarla directamente con Python, se necesita Python 3.12 o posterior.
- Un modelo de Bedrock disponible y habilitado en la región elegida.

## Preparar los recursos en AWS

### 1. Crear y cargar un bucket S3

En Amazon S3, crea un bucket y carga los documentos que quieras usar como fuente de conocimiento (por ejemplo, apuntes o material de estudio). Guarda el URI de S3 del bucket o del prefijo donde estén los documentos, por ejemplo:

```text
s3://nombre-del-bucket/documentos/
```

### 2. Crear la Knowledge Base de Bedrock

En la consola de Amazon Bedrock:

1. Abre **Knowledge Bases** (Bases de conocimiento) y crea una Knowledge Base administrada.
2. Selecciona S3 como origen de datos e indica o selecciona el URI del bucket o prefijo.
3. Completa los pasos restantes del asistente. Selecciona un modelo de embeddings y un almacén vectorial compatibles con la región; usa los valores predeterminados cuando sean adecuados para tu caso.
4. Crea la Knowledge Base y espera a que finalice la creación y la sincronización de los datos.
5. Copia el ID de la Knowledge Base. Lo necesitarás para `KNOWLEDGE_BASE_ID`.

La creación de la Knowledge Base puede requerir que Bedrock cree o utilice un rol de servicio con permisos para leer los datos de S3 y escribir en el almacén vectorial.

### 3. Elegir un modelo fundacional

En la consola de Bedrock, abre **Model catalog** (Catálogo de modelos), selecciona un modelo disponible en tu región y sigue los pasos para habilitarlo o solicitar acceso si la consola lo requiere. Para este prototipo se propone Gemma 3 4B en la región de São Paulo (sa-east-1), sujeto a su disponibilidad y a las condiciones de acceso vigentes. Copia el ID exacto que Bedrock indique y úsalo como `BEDROCK_MODEL_ID`.

El modelo y la Knowledge Base deben ser compatibles con la región configurada para la aplicación. La disponibilidad, el precio y los identificadores pueden cambiar; verifica estos detalles en la consola de AWS antes de desplegar.

### 4. Crear permisos IAM para la ejecución local

La aplicación local llama a Bedrock con boto3. Para que esas llamadas estén autorizadas, las credenciales de AWS que usa boto3 deben pertenecer a una identidad con permisos de consulta sobre la Knowledge Base y de invocación del modelo. Una aplicación ejecutada localmente no recibe automáticamente un rol de una instancia o servicio de AWS.

En IAM, crea una política con permisos mínimos. La siguiente política es una plantilla basada en los recursos de este prototipo; sustituye todos los marcadores `<...>` por los valores de tu cuenta y revisa los ARN y permisos para el modelo, la región y el tipo de perfil de inferencia que vayas a utilizar:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "ConsultarKnowledgeBase",
      "Effect": "Allow",
      "Action": [
        "bedrock:Retrieve",
        "bedrock:RetrieveAndGenerate",
        "bedrock:GetDocumentContent"
      ],
      "Resource": "arn:aws:bedrock:<REGION>:<ACCOUNT_ID>:knowledge-base/<KNOWLEDGE_BASE_ID>"
    },
    {
      "Sid": "EjecutarConverseEnModelos",
      "Effect": "Allow",
      "Action": [
        "bedrock:InvokeModel",
        "bedrock:InvokeModelWithResponseStream"
      ],
      "Resource": [
        "arn:aws:bedrock:<REGION>::foundation-model/<MODEL_ID>",
        "arn:aws:bedrock:<REGION>:<ACCOUNT_ID>:inference-profile/*"
      ]
    }
  ]
}
```

`<REGION>`, `<ACCOUNT_ID>`, `<KNOWLEDGE_BASE_ID>` y `<MODEL_ID>` son específicos de cada despliegue. Si utilizas un inference profile, comprueba los ARN que requiere ese perfil; en algunos casos también habrá que autorizar los modelos de las regiones de destino. No uses comodines más amplios de lo necesario.

Después de crear la política:

1. Crea un usuario IAM dedicado a la ejecución local, sin permisos administrativos, y adjúntale esta política.
2. En la configuración del usuario, crea una access key para uso local (caso de uso **Command Line Interface / Local code**, según lo que muestre la consola).
3. Copia la clave de acceso y la clave secreta en el archivo `.env` local. La clave secreta solo se muestra al crearla; guárdala de forma segura. No la publiques ni la subas a Git.

Para un entorno de trabajo, prefiere credenciales temporales mediante AWS IAM Identity Center o un rol cuando sea posible. Si utilizas credenciales temporales, boto3 también necesita `AWS_SESSION_TOKEN`.

## Configuración local

Crea tu archivo `.env` a partir de la plantilla:

```bash
cp .env.example .env
```

Completa los valores necesarios:

| Variable | Descripción |
| --- | --- |
| `PORT` | Puerto de Streamlit dentro del contenedor. La plantilla usa `3001`. |
| `AWS_DEFAULT_REGION` | Región AWS de la Knowledge Base y del modelo. No se asigna una región predeterminada en `config.py`. |
| `KNOWLEDGE_BASE_ID` | ID de la Knowledge Base de Bedrock creada anteriormente. |
| `AWS_ACCESS_KEY_ID` | Clave de acceso IAM para ejecución local, si no usarás otro proveedor de credenciales de boto3. |
| `AWS_SECRET_ACCESS_KEY` | Clave secreta correspondiente a la access key. |
| `AWS_SESSION_TOKEN` | Opcional: token requerido junto con claves temporales. Añádelo a `.env` solo cuando corresponda. |
| `BEDROCK_MODEL_ID` | ID exacto del modelo (o del inference profile) que invocará Bedrock. |
| `MAX_TOKENS` | Límite máximo de tokens de salida. La plantilla usa `1024`; ajústalo según el modelo y tu caso de uso. |
| `SYSTEM_PROMPT` | Instrucción base del asistente. Si se omite, `config.py` usa su prompt en español. |

`config.py` carga `.env` con `override=True`, por lo que las variables definidas allí reemplazan las variables de entorno existentes en el proceso. Si usarás un perfil de AWS u otro proveedor de credenciales, elimina de tu `.env` las líneas vacías `AWS_ACCESS_KEY_ID` y `AWS_SECRET_ACCESS_KEY` para evitar que interfieran con las credenciales ya configuradas. No subas el `.env`: está excluido de Git.

`AWS_DEFAULT_REGION`, `KNOWLEDGE_BASE_ID`, `BEDROCK_MODEL_ID` y `MAX_TOKENS` deben tener valores válidos. En particular, `MAX_TOKENS` debe ser un entero. `SYSTEM_PROMPT` es opcional.

## Ejecutar con Docker

Desde la raíz del proyecto, donde está el `Dockerfile`, construye y ejecuta la imagen:

```bash
docker build -t chat-llm .
docker run --rm --env-file .env -p 3001:3001 chat-llm
```

La aplicación estará disponible en [http://localhost:3001](http://localhost:3001). Si cambias `PORT` en `.env`, ajusta también el puerto del lado del host en `-p HOST_PORT:CONTAINER_PORT`; el puerto del contenedor debe coincidir con `PORT`.

## Ejecutar directamente con Python (opcional)

Desde la raíz del proyecto:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run src/app.py --server.port 3001
```

En Windows PowerShell, activa el entorno con:

```powershell
.\.venv\Scripts\Activate.ps1
```

Luego abre [http://localhost:3001](http://localhost:3001).
