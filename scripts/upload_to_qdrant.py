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
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "privacy_policies")

def load_data():
    """Load chunks and embeddings."""
    print("Loading data files...")
    
    # Load chunks
    chunks = []
    with open('data/chunks_with_embeddings.jsonl', 'r', encoding='utf-8') as f:
        for line in f:
            chunks.append(json.loads(line))
    
    # Load embeddings
    embeddings = np.load('data/embeddings.npy')
    
    print(f"✅ Loaded {len(chunks)} chunks")
    print(f"✅ Loaded {embeddings.shape[0]} embeddings (dim: {embeddings.shape[1]})")
    
    return chunks, embeddings

def create_collection(client: QdrantClient, embedding_dim: int):
    """Create or recreate Qdrant collection."""
    print(f"\nSetting up collection: {COLLECTION_NAME}")
    
    # Check if collection exists
    collections = client.get_collections().collections
    collection_exists = any(col.name == COLLECTION_NAME for col in collections)
    
    if collection_exists:
        print(f"Collection '{COLLECTION_NAME}' already exists")
        response = input("   Delete and recreate? (yes/no): ").strip().lower()
        if response == 'yes':
            client.delete_collection(collection_name=COLLECTION_NAME)
            print(f"Deleted existing collection")
        else:
            print("❌ Aborting. Please use a different collection name.")
            return False
    
    # Create collection
    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(
            size=embedding_dim,
            distance=Distance.COSINE  # Cosine similarity for normalized vectors
        )
    )
    print(f"✅ Created collection with {embedding_dim}-dim vectors")
    return True

def prepare_points(chunks: list, embeddings: np.ndarray):
    """Prepare points for Qdrant upload."""
    points = []
    
    for i, chunk in enumerate(chunks):
        # Create payload (metadata)
        payload = {
            'chunk_id': chunk['chunk_id'],
            'doc_hash': chunk['doc_hash'],
            'company': chunk['company'],
            'filename': chunk['filename'],
            'section_heading': chunk['section_heading'],
            'heading_type': chunk['heading_type'],
            'text': chunk['text'],
            'token_count': chunk['token_count'],
            'char_start': chunk['char_start'],
            'char_end': chunk['char_end']
        }
        
        # Create point
        point = PointStruct(
            id=i,  # Use index as ID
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
            collection_name=COLLECTION_NAME,
            points=batch
        )
    
    print("✅ Upload complete!")

def verify_upload(client: QdrantClient, expected_count: int):
    """Verify that all points were uploaded correctly."""
    print(f"\nVerifying upload...")
    
    collection_info = client.get_collection(collection_name=COLLECTION_NAME)
    actual_count = collection_info.points_count
    
    print(f"   Expected points: {expected_count}")
    print(f"   Actual points: {actual_count}")
    
    if actual_count == expected_count:
        print("   ✅ Verification successful!")
        return True
    else:
        print("   ❌ Mismatch! Some points may not have uploaded.")
        return False

def test_search(client: QdrantClient):
    """Test search functionality with a sample query."""
    print(f"\n🧪 Testing search functionality...")

    # Scroll must explicitly request vector now
    scroll_result = client.scroll(
        collection_name=COLLECTION_NAME,
        with_vectors=True,  # 👈 ADD THIS
        limit=1
    )

    if scroll_result[0]:
        test_point = scroll_result[0][0]
        test_vector = test_point.vector

        # New syntax (uses query_points instead of deprecated search)
        search_results = client.query_points(
            collection_name=COLLECTION_NAME,
            query=test_vector,
            limit=3
        )

        print(f"   Query: First chunk from database")
        print(f"   Results found: {len(search_results.points)}")
        print(f"   Top match score: {search_results.points[0].score:.4f}")
        print(f"   Top match company: {search_results.points[0].payload['company']}")
        print("   ✅ Search working correctly!")
        return True
    else:
        print("   ❌ No points found in collection")
        return False

def main():
    print("="*70)
    print("QDRANT UPLOAD")
    print("="*70)
    
    # Connect to Qdrant
    print(f"\nConnecting to Qdrant at {QDRANT_HOST}:{QDRANT_PORT}...")
    client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)
    print("✅ Connected successfully")
    
    # Load data
    chunks, embeddings = load_data()
    embedding_dim = embeddings.shape[1]
    
    # Create collection
    if not create_collection(client, embedding_dim):
        return
    
    # Prepare points
    print(f"\nPreparing {len(chunks)} points for upload...")
    points = prepare_points(chunks, embeddings)
    print("✅ Points prepared")
    
    # Upload points
    upload_points(client, points)
    
    # Verify upload
    verify_upload(client, len(chunks))
    
    # Test search
    test_search(client)
    
    # Final summary
    print("\n" + "="*70)
    print("UPLOAD COMPLETE")
    print("="*70)
    print(f"Collection: {COLLECTION_NAME}")
    print(f"Total points: {len(chunks)}")
    print(f"Vector dimension: {embedding_dim}")
    print(f"Distance metric: COSINE")
    print("="*70)
    print("\n✅ Qdrant is ready for queries!")

if __name__ == "__main__":
    main()