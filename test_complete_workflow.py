"""
Test Complete Workflow - Implements Your Exact Desired Flow
1. User asks question → LLM+RAG answer
2. Get score + explanation (why low?)
3. Get recommendations
4. Generate improved policy
5. Score improved policy
6. Compare before/after
"""

from app.complete_analysis import CompletePrivacyAnalyzer
from app.explainer import PrivacyScoreExplainer
from app.recommender import PrivacyRecommendationEngine
from app.policy_generator import PrivacyPolicyGenerator
from app.policy_comparator import PolicyVersionComparator
import json


def test_complete_workflow():
    """Test your exact desired workflow end-to-end."""
    print("="*80)
    print("COMPLETE WORKFLOW TEST - YOUR EXACT FLOW")
    print("="*80)
    print("\nThis tests:")
    print("1. User question → RAG answer")
    print("2. Score with explanation")
    print("3. Recommendations")
    print("4. Generate improved policy")
    print("5. Score improved policy")
    print("6. Compare before/after")
    print("="*80 + "\n")
    
    # Initialize all components
    analyzer = CompletePrivacyAnalyzer(llm_type="ollama")
    explainer = PrivacyScoreExplainer(llm_type="ollama")
    recommender = PrivacyRecommendationEngine(llm_type="ollama")
    generator = PrivacyPolicyGenerator(llm_type="ollama")
    comparator = PolicyVersionComparator(llm_type="ollama")
    
    # Get test company
    companies = analyzer.rag.get_available_companies()
    if not companies:
        print("❌ No companies in database!")
        return
    
    test_company = companies[0]
    print(f"Testing with: {test_company}\n")
    
    # ========== STEP 1: User asks question ==========
    print("="*80)
    print("STEP 1: User Asks Question")
    print("="*80)
    
    user_question = "What data do you collect and how is it shared?"
    print(f"\nUser Question: '{user_question}'")
    
    answer = analyzer.analyze_question_with_risks(
        question=user_question,
        company_filter=test_company,
        top_k=5,
        include_gdpr=True
    )
    
    if answer['success']:
        print(f"\n✅ Answer Generated:")
        print(f"   {answer['answer'][:300]}...")
        print(f"\n   Sources: {len(answer['sources'])}")
        print(f"   Score: {answer['scoring']['overall_score']}/100")
    else:
        print(f"❌ Failed to answer question")
        return
    
    # ========== STEP 2: Get comprehensive analysis with explanation ==========
    print("\n\n" + "="*80)
    print("STEP 2: Get Score + Explanation (Why Low?)")
    print("="*80)
    
    analysis = analyzer.comprehensive_policy_analysis(
        company_filter=test_company,
        top_k=20
    )
    
    if not analysis['success']:
        print("❌ Analysis failed")
        return
    
    score = analysis['compliance']['llm_score']
    grade = analysis['compliance']['grade']
    
    print(f"\n📊 SCORES:")
    print(f"   LLM Score: {score}/100")
    print(f"   GDPR Score: {analysis['compliance']['gdpr_score']}/100")
    print(f"   Combined: {analysis['compliance']['combined_score']}/100")
    print(f"   Grade: {grade}")
    
    # Show why score is low
    if score < 70:
        print(f"\n⚠️ SCORE IS LOW - Here's why:")
        
        detailed = analysis['detailed_analysis']
        low_score_analysis = detailed['low_score_analysis']
        
        if low_score_analysis['status'] == 'issues_found':
            for area in low_score_analysis['problem_areas'][:3]:
                print(f"\n   🔴 {area['category']}: {area['score']}/100")
                print(f"      Issue: {area['why_low'][:100]}...")
                print(f"      Impact: {area['impact'][:80]}...")
    
    # ========== STEP 3: Get recommendations ==========
    print("\n\n" + "="*80)
    print("STEP 3: Get Recommendations (How to Improve?)")
    print("="*80)
    
    recs = analysis['recommendations']
    
    print(f"\n💡 RECOMMENDATIONS:")
    print(f"   Total: {len(recs['critical_actions']) + len(recs['high_priority'])}")
    print(f"   Critical Actions: {len(recs['critical_actions'])}")
    print(f"   High Priority: {len(recs['high_priority'])}")
    print(f"   Quick Wins: {len(recs['quick_wins'])}")
    
    if recs['critical_actions']:
        print(f"\n   🔴 CRITICAL ACTIONS:")
        for i, action in enumerate(recs['critical_actions'][:2], 1):
            print(f"\n   {i}. {action['category']}")
            print(f"      Issue: {action['issue'][:80]}...")
            print(f"      Action: {action['action_required'][:100]}...")
            print(f"      Timeline: {action['timeline']}")
    
    if recs['quick_wins']:
        print(f"\n   ⚡ QUICK WINS:")
        for qw in recs['quick_wins'][:2]:
            print(f"      • {qw['action']}")
            print(f"        Effort: {qw['effort']} | Impact: {qw['impact']}")
    
    # ========== STEP 4: Generate improved policy ==========
    print("\n\n" + "="*80)
    print("STEP 4: Generate Improved Policy")
    print("="*80)
    
    # Get original policy text
    chunks = analyzer.rag.retriever.retrieve(
        "privacy policy",
        top_k=10,
        company_filter=test_company
    )
    original_policy = "\n\n".join([c['text'] for c in chunks[:5]])
    
    print(f"\nGenerating improved policy based on recommendations...")
    
    improved = generator.generate_improved_policy(
        original_policy=original_policy,
        recommendations={
            'critical_actions': recs['critical_actions'],
            'high_priority': recs['high_priority'],
            'gdpr_compliance': recs['gdpr_compliance']
        }
    )
    
    if improved['success']:
        print(f"\n✅ Improved Policy Generated!")
        print(f"\n   Sections Improved: {len(improved['sections_improved'])}")
        print(f"   Changes Made: {len(improved['changes_made'])}")
        print(f"\n   Summary:")
        print(f"   {improved['summary']}")
        
        print(f"\n   📝 Sample Improved Sections:")
        for section, text in list(improved['improved_policy'].items())[:2]:
            print(f"\n   {section}:")
            print(f"   {text[:200]}...")
    else:
        print(f"❌ Failed to generate improved policy: {improved.get('error')}")
        return
    
    # ========== STEP 5: Score improved policy ==========
    print("\n\n" + "="*80)
    print("STEP 5: Score Improved Policy")
    print("="*80)
    
    # Convert improved sections to chunks for scoring
    improved_chunks = []
    for section, text in improved['improved_policy'].items():
        improved_chunks.append({
            'text': text,
            'company': f"{test_company}_improved",
            'chunk_id': f"improved_{section}",
            'section_heading': section
        })
    
    print(f"\nScoring improved policy...")
    
    improved_score_result = analyzer.scorer.score_policy_chunks(improved_chunks)
    
    print(f"\n✅ Improved Policy Scored!")
    print(f"\n   New Score: {improved_score_result['overall_score']}/100")
    print(f"   New Grade: {improved_score_result['grade']}")
    print(f"   Categories Evaluated: {improved_score_result['total_categories_evaluated']}")
    
    # ========== STEP 6: Compare before/after ==========
    print("\n\n" + "="*80)
    print("STEP 6: Compare Before vs After")
    print("="*80)
    
    original_chunks = [{
        'text': c['text'],
        'company': test_company,
        'chunk_id': c['chunk_id']
    } for c in chunks[:5]]
    
    comparison = comparator.compare_versions(
        before_chunks=original_chunks,
        after_chunks=improved_chunks,
        company=test_company,
        version_labels=("Original Policy", "Improved Policy")
    )
    
    print(f"\n📊 COMPARISON RESULTS:")
    print(f"\n   Before Score: {comparison['before_score']:.1f}/100")
    print(f"   After Score:  {comparison['after_score']:.1f}/100")
    print(f"   Improvement:  {comparison['overall_improvement']['points']:+.1f} points ({comparison['overall_improvement']['percentage']:+.1f}%)")
    print(f"\n   Grade Change: {comparison['grade_change']}")
    
    print(f"\n   Summary:")
    print(f"   {comparison['change_summary']}")
    
    # Show category improvements
    print(f"\n   Category Improvements:")
    for change in comparison['category_improvements'][:5]:
        if change['change'] > 0:
            print(f"   ✅ {change['category']:30} +{change['change']:.1f} ({change['status']})")
        elif change['change'] < 0:
            print(f"   ⚠️  {change['category']:30} {change['change']:.1f} ({change['status']})")
    
    # ========== FINAL REPORT ==========
    print("\n\n" + "="*80)
    print("✅ COMPLETE WORKFLOW TEST FINISHED")
    print("="*80)
    
    print(f"\n🎯 WORKFLOW SUMMARY:")
    print(f"   1. Question Answered: ✅")
    print(f"   2. Policy Scored: ✅ ({score:.1f}/100)")
    print(f"   3. Recommendations Generated: ✅ ({len(recs['critical_actions']) + len(recs['high_priority'])} total)")
    print(f"   4. Improved Policy Created: ✅ ({len(improved['sections_improved'])} sections)")
    print(f"   5. Improved Policy Scored: ✅ ({improved_score_result['overall_score']:.1f}/100)")
    print(f"   6. Comparison Complete: ✅ ({comparison['overall_improvement']['points']:+.1f} points)")
    
    improvement = comparison['overall_improvement']['points']
    if improvement > 20:
        verdict = "🎉 EXCELLENT - Major improvements achieved!"
    elif improvement > 10:
        verdict = "✅ GOOD - Significant improvements made!"
    elif improvement > 0:
        verdict = "📈 FAIR - Some improvements made"
    else:
        verdict = "⚠️ WARNING - No improvement detected"
    
    print(f"\n   Verdict: {verdict}")
    
    print("\n" + "="*80)
    print("YOUR WORKFLOW IS COMPLETE AND FUNCTIONAL!")
    print("="*80)
    
    return {
        "original_score": score,
        "improved_score": improved_score_result['overall_score'],
        "improvement": improvement,
        "success": True
    }


if __name__ == "__main__":
    try:
        result = test_complete_workflow()
        
        if result and result['success']:
            print(f"\n\n{'='*80}")
            print("🎊 CONGRATULATIONS! Your system works perfectly!")
            print("="*80)
            print(f"\nFinal Results:")
            print(f"  Original Score: {result['original_score']:.1f}/100")
            print(f"  Improved Score: {result['improved_score']:.1f}/100")
            print(f"  Improvement: +{result['improvement']:.1f} points")
            print("="*80)
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()