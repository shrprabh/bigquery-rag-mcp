# Hi, I'm Shreyas Prabhakar ðŸ‘‹

I am passionate about computer science and building software that solves practical problems. My interests include AI agents, retrieval-augmented generation, cloud-native applications, full-stack development, and enterprise integrations.

- Previously contributed at Lawrence Berkeley National Laboratory
- Based in the United States
- [LinkedIn](https://www.linkedin.com/in/shreyasprabhakar)
- [Medium](https://medium.com/@pshreyasgowda1997)

## Featured project: Secure Document-Grounded AI Assistant

I designed and deployed a two-service RAG architecture on Google Cloud. The retrieval service is isolated from the public application, and each layer uses a dedicated identity and responsibility.

```text
Firebase-hosted React application
        â”‚ Google sign-in + Firebase ID token
        â–¼
Google ADK Agent API on Cloud Run
        â”‚ service-to-service identity token
        â–¼
Private MCP retrieval service on Cloud Run
        â”‚
        â–¼
BigQuery embeddings + cosine vector search
```

### 1. [BigQuery RAG MCP Server](https://github.com/shrprabh/bigquery-rag-mcp)

The private retrieval layer. It exposes a typed, read-only MCP `semantic_search` tool that generates query embeddings in BigQuery, runs cosine vector search, and returns passages with source and page metadata.

**Technologies:** Python, MCP Python SDK, BigQuery, BigQuery ML, vector search, Cloud Run, IAM

### 2. [Atomic Habits ADK RAG Assistant](https://github.com/shrprabh/atomic-habits-adk-rag)

The application layer. It uses Google ADK and Gemini to call the private MCP service, verifies Firebase Google sign-in through FastAPI, and serves a React chatbot through Firebase Hosting.

**Technologies:** Google ADK, Gemini, Vertex AI, FastAPI, React, Firebase Authentication, Firebase Hosting, Cloud Run

**Live demo:** [bigquery-semantic-search.web.app](https://bigquery-semantic-search.web.app)

## What this project demonstrates

- Retrieval-augmented generation with source/page grounding
- BigQuery vector embeddings and semantic search
- MCP tool design and structured outputs
- Google ADK agent orchestration
- Secure Cloud Run service-to-service authentication
- Firebase end-user authentication
- Full-stack API and React deployment
- Least-privilege separation between the Agent and retrieval services

## Suggested GitHub repository metadata

### `bigquery-rag-mcp`

**Description:**

> Private MCP semantic-search service using BigQuery embeddings, cosine vector search, structured citations, and Cloud Run IAM.

**Website:**

> https://github.com/shrprabh/atomic-habits-adk-rag

**Topics:**

```text
mcp bigquery vector-search embeddings rag semantic-search python cloud-run google-cloud
```

### `atomic-habits-adk-rag`

**Description:**

> Authenticated full-stack RAG assistant using Google ADK, Gemini, private MCP retrieval, React, Firebase, and Cloud Run.

**Website:**

> https://bigquery-semantic-search.web.app

**Topics:**

```text
google-adk gemini vertex-ai rag mcp fastapi react firebase cloud-run
```

## Profile setup

1. Create a public repository named exactly `shrprabh` if a profile README repository does not already exist.
2. Put the desired profile content in that repository's `README.md`.
3. On the GitHub profile, select **Customize your pins**.
4. Pin `bigquery-rag-mcp` and `atomic-habits-adk-rag` together.
5. Present the MCP repository first because it documents the prerequisite retrieval layer; link forward to the ADK repository.
6. In the ADK repository, link back to the MCP repository and include the live Firebase demo URL.