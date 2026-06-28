"""
Test Privacy Score Explainer with RAG evidence.
"""

from app.explainer import PrivacyScoreExplainer
from app.llm_handler import LLMHandler
from app.llm_scorer import LLMPrivacyScorer


def test_explainer():
    """Test score explanation generation."""
    print("="*80)
    print("EXPLAINER TEST")
    print("="*80 + "\n")
    
    llmObj = LLMHandler(llm_type="ollama")
    # Score a test policy first
    scorer = LLMPrivacyScorer(llmObj)
    explainer = PrivacyScoreExplainer(llmObj)
    
    test_policy = [{
        'text': """We collect your email, location, and browsing data. 
        This data is shared with advertising partners for marketing purposes. 
        Data is retained indefinitely. You can request deletion by contacting support.""",
        'company': 'TestCo',
        'chunk_id': '1'
    }]
    
    print("Scoring policy...")
    score_result = scorer.score_policy_chunks(test_policy)
    
    print(f"Score: {score_result['overall_score']}/100\n")
    
    # Generate explanation
    print("Generating explanation...")
    explanation = explainer.explain_score(
        score_result,
        "TestCo",
        retrieve_evidence=False
    )
    
    print("\n" + "="*80)
    print("EXPLANATION RESULTS")
    print("="*80)
    
    print(f"\nOverall Explanation:")
    print(explanation['overall_explanation'])
    
    print(f"\nKey Findings:")
    for finding in explanation['key_findings']:
        print(f"  {finding}")
    
    print(f"\nActionable Insights:")
    for insight in explanation['actionable_insights']:
        print(f"  {insight}")
    
    # Test low score analysis
    print("\n" + "="*80)
    print("LOW SCORE ANALYSIS")
    print("="*80)
    
    low_scores = explainer.explain_low_scores(score_result, threshold=60)
    
    if low_scores['status'] == 'issues_found':
        print(f"\nProblem Areas: {low_scores['total_problem_areas']}")
        for area in low_scores['problem_areas'][:3]:
            print(f"\n  {area['category']}: {area['score']}/100 ({area['severity']})")
            print(f"  Why Low: {area['why_low']}")
            print(f"  Impact: {area['impact']}")
    
    print("\n" + "="*80)
    print("✅ EXPLAINER TEST COMPLETE")
    print("="*80)


if __name__ == "__main__":
    test_explainer()