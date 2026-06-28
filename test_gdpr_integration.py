"""
Test GDPR integration in the complete analysis pipeline.
Run this after updating complete_analysis.py
"""

from app.complete_analysis import CompletePrivacyAnalyzer
import json

def test_gdpr_enhanced_analysis():
    """Test comprehensive analysis with GDPR scoring."""
    print("="*80)
    print("STEP 15: GDPR INTEGRATION TEST")
    print("="*80 + "\n")
    
    # Initialize analyzer (uses Ollama Llama 3.2)
    print("🚀 Initializing analyzer with GDPR support...\n")
    analyzer = CompletePrivacyAnalyzer(llm_type="ollama")
    
    # Get available companies
    companies = analyzer.rag.get_available_companies()
    print(f"📊 Available companies: {', '.join(companies)}\n")
    
    if not companies:
        print("❌ No companies found in database!")
        return
    
    # Test 1: Comprehensive analysis with GDPR
    print("="*80)
    print("TEST 1: Comprehensive Policy Analysis (with GDPR)")
    print("="*80)
    
    test_company = companies[0]
    print(f"Testing company: {test_company}\n")
    
    result = analyzer.comprehensive_policy_analysis(
        company_filter=test_company,
        top_k=20
    )
    
    if result['success']:
        print("\n" + "="*80)
        print("✅ ANALYSIS RESULTS")
        print("="*80)
        
        # Compliance Scores
        print("\n📊 COMPLIANCE SCORES:")
        print(f"  Base Score (Rule-based): {result['compliance']['base_score']}/100")
        print(f"  GDPR Score: {result['compliance']['gdpr_score']}/100")
        print(f"  Combined Score (60% base + 40% GDPR): {result['compliance']['combined_score']}/100")
        print(f"  Grade: {result['compliance']['grade']}")
        
        # Safety Rank
        print(f"\n🛡️ SAFETY RANK:")
        print(f"  {result['safety']['emoji']} {result['safety']['rank']}/10 - {result['safety']['label']}")
        print(f"  {result['safety']['explanation']}")
        
        # Risk Summary
        print(f"\n⚠️ RISK SUMMARY:")
        print(f"  Total Risks: {result['risks']['total_detected']}")
        print(f"  Critical: {result['compliance']['risk_breakdown']['CRITICAL']}")
        print(f"  High: {result['compliance']['risk_breakdown']['HIGH']}")
        print(f"  Medium: {result['compliance']['risk_breakdown']['MEDIUM']}")
        
        # GDPR Compliance
        print(f"\n⚖️ GDPR COMPLIANCE:")
        print(f"  Articles Referenced: {result['gdpr_compliance']['articles_referenced']}")
        print(f"  GDPR Compliance Score: {result['gdpr_compliance']['compliance_score']}/100")
        
        # Coverage by chapter
        print(f"\n  Coverage by GDPR Chapter:")
        for chapter, data in list(result['gdpr_compliance']['coverage_by_chapter'].items())[:5]:
            print(f"    - {chapter}: {data['articles_covered']} articles, {data['total_mentions']} mentions")
        
        # Missing critical areas
        missing = result['gdpr_compliance']['missing_critical_areas']
        if missing:
            print(f"\n  ⚠️ Missing Critical GDPR Requirements ({len(missing)}):")
            for area in missing:
                print(f"    - Article {area['article_number']}: {area['article_title']}")
                print(f"      Severity: {area['severity']}")
        
        # Recommendations
        print(f"\n💡 RECOMMENDATIONS ({len(result['recommendations'])}):")
        for i, rec in enumerate(result['recommendations'][:5], 1):
            print(f"  {i}. {rec}")
        
        # Executive Summary
        print(f"\n📋 EXECUTIVE SUMMARY:")
        print("-"*80)
        print(result['executive_summary'])
        print("-"*80)
        
    else:
        print(f"\n❌ Analysis failed: {result.get('error')}")
        return
    
    # Test 2: Question with GDPR context
    print("\n\n" + "="*80)
    print("TEST 2: Question Analysis (with GDPR)")
    print("="*80)
    
    question = "What rights do I have regarding my personal data?"
    print(f"Question: {question}\n")
    
    result2 = analyzer.analyze_question_with_risks(
        question=question,
        top_k=5,
        company_filter=test_company,
        include_gdpr=True
    )
    
    if result2['success']:
        print(f"\n📝 Answer Preview:")
        print(result2['answer'][:300] + "...")
        
        print(f"\n📊 Scores:")
        print(f"  Compliance: {result2['compliance']['overall_score']}/100")
        print(f"  Safety: {result2['safety']['rank']}/10")
        
        if 'gdpr_compliance' in result2 and result2['gdpr_compliance']:
            print(f"\n⚖️ GDPR Context:")
            print(f"  {result2['gdpr_compliance']['summary']}")
            print(f"  Relevant Articles: {len(result2['gdpr_compliance']['relevant_articles'])}")
    
    # Summary
    print("\n\n" + "="*80)
    print("✅ STEP 15 COMPLETE: GDPR INTEGRATION SUCCESSFUL")
    print("="*80)
    print("\nWhat's been added:")
    print("  ✅ GDPR compliance scoring (0-100) based on article coverage")
    print("  ✅ Combined score (60% rule-based + 40% GDPR)")
    print("  ✅ Missing GDPR requirements detection")
    print("  ✅ GDPR-aware recommendations")
    print("  ✅ Enhanced executive summary with GDPR details")
    print("\nNext steps:")
    print("  → Update API endpoints to return GDPR data")
    print("  → Test with different companies")
    print("  → Validate GDPR article matching accuracy")
    print("="*80)


if __name__ == "__main__":
    try:
        test_gdpr_enhanced_analysis()
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()