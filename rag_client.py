import asyncio
import json
import os

from google import genai
from google.genai import types
from mcp import Client

from server import mcp


PROJECT_ID = os.getenv(
    "GOOGLE_CLOUD_PROJECT",
    "bigquery-semantic-search",
)
LOCATION = os.getenv(
    "GOOGLE_CLOUD_LOCATION",
    "us-central1",
)
GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-2.5-flash",
)


SYSTEM_INSTRUCTION = """
You are a document-grounded question-answering assistant.

Rules:
1. Answer using only the retrieved context.
2. Do not use unsupported outside information.
3. If the context does not contain the answer, say:
   "I could not find that information in the provided document."
4. Cite the source and page number after each important claim.
5. Use citations in this format:
   [atomic-habits.pdf, p. 96]
   or [atomic-habits.pdf, pp. 96-97]
6. Paraphrase the source. Do not reproduce lengthy passages.
"""


async def answer_question(question: str) -> str:
    # Retrieval layer: call the MCP tool.
    async with Client(mcp) as mcp_client:
        tool_result = await mcp_client.call_tool(
            "semantic_search",
            {
                "query": question,
                "top_k": 5,
            },
        )

    search_data = tool_result.structured_content or {}

    if not search_data.get("results"):
        return "I could not find that information in the provided document."

    context = json.dumps(
        search_data["results"],
        ensure_ascii=False,
        indent=2,
    )

    prompt = f"""
User question:
{question}

Retrieved context:
{context}

Answer the user question according to the system instructions.
"""

    # Generation layer: Gemini receives only retrieved context.
    gemini_client = genai.Client(
        enterprise=True,
        project=PROJECT_ID,
        location=LOCATION,
    )

    response = await gemini_client.aio.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            temperature=0,
        ),
    )

    return response.text or "No answer was generated."


async def main() -> None:
    question = input("Ask a question: ").strip()

    if not question:
        raise ValueError("Question cannot be empty.")

    answer = await answer_question(question)
    print("\nAnswer:\n")
    print(answer)


if __name__ == "__main__":
    asyncio.run(main())