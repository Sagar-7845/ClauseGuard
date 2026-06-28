from typing import Dict, Any, List

class PrivacyScoreExplainer:
    """
    Translates technical JSON scores into human-readable explanations.
    """
    
    def __init__(self, llmObj):
        self.llm = llmObj

    def explain_score(self, score_result: Dict[str, Any], company: str, retrieve_evidence: bool = False) -> Dict[str, Any]:
        """
        Generates a narrative explanation based on the score data.
        """
        print(f"   📝 Explaining scores for {company}...")
        
        # 1. Prepare Data for Prompt
        overall = score_result.get('overall_score', 0)
        grade = score_result.get('grade', 'N/A')
        
        # Format low scores for specific attention
        concerns = []
        for cat, data in score_result.get('category_scores', {}).items():
            if data.get('score', 100) < 70:
                concerns.append(f"- {cat}: {data.get('reasoning', '')} (Severity: {data.get('severity')})")
        
        concern_text = "\n".join(concerns) if concerns else "No major concerns identified."

        # 2. Prompt
        prompt = f"""
        You are a Privacy Advocate. Explain the privacy analysis for {company} to a non-technical user in detailed manner, can also use playful natire or examples for the same.

        DATA:
        Overall Score: {overall}/100 (Grade: {grade})
        
        CRITICAL ISSUES IDENTIFIED:
        {concern_text}

        TASK:
        1. Write a "Summary" paragraph (2-3 sentences).
        2. Provide "Key Findings" (bullet points of good vs bad).
        3. Explain the "Implications" (what this means for the user).

        OUTPUT FORMAT (Strict JSON):
        {{
            "overall_explanation": "...",
            "key_findings": ["point 1", "point 2", "point 3"],
            "implications": "..."
        }}
        """
        
        # 3. Generate
        result = self.llm.generate_response(prompt, max_tokens=1000)
        
        if result['success']:
            data = result['data']
            return {
                "overall_explanation": data.get('overall_explanation', "Analysis complete."),
                "key_findings": data.get('key_findings', []),
                "implications": data.get('implications', "")
            }
        
        # Fallback
        return {
            "overall_explanation": f"The privacy policy scored {overall}/100. Please review the detailed category scores.",
            "key_findings": ["Could not generate detailed explanation."],
            "implications": ""
        }