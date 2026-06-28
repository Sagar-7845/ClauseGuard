from typing import List, Dict

def create_privacy_qa_prompt(query: str, context: str) -> str:
    """
    Create a structured prompt for privacy policy Q&A.
    Designed to get JSON output from LLM.
    """
    prompt = f"""You are a privacy policy expert assistant. Your job is to answer questions about privacy policies based ONLY on the provided context.

CONTEXT FROM PRIVACY POLICIES:
{context}

USER QUESTION:
{query}

INSTRUCTIONS:
1. Answer the question concisely and accurately using ONLY the information in the context above.
2. If the context doesn't contain enough information to answer, say "I don't have enough information in the provided policies to answer this."
3. Cite which company's policy you're referencing in your answer.
4. Identify any potential privacy risks or concerns related to the question.
5. Provide your response in valid JSON format with the following structure:

{{
  "answer": "Your detailed answer here, citing specific companies",
  "sources": [
    {{
      "company": "Company Name",
      "relevant_point": "Specific point from their policy"
    }}
  ],
  "risks_identified": [
    {{
      "risk": "Description of privacy risk",
      "severity": "LOW|MEDIUM|HIGH",
      "affected_companies": ["Company1", "Company2"]
    }}
  ],
  "user_actions": ["Suggested action 1", "Suggested action 2"]
}}

Respond ONLY with valid JSON. No additional text before or after the JSON.
"""
    return prompt

def create_risk_analysis_prompt(context: str, company: str = None) -> str:
    """
    Create prompt for comprehensive risk analysis of privacy policies.
    """
    company_filter = f"for {company}" if company else "across all companies"
    
    prompt = f"""You are a privacy compliance expert. Analyze the following privacy policy excerpts {company_filter} and identify potential risks.

PRIVACY POLICY CONTEXT:
{context}

ANALYSIS INSTRUCTIONS:
Identify privacy risks in the following categories:
1. DATA COLLECTION: Excessive or unnecessary data collection
2. THIRD_PARTY_SHARING: Broad sharing with third parties
3. DATA_RETENTION: Unclear or excessive retention periods
4. USER_RIGHTS: Limited user control or deletion rights
5. TRACKING: Extensive tracking and profiling
6. CONSENT: Unclear or bundled consent mechanisms
7. SECURITY: Inadequate security measures mentioned
8. CHILDREN: Insufficient protections for minors
9. CROSS_BORDER: International data transfers without safeguards
10. TRANSPARENCY: Vague or unclear policy language

For each risk found, provide:
{{
  "category": "CATEGORY_NAME",
  "severity": "LOW|MEDIUM|HIGH",
  "description": "What the risk is",
  "evidence": "Quote from policy",
  "company": "Company name",
  "recommendation": "What users should do"
}}

Return ONLY a JSON array of risk objects. No additional text.
"""
    return prompt

def create_comparison_prompt(query: str, context: str, companies: List[str]) -> str:
    """
    Create prompt for comparing privacy practices across multiple companies.
    """
    companies_str = ", ".join(companies)
    
    prompt = f"""You are comparing privacy policies across multiple companies: {companies_str}

QUESTION TO COMPARE:
{query}

PRIVACY POLICY EXCERPTS:
{context}

INSTRUCTIONS:
Compare how each company handles this aspect of privacy. Provide a structured comparison in JSON format:

{{
  "comparison_aspect": "Brief description of what's being compared",
  "companies": [
    {{
      "name": "Company Name",
      "practice": "How this company handles it",
      "rating": "GOOD|FAIR|POOR",
      "details": "Specific details from their policy"
    }}
  ],
  "best_practice": "Which company has the best approach and why",
  "worst_practice": "Which company has concerning practices and why",
  "recommendation": "Overall recommendation for users"
}}

Respond ONLY with valid JSON.
"""
    return prompt

# Test prompts
def test_prompts():
    """Test prompt generation."""
    print("="*70)
    print("PROMPT TEMPLATE TESTS")
    print("="*70)
    
    # Test context
    test_context = """[CHUNK 1] (Source: Google - Data Collection)
We collect information about your activity in our services, which may include:
- Search queries and YouTube videos you watch
- Voice and audio information
- Purchase activity and location information

[CHUNK 2] (Source: Meta - Third Party Sharing)
We share information with third-party partners who help us provide and improve our Products.
This includes advertising partners who show ads on our behalf.
"""
    
    # Test 1: Q&A Prompt
    print("\n[NOTE] TEST 1: Privacy Q&A Prompt")
    print("-"*70)
    query = "What data do these companies collect?"
    prompt = create_privacy_qa_prompt(query, test_context)
    print(f"Query: {query}")
    print(f"Prompt length: {len(prompt)} chars")
    print(f"\nPrompt preview (first 500 chars):")
    print(prompt[:500])
    print("...\n")
    
    # Test 2: Risk Analysis Prompt
    print("\n[SEARCH] TEST 2: Risk Analysis Prompt")
    print("-"*70)
    prompt = create_risk_analysis_prompt(test_context, company="Google")
    print(f"Prompt length: {len(prompt)} chars")
    print(f"\nPrompt preview (first 500 chars):")
    print(prompt[:500])
    print("...\n")
    
    # Test 3: Comparison Prompt
    print("\n[CHECK] TEST 3: Comparison Prompt")
    print("-"*70)
    query = "How do they handle third-party data sharing?"
    companies = ["Google", "Meta"]
    prompt = create_comparison_prompt(query, test_context, companies)
    print(f"Query: {query}")
    print(f"Companies: {companies}")
    print(f"Prompt length: {len(prompt)} chars")
    print(f"\nPrompt preview (first 500 chars):")
    print(prompt[:500])
    print("...\n")
    
    print("[OK] All prompt templates generated successfully!")

if __name__ == "__main__":
    test_prompts()