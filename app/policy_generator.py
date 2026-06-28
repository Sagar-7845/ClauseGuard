class PrivacyPolicyGenerator:
    """
    Rewrites policy text to be more compliant.
    """
    
    def __init__(self, llmObj):
        self.llm = llmObj

    def generate_improved_policy(self, original_policy: str, recommendations: dict, focus_categories: list = None) -> dict:
        """
        Rewrites the policy based on recommendations.
        """
        print("   🔧 Generating improved policy text...")
        
        prompt = f"""
        You are a Legal Expert specializing in GDPR. Rewrite the provided privacy policy text to address the following recommendations.

        RECOMMENDATIONS:
        {recommendations}

        ORIGINAL POLICY TEXT (Snippet):
        {original_policy[:1500]}

        TASK:
        Rewrite the text to be compliant, transparent, and user-friendly.

        OUTPUT FORMAT (Strict JSON):
        {{
            "improved_policy": {{
                "Data Collection": "New text...",
                "Third-Party Sharing": "New text..."
            }},
            "changes_made": [
                {{ "section": "Name", "description": "What changed and why" }}
            ],
            "summary": "Brief summary of improvements."
        }}
        """
        
        return self.llm.generate_response(prompt, max_tokens=2000)