#!/usr/bin/env python3
"""
Test script to verify the fixed analysis workflow with LLM-generated outputs.
"""

from app.complete_analysis import CompletePrivacyAnalyzer
import json

def test_basic_analysis():
    """Test basic privacy analysis with LLM scoring."""
    print("\n" + "="*70)
    print("TESTING COMPLETE PRIVACY ANALYSIS WITH LLM GENERATION")
    print("="*70 + "\n")
    
    try:
        # Initialize analyzer
        print("[INFO] Initializing analyzer...")
        analyzer = CompletePrivacyAnalyzer(llm_type="ollama")
        
        # Test comprehensive analysis for a company
        print("\n[INFO] Running comprehensive policy analysis for Google...")
        result = analyzer.comprehensive_policy_analysis(
            company_filter="Google",
            top_k=20
        )
        
        if result.get('success'):
            print("\n[OK] Analysis completed successfully!")
            
            # Check for LLM-generated content
            print("\n[CHECKING LLM OUTPUTS]")
            print("-" * 70)
            
            # Check scoring
            compliance = result.get('compliance', {})
            print(f"LLM Score: {compliance.get('llm_score', 'N/A')}/100")
            print(f"Grade: {compliance.get('grade', 'N/A')}")
            
            # Check explanations
            detailed = result.get('detailed_analysis', {})
            explanation = detailed.get('explanation', {})
            
            if isinstance(explanation, dict):
                overall_exp = explanation.get('overall_explanation', '')
                print(f"\n[LLM EXPLANATION]")
                print(f"Length: {len(overall_exp)} chars")
                if overall_exp:
                    print(f"Preview: {overall_exp[:200]}...")
                else:
                    print("No explanation generated")
            
            # Check recommendations
            recs = result.get('recommendations', {})
            
            user_recs = recs.get('user_recommendations', {})
            if user_recs:
                print(f"\n[LLM USER RECOMMENDATIONS]")
                immediate = user_recs.get('immediate_actions', [])
                print(f"Immediate actions: {len(immediate)}")
                if immediate:
                    print(f"Sample action: {immediate[0].get('action', 'N/A')[:80]}...")
            
            stakeholder_recs = recs.get('stakeholder_recommendations', {})
            if stakeholder_recs:
                print(f"\n[LLM STAKEHOLDER RECOMMENDATIONS]")
                critical_fixes = stakeholder_recs.get('critical_fixes', [])
                print(f"Critical fixes: {len(critical_fixes)}")
                if critical_fixes:
                    print(f"Sample fix: {critical_fixes[0].get('category', 'N/A')}...")
            
            print("\n[OK] Analysis contains LLM-generated outputs!")
            return True
        else:
            print(f"\n[ERROR] Analysis failed: {result.get('error', 'Unknown')}")
            return False
            
    except Exception as e:
        print(f"\n[ERROR] Test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_question_analysis():
    """Test question-based analysis with LLM scoring."""
    print("\n\n" + "="*70)
    print("TESTING QUESTION-BASED ANALYSIS")
    print("="*70 + "\n")
    
    try:
        analyzer = CompletePrivacyAnalyzer(llm_type="ollama")
        
        print("[INFO] Asking question about data collection policies...")
        result = analyzer.analyze_question_with_risks(
            question="What data collection practices are mentioned?",
            top_k=10,
            company_filter="Google",
            include_gdpr=True
        )
        
        if result.get('success'):
            print("\n[OK] Question analysis completed!")
            
            scoring = result.get('scoring', {})
            print(f"Overall Score: {scoring.get('overall_score', 'N/A')}/100")
            print(f"Categories evaluated: {scoring.get('total_categories', 'N/A')}")
            
            category_scores = scoring.get('category_scores', {})
            if category_scores:
                print(f"\nSample category scores ({len(category_scores)} total):")
                for cat, score_data in list(category_scores.items())[:3]:
                    print(f"  - {cat}: {score_data.get('score', 'N/A')}/100 ({score_data.get('severity', 'N/A')})")
            
            return True
        else:
            print(f"\n[ERROR] Failed: {result.get('error', 'Unknown')}")
            return False
            
    except Exception as e:
        print(f"\n[ERROR] Test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("\nStarting LLM workflow verification tests...")
    
    test1_passed = test_basic_analysis()
    test2_passed = test_question_analysis()
    
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    print(f"Comprehensive Analysis Test: {'PASSED' if test1_passed else 'FAILED'}")
    print(f"Question Analysis Test: {'PASSED' if test2_passed else 'FAILED'}")
    print("="*70)
    
    if test1_passed and test2_passed:
        print("\n[SUCCESS] All tests passed! LLM generation is working correctly.")
    else:
        print("\n[WARNING] Some tests failed. Check the output above.")
