from typing import Dict, Any, List
from .llm_handler import LLMHandler
import json

class PrivacyRecommendationEngine:
    """
    Generates actionable advice.
    """
    
    def __init__(self, llmObj):
        self.llm = llmObj

    def generate_recommendations(self, score_result: Dict[str, Any], explanation: Dict[str, Any], company: str) -> Dict[str, Any]:
        """
        Generates User and Stakeholder recommendations.
        """
        print(f"   💡 Generating recommendations for {company}...")
        
        # 1. Identify Low Scores
        low_scoring_categories = {}
        for cat, data in score_result.get('category_scores', {}).items():
            if data.get('score', 100) < 75:
                low_scoring_categories[cat] = data

        if not low_scoring_categories:
            return {
                "user_recommendations": {"immediate_actions": ["No immediate actions needed. Policy is strong."]},
                "stakeholder_recommendations": {"critical_fixes": []}
            }

        # 2. Prompt
        prompt = f"""
        Act as a Privacy Consultant for {company}. Based on these low-scoring areas:
        {json.dumps(low_scoring_categories, indent=2)}

        TASK:
        1. List 3 immediate actions a USER can take (e.g., opt-out settings, VPN).
        2. List 3 critical fixes for the COMPANY (Stakeholder) to improve their score.

        OUTPUT FORMAT (Strict JSON):
        {{
            "user_recommendations": {{
                "immediate_actions": [
                    {{ "action": "Title", "how_to": "Step-by-step" }}
                ]
            }},
            "stakeholder_recommendations": {{
                "critical_fixes": [
                    {{ "category": "Name", "current_issue": "Description", "fix": "Specific policy rewrite suggestion" }}
                ]
            }}
        }}
        """

        # 3. Generate
        result = self.llm.generate_response(prompt, max_tokens=1500)
        
        if result['success']:
            return result['data']
            
        return {
            "user_recommendations": {"immediate_actions": []},
            "stakeholder_recommendations": {"critical_fixes": []}
        }