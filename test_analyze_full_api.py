"""Test the /analyze-full endpoint"""
import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_analyze_full():
    """Test the comprehensive /analyze-full endpoint"""
    print("=" * 80)
    print("TESTING /analyze-full ENDPOINT")
    print("=" * 80)
    
    payload = {
        "company_filter": ["Amazon"],
        "top_k": 5
    }
    
    print(f"\nRequest payload:")
    print(json.dumps(payload, indent=2))
    
    print(f"\nCalling POST {BASE_URL}/analyze-full...")
    start = time.time()
    
    try:
        response = requests.post(f"{BASE_URL}/analyze-full", json=payload, timeout=120)
        elapsed = time.time() - start
        
        print(f"Status Code: {response.status_code}")
        print(f"Response Time: {elapsed:.2f}s")
        
        if response.status_code == 200:
            data = response.json()
            print("\n✅ SUCCESS - Response received")
            
            # Show structure
            print(f"\nResponse Keys: {list(data.keys())}")
            
            # Show company
            if 'company' in data:
                print(f"\nCompany: {data['company']}")
            
            # Show analysis scores
            if 'analysis' in data:
                analysis = data['analysis']
                if 'score_result' in analysis:
                    score_result = analysis['score_result']
                    print(f"\n[ANALYSIS - Score Result]:")
                    print(f"  Overall Score: {score_result.get('overall_score')}/100")
                    print(f"  Grade: {score_result.get('grade')}")
                    print(f"  Category Scores: {len(score_result.get('category_scores', {}))}")
                    
                    # Show sample categories
                    for i, (cat, details) in enumerate(score_result.get('category_scores', {}).items()):
                        if i < 3:
                            print(f"    - {cat}: {details.get('score')}/100")
                
                if 'compliance' in analysis:
                    print(f"\n[ANALYSIS - GDPR Compliance]:")
                    comp = analysis['compliance']
                    print(f"  Score: {comp.get('score')}/100")
                    print(f"  Compliance: {comp.get('compliance_percentage')}%")
            
            # Show explanation
            if 'explanation' in data:
                exp = data['explanation']
                print(f"\n[EXPLANATION]:")
                print(f"  Generated: {len(exp) > 20}")
                if exp:
                    print(f"  Preview: {exp[:100]}...")
            
            # Show recommendations
            if 'recommendations' in data:
                recs = data['recommendations']
                print(f"\n[RECOMMENDATIONS]:")
                user_recs = recs.get('user_recommendations', {})
                stake_recs = recs.get('stakeholder_recommendations', {})
                print(f"  User Immediate Actions: {len(user_recs.get('immediate_actions', []))}")
                print(f"  User Protective Measures: {len(user_recs.get('protective_measures', []))}")
                print(f"  Stakeholder Critical Fixes: {len(stake_recs.get('critical_fixes', []))}")
            
            # Show response time
            if 'response_time_seconds' in data:
                print(f"\n[METADATA]:")
                print(f"  Total Response Time: {data['response_time_seconds']:.2f}s")
            
            print("\n" + "=" * 80)
            print("✅ /analyze-full ENDPOINT WORKING")
            print("=" * 80)
            return True
        else:
            print(f"\n❌ ERROR - Status {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"\n❌ ERROR - {type(e).__name__}: {e}")
        return False

if __name__ == "__main__":
    success = test_analyze_full()
    exit(0 if success else 1)
