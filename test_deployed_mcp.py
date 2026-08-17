import asyncio
import json
import os

import httpx
from google.auth.transport.requests import Request
from google.oauth2 import id_token
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from mcp.types import TextContent


MCP_URL = os.getenv(
    "MCP_URL",
    "https://bigquery-rag-mcp-nfp4nl2vna-uc.a.run.app",
).rstrip("/")


async def main() -> None:
    question = input("Ask a question: ").strip()

    if not question:
        raise ValueError("Question cannot be empty.")

    # Identity token for your private Cloud Run MCP service.
    token = id_token.fetch_id_token(Request(), MCP_URL)

    async with httpx.AsyncClient(
        headers={"Authorization": f"Bearer {token}"},
        timeout=httpx.Timeout(30.0, read=300.0),
        follow_redirects=True,
    ) as http_client:
        async with streamable_http_client(
            f"{MCP_URL}/mcp",
            http_client=http_client,
        ) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()

                result = await session.call_tool(
                    "semantic_search",
                    {
                        "query": question,
                        "top_k": 5,
                    },
                )

    print("\nRetrieved results:\n")

    # Some MCP SDK result versions return structured data here.
    if result.structured_content is not None:
        print(
            json.dumps(
                result.structured_content,
                indent=2,
                ensure_ascii=False,
            )
        )
        return

    # Other versions return the same JSON as text content.
    for item in result.content:
        if isinstance(item, TextContent):
            try:
                print(
                    json.dumps(
                        json.loads(item.text),
                        indent=2,
                        ensure_ascii=False,
                    )
                )
            except json.JSONDecodeError:
                print(item.text)


if __name__ == "__main__":
    asyncio.run(main())