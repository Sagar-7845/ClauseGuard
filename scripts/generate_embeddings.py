import json
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer
from tqdm import tqdm
import os
from dotenv import load_dotenv

load_dotenv()

EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "intfloat/e5-large-v2")


def load_chunks(chunks_file: str = "data/chunks.jsonl") -> list:
    """Load all chunks from JSONL file."""
    chunks = []
    with open(chunks_file, "r", encoding="utf-8") as f:
        for line in f:
            chunks.append(json.loads(line))
    return chunks


def generate_embeddings(
    chunks: list, model_name: str = EMBEDDING_MODEL, batch_size: int = 32
):
    """
    Generate embeddings for all chunks using sentence-transformers.
    Returns: numpy array of embeddings
    """
    print(f"Loading embedding model: {model_name}")
    print("This may take a minute on first run (downloading model)...\n")

    model = SentenceTransformer(model_name)

    # Extract texts from chunks
    texts = [chunk["text"] for chunk in chunks]

    print(f"Generating embeddings for {len(texts)} chunks...")
    print(f"Batch size: {batch_size}")
    print(f"Model output dimension: {model.get_sentence_embedding_dimension()}\n")

    # Generate embeddings in batches with progress bar
    embeddings = model.encode(
        texts,
        batch_size=batch_size,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True,  # Normalize for cosine similarity
    )

    return embeddings, model.get_sentence_embedding_dimension()


def save_embeddings_and_chunks(
    chunks: list, embeddings: np.ndarray, output_dir: str = "data"
):
    """
    Save embeddings and enhanced chunks with embedding info.
    """
    # Save embeddings as numpy array
    embeddings_file = Path(output_dir) / "embeddings.npy"
    np.save(embeddings_file, embeddings)

    # Create enhanced chunks with metadata for Qdrant
    enhanced_chunks = []
    for i, chunk in enumerate(chunks):
        enhanced_chunk = chunk.copy()
        enhanced_chunk["embedding_index"] = i
        enhanced_chunk["embedding_dim"] = embeddings.shape[1]
        enhanced_chunks.append(enhanced_chunk)

    # Save enhanced chunks
    enhanced_file = Path(output_dir) / "chunks_with_embeddings.jsonl"
    with open(enhanced_file, "w", encoding="utf-8") as f:
        for chunk in enhanced_chunks:
            f.write(json.dumps(chunk, ensure_ascii=False) + "\n")

    return embeddings_file, enhanced_file


def main():
    print("=" * 70)
    print("EMBEDDING GENERATION")
    print("=" * 70)

    # Load chunks
    print("Loading chunks from data/chunks.jsonl...")
    chunks = load_chunks()
    print(f"✅ Loaded {len(chunks)} chunks\n")

    # Generate embeddings
    embeddings, embedding_dim = generate_embeddings(chunks)

    # Save results
    print("\n💾 Saving embeddings and enhanced chunks...")
    emb_file, chunks_file = save_embeddings_and_chunks(chunks, embeddings)

    # Print summary
    print("\n" + "=" * 70)
    print("EMBEDDING GENERATION COMPLETE")
    print("=" * 70)
    print(f"✅ Total chunks embedded: {len(chunks)}")
    print(f"Embedding dimension: {embedding_dim}")
    print(f"Embeddings saved to: {emb_file}")
    print(f"Enhanced chunks saved to: {chunks_file}")
    print(f"Embeddings file size: {emb_file.stat().st_size / 1024 / 1024:.2f} MB")
    print("=" * 70)

    # Verify shapes
    print(f"\n🔍 Verification:")
    print(f"   Embeddings shape: {embeddings.shape}")
    print(f"   Expected: ({len(chunks)}, {embedding_dim})")
    print(f"   ✅ Match!" if embeddings.shape[0] == len(chunks) else "   ❌ Mismatch!")


if __name__ == "__main__":
    main()
