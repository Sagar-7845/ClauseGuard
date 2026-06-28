import os
from typing import List, Dict, Any
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer
from langchain_core.documents import Document

load_dotenv()

QDRANT_HOST = os.getenv("QDRANT_HOST", "localhost")
QDRANT_PORT = int(os.getenv("QDRANT_PORT", 6333))
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "privacy_policies")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "intfloat/e5-large-v2")


class PrivacyPolicyRetriever:
    """Advanced retriever for privacy policy Q&A with RAG."""

    def __init__(self):
        print("Initializing Privacy Policy Retriever...")
        self.client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)
        self.model = SentenceTransformer(EMBEDDING_MODEL)
        print(f"[OK] Connected to Qdrant collection: {COLLECTION_NAME}")
        print(f"[OK] Loaded embedding model: {EMBEDDING_MODEL}\n")

    # In retriever.py, make sure you're using search() not query_points()

    def retrieve(
        self, query: str, top_k: int = 10, company_filter: str = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant chunks for a query.
        Uses search() method for compatibility.
        """
        # Generate query embedding
        query_vector = self.model.encode(
            query, convert_to_tensor=False, normalize_embeddings=True
        ).tolist()

        # Build search filter if company specified
        search_filter = None
        if company_filter:
            search_filter = {
                "must": [{"key": "company", "match": {"value": company_filter}}]
            }

        # Search in Qdrant using search() method
        results = self.client.search(
            collection_name=COLLECTION_NAME,
            query_vector=query_vector,
            limit=top_k,
            query_filter=search_filter,  # Use query_filter not filter
        )

        # Format results
        retrieved_chunks = []
        for result in results:
            chunk = {
                "chunk_id": result.payload["chunk_id"],
                "company": result.payload["company"],
                "filename": result.payload["filename"],
                "section_heading": result.payload["section_heading"],
                "text": result.payload["text"],
                "token_count": result.payload["token_count"],
                "score": result.score,
                "char_start": result.payload.get("char_start", 0),
                "char_end": result.payload.get("char_end", 0),
            }
            retrieved_chunks.append(chunk)

        return retrieved_chunks

    def retrieve_with_context_window(
        self, query: str, top_k: int = 10, company_filter: str = None
    ) -> Dict[str, Any]:
        """
        Retrieve chunks and prepare formatted context for LLM.

        Returns:
            Dict with 'chunks', 'context', 'sources'
        """
        chunks = self.retrieve(query, top_k, company_filter)

        if not chunks:
            return {"chunks": [], "context": "", "sources": []}

        # Build formatted context for LLM
        context_parts = []
        sources = []

        for i, chunk in enumerate(chunks, 1):
            context_parts.append(
                f"[CHUNK {i}] (Source: {chunk['company']} - {chunk['section_heading']})\n"
                f"{chunk['text']}\n"
            )

            sources.append(
                {
                    "chunk_id": chunk["chunk_id"],
                    "company": chunk["company"],
                    "section": chunk["section_heading"],
                    "score": chunk["score"],
                }
            )

        context = "\n---\n".join(context_parts)

        return {"chunks": chunks, "context": context, "sources": sources}

    def multi_query_retrieve(
        self, query: str, variations: int = 3, top_k_per_query: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Generate query variations and retrieve from multiple perspectives.
        (Placeholder - in production, use LLM to generate variations)
        """
        # Simple query variations for MVP
        query_variations = [
            query,
            f"privacy policy {query}",
            f"data protection {query}",
        ][:variations]

        all_chunks = []
        seen_chunk_ids = set()

        for variant in query_variations:
            chunks = self.retrieve(variant, top_k=top_k_per_query)
            for chunk in chunks:
                if chunk["chunk_id"] not in seen_chunk_ids:
                    all_chunks.append(chunk)
                    seen_chunk_ids.add(chunk["chunk_id"])

        # Sort by score
        all_chunks.sort(key=lambda x: x["score"], reverse=True)
        return all_chunks

    def get_company_list(self) -> List[str]:
        """Get list of all companies in the database."""
        # Scroll through collection to get unique companies
        scroll_result = self.client.scroll(collection_name=COLLECTION_NAME, limit=1000)

        companies = set()
        for point in scroll_result[0]:
            companies.add(point.payload["company"])

        return sorted(list(companies))


# Test function
def test_retriever():
    """Test the retriever functionality."""
    retriever = PrivacyPolicyRetriever()

    # Test 1: Basic retrieval
    print("=" * 70)
    print("TEST 1: Basic Retrieval")
    print("=" * 70)
    query = "What personal data do you collect?"
    result = retriever.retrieve_with_context_window(query, top_k=3)

    print(f"Query: {query}")
    print(f"Retrieved chunks: {len(result['chunks'])}")
    print(f"Context length: {len(result['context'])} chars")
    print(f"\nSources:")
    for source in result["sources"]:
        print(
            f"  - {source['company']} | {source['section']} | Score: {source['score']:.4f}"
        )

    print(f"\nContext Preview (first 500 chars):")
    print(result["context"][:500])
    print("...\n")

    # Test 2: Company filter
    print("=" * 70)
    print("TEST 2: Company Filter (Google)")
    print("=" * 70)
    result = retriever.retrieve_with_context_window(
        "data collection", top_k=2, company_filter="Google En Us"
    )
    print(f"Retrieved chunks: {len(result['chunks'])}")
    for chunk in result["chunks"]:
        print(f"  - {chunk['company']} | Score: {chunk['score']:.4f}")

    # Test 3: Multi-query
    print("\n" + "=" * 70)
    print("TEST 3: Multi-Query Retrieval")
    print("=" * 70)
    chunks = retriever.multi_query_retrieve(
        "third party sharing", variations=3, top_k_per_query=3
    )
    print(f"Total unique chunks: {len(chunks)}")
    print(f"Top 3 results:")
    for chunk in chunks[:3]:
        print(
            f"  - {chunk['company']} | {chunk['section_heading'][:50]} | Score: {chunk['score']:.4f}"
        )

    # Test 4: Get companies
    print("\n" + "=" * 70)
    print("TEST 4: Available Companies")
    print("=" * 70)
    companies = retriever.get_company_list()
    print(f"Total companies: {len(companies)}")
    print("Companies:", ", ".join(companies))

    print("\n[OK] All retriever tests passed!")


if __name__ == "__main__":
    test_retriever()
