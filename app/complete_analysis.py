from typing import Dict, Any
from .rag_pipeline import PrivacyPolicyRAG
from .llm_scorer import LLMPrivacyScorer


class CompletePrivacyAnalyzer:
    """
    Core Analysis Engine.
    1. Retrieval (Qdrant)
    2. GDPR Contextualization (Qdrant)
    3. Scoring (LLM)
    """

    def __init__(self, llmObj, gdprComplianceCheckerObj, privacyPolicyRetrieverObj):
        print("   Initializing Complete Analyzer...")
        self.rag = PrivacyPolicyRAG(llmObj, privacyPolicyRetrieverObj)
        self.scorer = LLMPrivacyScorer(llmObj)
        self.gdpr = gdprComplianceCheckerObj
        print("   ✅ Analyzer Ready")

    def comprehensive_policy_analysis(
        self, company_filter: str, top_k: int = 15
    ) -> Dict[str, Any]:
        """
        Performs the deep-dive analysis.
        Returns structured scoring data (no explanations/recommendations).
        """
        print(f"📊 Running comprehensive analysis for: {company_filter}")

        # 1. Retrieve Policy Chunks
        # We search for broad terms to get a representative sample of the policy
        broad_query = "data collection sharing user rights security retention"
        data_collection_retrieval = self.rag.retriever.retrieve_with_context_window(
            query="data collection usage personal information",
            top_k=3,
            company_filter=company_filter,
        )

        sharing_retrieval = self.rag.retriever.retrieve_with_context_window(
            query="data sharing third party", top_k=3, company_filter=company_filter
        )
        user_rights_retrival = self.rag.retriever.retrieve_with_context_window(
            query="user rights consent opt-out opt",
            top_k=3,
            company_filter=company_filter,
        )
        data_security_retrieval = self.rag.retriever.retrieve_with_context_window(
            query="data security encryption", top_k=3, company_filter=company_filter
        )
        data_retention_retrieval = self.rag.retriever.retrieve_with_context_window(
            query="data retention data stored", top_k=3, company_filter=company_filter
        )
        children_privacy = self.rag.retriever.retrieve_with_context_window(
            query="children under 18 underage", top_k=3, company_filter=company_filter
        )
        # retrieval = self.rag.retriever.retrieve_with_context_window(
        #     query=broad_query, top_k=top_k, company_filter=company_filter
        # )
        retrieval_results = [
            data_collection_retrieval,
            sharing_retrieval,
            user_rights_retrival,
            data_security_retrieval,
            data_retention_retrieval,
            children_privacy,
        ]
        print(data_collection_retrieval)
        resultant_chunks = []
        for r in retrieval_results:
            resultant_chunks.extend(r["chunks"])
        retrieval = {"chunks": resultant_chunks}
        chunks = retrieval["chunks"]
        if not chunks:
            print(f"   ❌ No chunks found for {company_filter}")
            return {
                "success": False,
                "error": f"No policy data found for {company_filter}. Please check the company name.",
            }

        print(f"   📥 Retrieved {len(chunks)} chunks from Qdrant")

        # 2. Retrieve GDPR Context
        # We take the most relevant chunk text to find matching GDPR articles
        gdpr_context_str = ""
        if chunks and self.gdpr.client:
            print("   ⚖️ Fetching relevant GDPR articles...")
            # Use the first 2 chunks to find relevant GDPR context
            combined_text = chunks[0]["text"][:1000]
            gdpr_context_str = self.gdpr.get_gdpr_context_string(combined_text)

        # 3. Execute Scoring
        # This is the single expensive LLM call
        score_result = self.scorer.score_policy_chunks(
            chunks, gdpr_context=gdpr_context_str
        )

        if score_result["overall_score"] == 0 and not score_result.get(
            "category_scores"
        ):
            return {"success": False, "error": "LLM failed to generate scores."}

        # 4. Return Data
        return {
            "success": True,
            "company": company_filter,
            "score_result": score_result,
            "metadata": {
                "chunks_analyzed": len(chunks),
                "gdpr_referenced": bool(gdpr_context_str),
            },
        }
