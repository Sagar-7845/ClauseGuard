import json
import numpy as np
import os
from pathlib import Path
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from tqdm import tqdm
from dotenv import load_dotenv

load_dotenv()

# Configuration
QDRANT_HOST = os.getenv("QDRANT_HOST", "localhost")
QDRANT_PORT = int(os.getenv("QDRANT_PORT", 6333))
GDPR_COLLECTION_NAME = "gdpr_reference"

def load_data():
    """Load GDPR chunks and embeddings."""
    print("Loading GDPR data files...")
    
    # Load chunks
    chunks = []
    with open('data/gdpr_chunks_with_embeddings.jsonl', 'r', encoding='utf-8') as f:
        for line in f:
            chunks.append(json.loads(line))
    
    # Load embeddings
    embeddings = np.load('data/gdpr_embeddings.npy')
    
    print(f"Loaded {len(chunks)} chunks")
    print(f"Loaded {embeddings.shape[0]} embeddings (dim: {embeddings.shape[1]})")
    
    return chunks, embeddings


def create_collection(client: QdrantClient, embedding_dim: int):
    """Create or recreate GDPR collection in Qdrant."""
    print(f"\nSetting up collection: {GDPR_COLLECTION_NAME}")
    
    # Check if collection exists
    collections = client.get_collections().collections
    collection_exists = any(col.name == GDPR_COLLECTION_NAME for col in collections)
    
    if collection_exists:
        print(f"Collection '{GDPR_COLLECTION_NAME}' already exists")
        response = input("Delete and recreate? (yes/no): ").strip().lower()
        if response == 'yes':
            client.delete_collection(collection_name=GDPR_COLLECTION_NAME)
            print(f"Deleted existing collection")
        else:
            print("Aborting. Please use a different collection name.")
            return False
    
    # Create collection
    client.create_collection(
        collection_name=GDPR_COLLECTION_NAME,
        vectors_config=VectorParams(
            size=embedding_dim,
            distance=Distance.COSINE
        )
    )
    print(f"Created collection with {embedding_dim}-dim vectors")
    return True


def prepare_points(chunks: list, embeddings: np.ndarray):
    """Prepare points for Qdrant upload."""
    points = []
    
    for i, chunk in enumerate(chunks):
        # Create payload (metadata)
        payload = {
            'article_number': chunk['article_number'],
            'article_title': chunk['article_title'],
            'article_name': chunk['article_name'],
            'chapter_number': chunk['chapter_number'],
            'chapter_name': chunk['chapter_name'],
            'text': chunk['text'],
            'chunk_index': chunk['chunk_index'],
            'total_chunks': chunk['total_chunks'],
            'is_complete_article': chunk['is_complete_article'],
            'source': 'GDPR'
        }
        
        # Create point
        point = PointStruct(
            id=i,
            vector=embeddings[i].tolist(),
            payload=payload
        )
        points.append(point)
    
    return points


def upload_points(client: QdrantClient, points: list, batch_size: int = 50):
    """Upload points to Qdrant in batches."""
    print(f"\nUploading {len(points)} points to Qdrant...")
    print(f"Batch size: {batch_size}")
    
    # Upload in batches
    for i in tqdm(range(0, len(points), batch_size), desc="Uploading batches"):
        batch = points[i:i + batch_size]
        client.upsert(
            collection_name=GDPR_COLLECTION_NAME,
            points=batch
        )
    
    print("Upload complete!")


def verify_upload(client: QdrantClient, expected_count: int):
    """Verify that all points were uploaded correctly."""
    print(f"\nVerifying upload...")
    
    collection_info = client.get_collection(collection_name=GDPR_COLLECTION_NAME)
    actual_count = collection_info.points_count
    
    print(f"  Expected points: {expected_count}")
    print(f"  Actual points: {actual_count}")
    
    if actual_count == expected_count:
        print("  Verification successful!")
        return True
    else:
        print("  Mismatch! Some points may not have uploaded.")
        return False


def test_search(client: QdrantClient):
    """Test search functionality with a sample query."""
    print(f"\nTesting GDPR search functionality...")
    
    # Get a random point to test
    scroll_result = client.scroll(
        collection_name=GDPR_COLLECTION_NAME,
        limit=1
    )
    
    if scroll_result[0]:
        test_point = scroll_result[0][0]
        
        # Use query_points instead of deprecated search
        search_results = client.query_points(
            collection_name=GDPR_COLLECTION_NAME,
            query=test_point.vector,
            limit=3
        )
        
        print(f"  Query: Sample GDPR article")
        print(f"  Results found: {len(search_results.points)}")
        if search_results.points:
            print(f"  Top match score: {search_results.points[0].score:.4f}")
            print(f"  Top match: Article {search_results.points[0].payload['article_number']} - {search_results.points[0].payload['article_title']}")
        print("  Search working correctly!")
        return True
    else:
        print("  No points found in collection")
        return False


def main():
    print("="*70)
    print("GDPR QDRANT UPLOAD")
    print("="*70)
    
    # Connect to Qdrant
    print(f"\nConnecting to Qdrant at {QDRANT_HOST}:{QDRANT_PORT}...")
    client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)
    print("Connected successfully")
    
    # Load data
    chunks, embeddings = load_data()
    embedding_dim = embeddings.shape[1]
    
    # Create collection
    if not create_collection(client, embedding_dim):
        return
    
    # Prepare points
    print(f"\nPreparing {len(chunks)} points for upload...")
    points = prepare_points(chunks, embeddings)
    print("Points prepared")
    
    # Upload points
    upload_points(client, points)
    
    # Verify upload
    verify_upload(client, len(chunks))
    
    # Test search
    test_search(client)
    
    # Final summary
    print("\n" + "="*70)
    print("GDPR UPLOAD COMPLETE")
    print("="*70)
    print(f"Collection: {GDPR_COLLECTION_NAME}")
    print(f"Total points: {len(chunks)}")
    print(f"Vector dimension: {embedding_dim}")
    print(f"Distance metric: COSINE")
    print("="*70)
    print("\nGDPR reference database is ready!")
    print("You can now compare privacy policies against GDPR.")


if __name__ == "__main__":
    main()