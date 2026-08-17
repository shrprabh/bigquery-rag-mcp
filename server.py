from __future__ import annotations

import logging
import os
import re
from typing import Annotated

from google.cloud import bigquery
from mcp.server import MCPServer
from mcp.server.transport_security import TransportSecuritySettings
from mcp.types import ToolAnnotations
from pydantic import BaseModel, Field
from starlette.requests import Request
from starlette.responses import JSONResponse


PROJECT_ID = os.getenv(
    "GOOGLE_CLOUD_PROJECT",
    "bigquery-semantic-search",
)
DATASET_ID = os.getenv(
    "BQ_DATASET",
    "atomic_habits_rag",
)
BQ_LOCATION = os.getenv(
    "BQ_LOCATION",
    "us-central1",
)
EMBEDDING_DIM = int(
    os.getenv("EMBEDDING_DIM", "1536")
)


def validate_identifier(value: str, name: str) -> str:
    """Prevent unsafe values from being inserted into SQL identifiers."""
    if not re.fullmatch(r"[A-Za-z0-9_-]+", value):
        raise RuntimeError(f"Invalid {name}: {value!r}")
    return value


validate_identifier(PROJECT_ID, "project ID")
validate_identifier(DATASET_ID, "dataset ID")

MODEL_ID = f"{PROJECT_ID}.{DATASET_ID}.embedding_model"
TABLE_ID = f"{PROJECT_ID}.{DATASET_ID}.article_embeddings"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

bigquery_client = bigquery.Client(project=PROJECT_ID)


class SearchHit(BaseModel):
    chunk_id: int
    document_id: str
    content: str
    title: str
    author: str | None = None
    source: str
    page_start: int | None = None
    page_end: int | None = None
    chapter: str | None = None
    section: str | None = None
    distance: float
    similarity: float


class SearchResponse(BaseModel):
    query: str
    result_count: int
    results: list[SearchHit]


SearchResponse.model_rebuild()


SEARCH_SQL = f"""
WITH query_embedding AS (
  SELECT embedding
  FROM AI.GENERATE_EMBEDDING(
    MODEL `{MODEL_ID}`,
    (
      SELECT @query_text AS content
    ),
    STRUCT(
      'RETRIEVAL_QUERY' AS task_type,
      {EMBEDDING_DIM} AS output_dimensionality
    )
  )
  WHERE COALESCE(status, '') = ''
)

SELECT
  base.chunk_id,
  base.document_id,
  base.content,
  base.title,
  base.author,
  base.source,
  base.page_start,
  base.page_end,
  base.chapter,
  base.section,
  distance,
  1 - distance AS similarity
FROM VECTOR_SEARCH(
  TABLE `{TABLE_ID}`,
  'embedding',
  (
    SELECT embedding
    FROM query_embedding
  ),
  'embedding',
  top_k => 10,
  distance_type => 'COSINE',
  options => '{{"use_brute_force":true}}'
)
ORDER BY distance
"""


mcp = MCPServer(
    "BigQuery Semantic Search",
    instructions=(
        "Search the Atomic Habits knowledge base using semantic search. "
        "Use the returned source and page information when citing results."
    ),
)


@mcp.tool(
    title="Search Atomic Habits",
    annotations=ToolAnnotations(
        read_only_hint=True,
        open_world_hint=False,
    ),
)
def semantic_search(
    query: Annotated[
        str,
        Field(
            min_length=2,
            max_length=500,
            description="A natural-language question to search for.",
        ),
    ],
    top_k: Annotated[
        int,
        Field(
            ge=1,
            le=10,
            description="Number of results to return.",
        ),
    ] = 5,
) -> SearchResponse:
    """
    Find passages that are semantically relevant to a question.

    This tool retrieves source passages only. It does not generate an answer.
    """
    normalized_query = query.strip()

    if not normalized_query:
        raise ValueError("The search query cannot be blank.")

    logger.info(
        "Running semantic search with top_k=%s",
        top_k,
    )

    job_config = bigquery.QueryJobConfig(
        query_parameters=[
            bigquery.ScalarQueryParameter(
                "query_text",
                "STRING",
                normalized_query,
            )
        ]
    )

    try:
        query_job = bigquery_client.query(
            SEARCH_SQL,
            job_config=job_config,
            location=BQ_LOCATION,
        )

        rows = list(query_job.result())

    except Exception as exc:
        logger.exception("BigQuery semantic search failed")
        raise RuntimeError(
            "Semantic search could not be completed."
        ) from exc

    # BigQuery returns the best 10. Return only the number requested.
    rows = rows[:top_k]

    results = [
        SearchHit(
            chunk_id=int(row["chunk_id"]),
            document_id=str(row["document_id"]),
            content=str(row["content"]),
            title=str(row["title"]),
            author=row["author"],
            source=str(row["source"]),
            page_start=row["page_start"],
            page_end=row["page_end"],
            chapter=row["chapter"],
            section=row["section"],
            distance=float(row["distance"]),
            similarity=float(row["similarity"]),
        )
        for row in rows
    ]

    return SearchResponse(
        query=normalized_query,
        result_count=len(results),
        results=results,
    )


@mcp.custom_route("/health", methods=["GET"])
async def health(_: Request) -> JSONResponse:
    return JSONResponse({"status": "healthy"})


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))

    run_options = {
        "transport": "streamable-http",
        "host": "0.0.0.0",
        "port": port,
        "streamable_http_path": "/mcp",
        "json_response": True,
        "stateless_http": True,
    }

    # Cloud Run acts as the trusted reverse proxy.
    if os.getenv("K_SERVICE"):
        run_options["transport_security"] = TransportSecuritySettings(
            enable_dns_rebinding_protection=False
        )

    mcp.run(**run_options)