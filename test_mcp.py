import asyncio
import json

from mcp import Client

from server import mcp


async def main() -> None:
    async with Client(mcp) as client:
        result = await client.call_tool(
            "semantic_search",
            {
                "query": "How can I make a habit easier to maintain?",
                "top_k": 5,
            },
        )

        print(
            json.dumps(
                result.structured_content,
                indent=2,
            )
        )


if __name__ == "__main__":
    asyncio.run(main())