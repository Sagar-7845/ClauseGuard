import os
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer

load_dotenv()

QDRANT_HOST = os.getenv("QDRANT_HOST", "localhost")
QDRANT_PORT = int(os.getenv("QDRANT_PORT", 6333))
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "privacy_policies")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "intfloat/e5-large-v2")

print(f"   Initializing components...")
print(f"   Model: {EMBEDDING_MODEL}")
print(f"   Collection: {COLLECTION_NAME}\n")

# Initialize
client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)
model = SentenceTransformer(EMBEDDING_MODEL)

print(f"✅ Model loaded: {model.get_sentence_embedding_dimension()}-dim embeddings\n")


def search(query: str, top_k: int = 3):
    """Search for relevant chunks."""
    print(f"🔍 Query: '{query}'")

    # Generate query embedding
    query_vector = model.encode(
        query, convert_to_tensor=False, normalize_embeddings=True
    )

    # Search in Qdrant
    results = client.search(
        collection_name=COLLECTION_NAME, query_vector=query_vector.tolist(), limit=top_k
    )

    print(f"Found {len(results)} results\n")

    for i, result in enumerate(results, 1):
        print(f"{'='*70}")
        print(f"Result {i} | Score: {result.score:.4f}")
        print(f"{'='*70}")
        print(f"Company: {result.payload['company']}")
        print(f"Section: {result.payload['section_heading']}")
        print(f"Filename: {result.payload['filename']}")
        print(f"Tokens: {result.payload['token_count']}")
        print(f"\nText Preview:")
        print(f"{result.payload['text'][:300]}...")
        print()


if __name__ == "__main__":
    # Test queries
    test_queries = [
        "What data do you collect from users?",
        "How is my data shared with third parties?",
        "Can I delete my personal information?",
    ]

    for idx, query in enumerate(test_queries, 1):
        print(f"\n{'#'*70}")
        print(f"TEST QUERY {idx}/3")
        print(f"{'#'*70}\n")
        search(query)

        if idx < len(test_queries):
            print("\n" + "." * 70 + "\n")

    print("\n✅ All test queries completed!")
