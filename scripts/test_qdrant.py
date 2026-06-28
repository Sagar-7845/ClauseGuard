from qdrant_client import QdrantClient
import os
from dotenv import load_dotenv

load_dotenv()

QDRANT_HOST = os.getenv("QDRANT_HOST")
QDRANT_PORT = int(os.getenv("QDRANT_PORT"))

try:
    client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)
    collections = client.get_collections()
    print("✅ Successfully connected to Qdrant!")
    print(f"📊 Collections: {collections}")
except Exception as e:
    print(f"❌ Connection failed: {e}")