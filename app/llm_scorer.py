import json
from typing import Dict, List, Any
from .llm_handler import LLMHandler


class LLMPrivacyScorer:
    """
    Pure LLM Scorer.
    Performs a SINGLE API call to score all privacy categories based on Qdrant chunks.
    Replaces regex/keyword matching with semantic understanding.
    """

    def __init__(self, llmObj):
        self.llm = llmObj
        self.categories = [
            "Data Collection",
            "Third-Party Sharing",
            "Data Retention",
            "User Rights",
            "Consent Mechanisms",
            "Security Measures",
            "Children's Privacy",
            "Cross-Border Transfers",
        ]

    def score_policy_chunks(
        self, chunks: List[Dict[str, Any]], gdpr_context: str = ""
    ) -> Dict[str, Any]:
        """
        Synthesizes policy chunks into a single prompt and requests scores with EVIDENCE.
        """
        if not chunks:
            print("   ⚠️ No chunks provided to scorer.")
            return self._get_empty_score()

        # 1. Prepare Policy Context
        # Concatenate text with clear delimiters so the LLM can quote it exactly
        policy_context = ""
        for i, chunk in enumerate(chunks):
            policy_context += f"--- SECTION: {chunk.get('section_heading', 'General')} ---\n{chunk.get('text', '')[:600]}\n\n"

        # 2. Construct the Evidence-Based Prompt
        prompt = f"""
        You are a GDPR Privacy Compliance Auditor. Your task is to evaluate the provided Privacy Policy text against the provided GDPR Articles.

========================
PRIVACY POLICY EXTRACTS
========================
{policy_context}

========================
RELEVANT GDPR ARTICLES
========================
{gdpr_context}

========================
TASK
========================
Evaluate the Privacy Policy across the following categories:
{', '.join(self.categories)}

For each category, you must assign:
- a score (0-100)
- a severity level
- a reasoning paragraph that explains the reason for the score, citing the policy and related GDPR articles
- an evidence that extracts and shows the exact line or paragraph from the policy

========================
SCORING RUBRIC (MUST FOLLOW)
========================
90-100 = Excellent: specific, user-friendly, clearly GDPR compliant  
70-89  = Good: generally compliant, minor vagueness  
50-69  = Weak/Average: boilerplate, lacks specificity  
0-49   = Poor: missing key disclosures, risky, or non-compliant

========================
SEVERITY LEVEL MAPPING (DO NOT REVERSE)
========================
Severity is determined ONLY by the score. Use EXACT mapping:

Score 90-100 → "LOW"  
Score 70-89  → "MEDIUM"  
Score 50-69  → "HIGH"  
Score 0-49   → "CRITICAL"

(If unsure, ALWAYS follow this mapping. Never invert severity.)

========================
OUTPUT FORMAT (STRICT JSON)
========================
Return ONLY valid JSON. No prose before or after.

JSON structure (copy EXACTLY):

{{
  "category_scores": {{
    "<category_name>": {{
      "score": <integer>,
      "severity": "<LOW|MEDIUM|HIGH|CRITICAL>",
      "reasoning": "<comprehensive explanation>"
      "evidence": "<text quoted directly from the privacy policy>"
    }},
    ...
  }},
  "overall_score": <integer>,
  "summary": "<brief overall assessment>"
}}

RULES:
- Only output JSON.
- All fields must be present.
- All severity values must match the severity-score mapping.
- Reasoning MUST cite specific text from the policy.
- "overall_score" = average of category scores (rounded to nearest integer).

END OF PROMPT.

        """

        # 3. Call LLM
        print("   🤖 Scoring policy via LLM...")
        result = self.llm.generate_response(prompt, max_tokens=2500)

        if result["success"]:
            data = result["data"]

            # Sanity check structure
            if "category_scores" not in data:
                data["category_scores"] = {}

            # Calculate grade
            overall = data.get("overall_score", 0)
            data["grade"] = self._calculate_grade(overall)

            return data
        else:
            print(f"   ⚠️ Scoring failed: {result.get('error')}")
            return self._get_empty_score()

    def _calculate_grade(self, score):
        if score >= 80:
            return "A (Excellent)"
        if score >= 70:
            return "B (Good)"
        if score >= 60:
            return "C (Average)"
        if score >= 50:
            return "D (Poor)"
        return "F (Failing)"

    def _get_empty_score(self):
        return {
            "overall_score": 0,
            "grade": "N/A",
            "summary": "Analysis failed or no data available.",
            "category_scores": {},
        }
