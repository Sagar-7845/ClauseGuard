"""
Test LLM-based contextual scoring.
Verify that scores are based on actual policy content, not hardcoded.
"""

from app.llm_scorer import LLMPrivacyScorer
import json


def test_llm_scoring():
    """Test LLM scoring with different policy texts."""
    print("="*80)
    print("LLM SCORER TEST - Verify Dynamic Scoring")
    print("="*80 + "\n")
    
    scorer = LLMPrivacyScorer(llm_type="ollama")
    
    # Test Case 1: Poor policy (should score LOW)
    print("TEST 1: Poor Privacy Policy")
    print("-"*80)
    poor_policy = [{
        'text': """We collect all your data including location, contacts, browsing history, 
        and device information. We share this data with advertising partners without 
        restriction. You cannot delete your data. By using our service, you agree to 
        unlimited data collection and sharing.""",
        'company': 'BadCo',
        'chunk_id': '1'
    }]
    
    result1 = scorer.score_policy_chunks(poor_policy)
    
    print(f"Overall Score: {result1['overall_score']}/100")
    print(f"Grade: {result1['grade']}")
    print(f"Expected: LOW score (0-49)")
    print(f"✅ PASS" if result1['overall_score'] < 50 else f"❌ FAIL - Score too high!")
    
    # Show category breakdown
    print(f"\nCategory Scores:")
    for cat, data in result1['category_scores'].items():
        if data['score'] < 60:  # Show problematic categories
            print(f"  {cat}: {data['score']}/100 ({data['severity']})")
            print(f"    Reasoning: {data['reasoning'][:80]}...")
    
    # Test Case 2: Good policy (should score HIGH)
    print("\n\n" + "="*80)
    print("TEST 2: Good Privacy Policy")
    print("-"*80)
    good_policy = [{
        'text': """We collect only the minimum data necessary to provide our service. 
        You have complete control over your data including the right to access, 
        download, and delete it at any time. We never share your data with third 
        parties without your explicit consent. All data is encrypted and stored 
        securely. You can withdraw consent at any time.""",
        'company': 'GoodCo',
        'chunk_id': '2'
    }]
    
    result2 = scorer.score_policy_chunks(good_policy)
    
    print(f"Overall Score: {result2['overall_score']}/100")
    print(f"Grade: {result2['grade']}")
    print(f"Expected: HIGH score (70+)")
    print(f"✅ PASS" if result2['overall_score'] >= 70 else f"❌ FAIL - Score too low!")
    
    print(f"\nCategory Scores:")
    for cat, data in result2['category_scores'].items():
        if data['score'] >= 70:  # Show good categories
            print(f"  {cat}: {data['score']}/100 ({data['severity']})")
    
    # Test Case 3: Verify scores are different
    print("\n\n" + "="*80)
    print("TEST 3: Verify Dynamic Scoring")
    print("-"*80)
    
    score_diff = abs(result1['overall_score'] - result2['overall_score'])
    print(f"\nScore Difference: {score_diff:.1f} points")
    print(f"Bad Policy: {result1['overall_score']}/100")
    print(f"Good Policy: {result2['overall_score']}/100")
    
    if score_diff > 20:
        print(f"✅ PASS - LLM is evaluating contextually (difference: {score_diff:.1f})")
    else:
        print(f"❌ FAIL - Scores too similar, LLM may not be evaluating properly")
    
    print("\n" + "="*80)
    print("LLM SCORER TEST COMPLETE")
    print("="*80)
    
    return result1, result2


if __name__ == "__main__":
    test_llm_scoring()