from typing import Dict, Any, Optional
from .retriever import PrivacyPolicyRetriever
from .llm_handler import LLMHandler


class PrivacyPolicyRAG:
    """
    Handles User Q&A interactions.
    Retrieves chunks -> Generates Answer.
    """

    def __init__(self, llmObj, privacyPolicyRetrieverObj):
        print("   Initializing RAG Pipeline...")
        self.retriever = privacyPolicyRetrieverObj
        self.llm = llmObj

    def ask_question(
        self, question: str, top_k: int = 5, company_filter: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Retrieves context and answers a specific user question.
        """
        print(f"   ❓ Asking: {question} (Filter: {company_filter})")

        # 1. Retrieve
        retrieval = self.retriever.retrieve_with_context_window(
            query=question, top_k=top_k, company_filter=company_filter
        )

        if not retrieval["chunks"]:
            return {
                "success": False,
                "answer": "I couldn't find any relevant information in the privacy policy to answer that question.",
                "sources": [],
            }

        # 2. Prompt
        context = retrieval["context"]
        prompt = f"""
        You are a helpful Privacy Assistant. Answer the user's question in detail based ONLY on the provided policy context.

        CONTEXT:
        {context[:3000]}

        USER QUESTION: 
        {question}

        OUTPUT FORMAT (Strict JSON):
        {{
            "answer": "Your clear, concise answer here.",
            "confidence": "High/Medium/Low",
            "evidence": ["Quote 1 from context", "Quote 2 from context"]
        }}
        """

        # 3. Generate
        result = self.llm.generate_response(prompt)

        if result["success"]:
            data = result["data"]
            return {
                "success": True,
                "answer": data.get("answer", "No answer generated."),
                "evidence": data.get("evidence", []),
                "sources": retrieval["sources"],
            }
        else:
            return {
                "success": False,
                "answer": "I encountered an error analyzing the policy text.",
                "error": result.get("error"),
            }
