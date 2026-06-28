import os
import logging
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer

# Load environment variables
load_dotenv()

# Configure logging
logger = logging.getLogger("gdpr_compliance")
logger.setLevel(logging.INFO)

# Config constants
QDRANT_HOST = os.getenv("QDRANT_HOST", "localhost")
QDRANT_PORT = int(os.getenv("QDRANT_PORT", 6333))
GDPR_COLLECTION = "gdpr_reference"
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "intfloat/e5-large-v2")


class GDPRComplianceChecker:
    """
    Handles GDPR contextual retrieval from Qdrant.
    Used by the Scorer to ground analysis in real legal text.
    """

    def __init__(self):
        print("   Initializing GDPR Compliance Checker...")
        try:
            self.client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)
            # Verify connection
            self.client.get_collections()

            self.model = SentenceTransformer(EMBEDDING_MODEL)
            print(f"   ✅ Connected to Qdrant ({GDPR_COLLECTION})")
        except Exception as e:
            print(f"   ⚠️ Connection failed: {e}")
            logger.error(f"Qdrant Connection Error: {e}")
            self.client = None
            self.model = None

    def find_relevant_gdpr_articles(
        self, policy_text: str, top_k: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Find GDPR articles semantically similar to the provided policy text.
        """
        if not self.client or not self.model:
            logger.warning(
                "GDPR Checker not initialized properly. Returning empty list."
            )
            return []

        try:
            # Generate embedding for the policy text
            query_vector = self.model.encode(
                policy_text, convert_to_tensor=False, normalize_embeddings=True
            ).tolist()

            # Search Qdrant
            results = self.client.search(
                collection_name=GDPR_COLLECTION, query_vector=query_vector, limit=top_k
            )

            # Format results
            articles = []
            for hit in results:
                payload = hit.payload
                articles.append(
                    {
                        "article_number": payload.get("article_number"),
                        "title": payload.get("article_title", "Unknown Title"),
                        "text": payload.get("text", ""),
                        "score": hit.score,
                    }
                )

            return articles

        except Exception as e:
            logger.error(f"GDPR Search failed: {e}")
            return []

    def get_gdpr_context_string(self, policy_text: str) -> str:
        """
        Helper method to get a formatted string of GDPR articles for LLM prompts.
        """
        articles = self.find_relevant_gdpr_articles(policy_text)

        if not articles:
            return "No specific GDPR articles found for this context."

        context_str = "RELEVANT GDPR ARTICLES:\n"
        for art in articles:
            context_str += (
                f"- Article {art['article_number']} ({art['title']}): "
                f"{art['text'][:300]}...\n"
            )
        return context_str
