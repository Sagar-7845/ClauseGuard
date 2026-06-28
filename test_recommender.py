"""
Test Recommendation Engine.
"""

from app.recommender import PrivacyRecommendationEngine
from app.llm_scorer import LLMPrivacyScorer
from app.explainer import PrivacyScoreExplainer


def test_recommender():
    """Test recommendation generation."""
    print("="*80)
    print("RECOMMENDER TEST")
    print("="*80 + "\n")
    
    # Score and explain first
    scorer = LLMPrivacyScorer(llm_type="ollama")
    explainer = PrivacyScoreExplainer(llm_type="ollama")
    recommender = PrivacyRecommendationEngine(llm_type="ollama")
    
    test_policy = [{
        'text': """We collect extensive user data including location, contacts, and 
        browsing history. This data is shared broadly with third parties for advertising. 
        We retain data indefinitely without clear deletion options.""",
        'company': 'TestCo',
        'chunk_id': '1'
    }]
    
    print("Analyzing policy...")
    score_result = scorer.score_policy_chunks(test_policy)
    explanation = explainer.explain_score(score_result, "TestCo", retrieve_evidence=False)
    
    print(f"Score: {score_result['overall_score']}/100\n")
    
    print("Generating recommendations...")
    recs = recommender.generate_recommendations(score_result, explanation, "TestCo")
    
    print("\n" + "="*80)
    print("RECOMMENDATIONS")
    print("="*80)
    
    print(f"\nTotal Recommendations: {recs['total_recommendations']}")
    print(f"Overall Score: {recs['overall_score']}/100")
    
    print(f"\n🔴 CRITICAL ACTIONS ({len(recs['critical_actions'])}):")
    for action in recs['critical_actions']:
        print(f"\n  Priority: {action['priority']}")
        print(f"  Category: {action['category']}")
        print(f"  Issue: {action['issue']}")
        print(f"  Action: {action['action_required']}")
        print(f"  Timeline: {action['timeline']}")
    
    print(f"\n⚡ QUICK WINS ({len(recs['quick_wins'])}):")
    for qw in recs['quick_wins']:
        print(f"\n  {qw['action']}")
        print(f"  Effort: {qw['effort']}")
        print(f"  Impact: {qw['impact']}")
    
    print(f"\n📅 IMPLEMENTATION ROADMAP:")
    for phase, data in recs['implementation_roadmap'].items():
        print(f"\n  {phase.replace('_', ' ').title()}")
        print(f"  Timeline: {data['timeline']}")
        print(f"  Focus: {data['focus']}")
        print(f"  Actions: {len(data['actions'])}")
    
    print("\n" + "="*80)
    print("✅ RECOMMENDER TEST COMPLETE")
    print("="*80)


if __name__ == "__main__":
    test_recommender()