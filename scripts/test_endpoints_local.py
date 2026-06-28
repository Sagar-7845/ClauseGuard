#!/usr/bin/env python3
"""Run local flow: analyze -> explain -> recommend without starting the HTTP server.

This verifies the same code paths used by the endpoints but calls the methods directly.
"""
import json
import sys
import traceback
from app.complete_analysis import CompletePrivacyAnalyzer


def run():
    try:
        print("[TEST] Initializing analyzer, explainer, recommender...")
        analyzer = CompletePrivacyAnalyzer(llm_type="ollama")

        company = "Amazon"
        print(f"[TEST] Running comprehensive analysis for {company}...")
        analysis = analyzer.comprehensive_policy_analysis(company_filter=company, top_k=5)

        if not analysis.get('success'):
            print(f"[ERROR] Analysis failed: {analysis.get('error')}")
            return 1

        score_result = analysis.get('score_result', {})
        print(f"[TEST] score_result overall_score: {score_result.get('overall_score')}")
        cs = score_result.get('category_scores')
        print(f"[TEST] category_scores type: {type(cs)}; keys: {list(cs.keys()) if isinstance(cs, dict) else cs}")

        print('\n[TEST] Running explainer.explain_score with the score_result (separate call)...')
        explanation = analyzer.explainer.explain_score(score_result, company, retrieve_evidence=False)
        print(f"[TEST] Explanation overall_score: {explanation.get('overall_score')}")
        print(f"[TEST] Explanation category_explanations count: {len(explanation.get('category_explanations', []))}")

        print('\n[TEST] Running recommender.generate_recommendations with the score_result (separate call)...')
        recommendations = analyzer.recommender.generate_recommendations(score_result, explanation, company)
        print(f"[TEST] Recommendations keys: {list(recommendations.keys())}")
        print(f"[TEST] total_risky_clauses: {recommendations.get('total_risky_clauses')}")

        print('\n[OK] Local endpoint-style test completed successfully')
        return 0

    except Exception as e:
        print(f"[EXCEPTION] {e}")
        traceback.print_exc()
        return 2


if __name__ == '__main__':
    sys.exit(run())
