"""
CHUNK 03 — RAG Pipeline + Vector DB (ChromaDB)
================================================
Covers:
- Document loading & chunking
- Embedding generation
- ChromaDB vector store
- Similarity search
- Full RAG pipeline (retrieve + generate)
"""

import os
import anthropic
import chromadb
from chromadb.utils import embedding_functions
from dotenv import load_dotenv

load_dotenv()

# ── Setup ─────────────────────────────────────────────────────
client     = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
chroma     = chromadb.Client()
embedder   = embedding_functions.SentenceTransformerEmbeddingFunction(
                 model_name="all-MiniLM-L6-v2"
             )
collection = chroma.get_or_create_collection(
                 name="knowledge_base",
                 embedding_function=embedder
             )

# ── Step 1: Load & Chunk Documents ───────────────────────────
def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    """Split text into overlapping chunks"""
    chunks = []
    start  = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - overlap
    return chunks


def load_documents(docs: list[dict]) -> None:
    """Add documents to vector store"""
    all_chunks = []
    all_ids    = []
    all_metas  = []

    for doc in docs:
        chunks = chunk_text(doc["content"])
        for i, chunk in enumerate(chunks):
            all_chunks.append(chunk)
            all_ids.append(f"{doc['id']}_chunk_{i}")
            all_metas.append({"source": doc["id"], "title": doc.get("title", "")})

    collection.add(documents=all_chunks, ids=all_ids, metadatas=all_metas)
    print(f"✅ Loaded {len(all_chunks)} chunks into vector DB")


# ── Step 2: Retrieve Relevant Chunks ─────────────────────────
def retrieve(query: str, top_k: int = 3) -> list[str]:
    """Find most relevant chunks for a query"""
    results = collection.query(query_texts=[query], n_results=top_k)
    return results["documents"][0]


# ── Step 3: Generate Answer with Context ─────────────────────
def generate(query: str, context_chunks: list[str]) -> str:
    """Generate answer using retrieved context"""
    context = "\n\n".join(context_chunks)
    prompt  = f"""Use the following context to answer the question.
If the answer is not in the context, say "I don't know."

Context:
{context}

Question: {query}
Answer:"""

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}]
    )
    return response.content[0].text


# ── Full RAG Pipeline ─────────────────────────────────────────
def rag_query(question: str) -> str:
    """Complete RAG: retrieve → generate"""
    print(f"\n🔍 Query: {question}")
    chunks  = retrieve(question)
    print(f"📄 Retrieved {len(chunks)} chunks")
    answer  = generate(question, chunks)
    print(f"💬 Answer: {answer}")
    return answer


# ── Demo ──────────────────────────────────────────────────────
if __name__ == "__main__":
    # Sample knowledge base
    documents = [
        {
            "id": "doc1",
            "title": "JWT Security",
            "content": """JWT (JSON Web Token) is a compact, URL-safe token format used for
            authentication. It contains three parts: header, payload, and signature.
            JWTs are stateless — the server doesn't need to store session data.
            Always use HTTPS and set short expiration times for security.
            Never store sensitive data in the JWT payload as it is base64 encoded, not encrypted."""
        },
        {
            "id": "doc2",
            "title": "RAG Systems",
            "content": """Retrieval-Augmented Generation (RAG) combines information retrieval
            with language model generation. It retrieves relevant documents from a knowledge base
            and uses them as context for the LLM. This reduces hallucinations and keeps responses
            grounded in factual data. Vector databases like ChromaDB, Pinecone, and Weaviate
            are commonly used for storing and retrieving embeddings."""
        },
        {
            "id": "doc3",
            "title": "API Security",
            "content": """Securing APIs requires multiple layers: authentication (JWT, API keys),
            authorization (RBAC), rate limiting, input validation, HTTPS enforcement, and CORS
            configuration. Always store API keys in environment variables. Rotate keys regularly
            and monitor for unusual access patterns."""
        }
    ]

    load_documents(documents)

    # Test queries
    rag_query("How do I secure a JWT token?")
    rag_query("What is RAG and how does it work?")
    rag_query("How should I store API keys?")
