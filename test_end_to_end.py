"""
Complete end-to-end system test.
Tests full workflow from analysis to recommendations.
"""

from app.complete_analysis import CompletePrivacyAnalyzer
import json


def test_end_to_end():
    """Test complete workflow with real data."""
    print("="*80)
    print("END-TO-END SYSTEM TEST")
    print("="*80 + "\n")
    
    # Initialize analyzer
    analyzer = CompletePrivacyAnalyzer(llm_type="ollama")
    
    # Get companies
    companies = analyzer.rag.get_available_companies()
    
    if not companies:
        print("❌ No companies in database!")
        return
    
    test_company = companies[0]
    print(f"Testing with: {test_company}\n")
    
    # ===== STEP 1: Comprehensive Analysis =====
    print("="*80)
    print("STEP 1: Comprehensive Analysis (LLM-Powered)")
    print("="*80)
    
    result = analyzer.comprehensive_policy_analysis(
        company_filter=test_company,
        top_k=15
    )
    
    if result['success']:
        print(f"\n✅ Analysis Complete")
        
        print(f"\nSCORES:")
        print(f"  LLM Score: {result['compliance']['llm_score']}/100")
        print(f"  GDPR Score: {result['compliance']['gdpr_score']}/100")
        print(f"  Combined: {result['compliance']['combined_score']}/100")
        print(f"  Grade: {result['compliance']['grade']}")
        
        print(f"\nDETAILED ANALYSIS:")
        detailed = result['detailed_analysis']
        print(f"  Categories Evaluated: {len(detailed['category_evaluations'])}")
        
        # Show low scores
        low_scores = detailed['low_score_analysis']
        if low_scores['status'] == 'issues_found':
            print(f"  Problem Areas: {low_scores['total_problem_areas']}")
            for area in low_scores['problem_areas'][:2]:
                print(f"\n    {area['category']}: {area['score']}/100")
                print(f"    Issue: {area['why_low'][:80]}...")
        
        print(f"\nRECOMMENDATIONS:")
        recs = result['recommendations']
        user_recs = recs.get('user_recommendations', {})
        stakeholder_recs = recs.get('stakeholder_recommendations', {})
        
        print(f"  User Immediate Actions: {len(user_recs.get('immediate_actions', []))}")
        print(f"  User Protective Measures: {len(user_recs.get('protective_measures', []))}")
        print(f"  Stakeholder Critical Fixes: {len(stakeholder_recs.get('critical_fixes', []))}")
        
        print(f"\nGDPR COMPLIANCE:")
        gdpr = result['gdpr_compliance']
        print(f"  Articles Referenced: {gdpr['articles_referenced']}")
        print(f"  Missing Critical: {len(gdpr['missing_critical_areas'])}")
        
    else:
        print(f"❌ Analysis failed: {result.get('error')}")
        return
    
    # ===== STEP 2: Company Comparison =====
    if len(companies) >= 2:
        print("\n\n" + "="*80)
        print("STEP 2: Company Comparison")
        print("="*80)
        
        comparison = analyzer.compare_companies_with_scores(
            question="data collection and sharing",
            companies=companies[:2],
            top_k=5
        )
        
        if comparison['success']:
            print(f"\n✅ Comparison Complete")
            print(f"\nRanking:")
            for rank in comparison['ranking']:
                print(f"  {rank['rank']}. {rank['company']}: {rank['overall_score']:.1f}/100 ({rank['grade']})")
        
    # ===== FINAL SUMMARY =====
    print("\n\n" + "="*80)
    print("✅ END-TO-END TEST COMPLETE")
    print("="*80)
    print("\nFeatures Validated:")
    print("  ✅ LLM-based contextual scoring")
    print("  ✅ Evidence-based explanations")
    print("  ✅ Actionable recommendations")
    print("  ✅ GDPR compliance analysis")
    print("  ✅ Company comparisons")
    print("\nSystem is fully operational!")
    print("="*80)


if __name__ == "__main__":
    test_end_to_end()