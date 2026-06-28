#!/usr/bin/env python3
"""
Test script for the fixed seamless endpoints
Run this after updating the code to verify everything works
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def print_section(title):
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70 + "\n")

def test_explain_endpoint():
    """Test the new seamless /explain endpoint"""
    print_section("TEST 1: /explain Endpoint (Seamless)")
    
    payload = {
        "company": "Microsoft",
        "top_k": 20
    }
    
    print(f"📤 Sending request:")
    print(json.dumps(payload, indent=2))
    print("\n⏳ Waiting for response (this may take 60-90 seconds)...\n")
    
    start = time.time()
    
    try:
        response = requests.post(
            f"{BASE_URL}/explain",
            json=payload,
            timeout=300
        )
        
        elapsed = time.time() - start
        
        if response.status_code == 200:
            result = response.json()
            
            print(f"✅ Success! (took {elapsed:.1f}s)")
            print(f"\n📊 Results:")
            print(f"   Company: {result['company']}")
            print(f"   Overall Score: {result['overall_score']}/100")
            print(f"   Grade: {result['grade']}")
            
            explanation = result['explanation']
            print(f"\n📝 Explanation Preview:")
            print(f"   Overall: {explanation['overall_explanation'][:200]}...")
            print(f"\n🔍 Key Findings ({len(explanation['key_findings'])}):")
            for finding in explanation['key_findings'][:3]:
                print(f"      • {finding}")
            
            print(f"\n💡 Actionable Insights ({len(explanation['actionable_insights'])}):")
            for insight in explanation['actionable_insights'][:3]:
                print(f"      • {insight}")
            
            return True
        else:
            print(f"❌ Error {response.status_code}")
            print(f"   {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Exception: {e}")
        return False


def test_recommend_endpoint():
    """Test the new seamless /recommend endpoint"""
    print_section("TEST 2: /recommend Endpoint (Seamless)")
    
    payload = {
        "company": "Microsoft",
        "top_k": 20
    }
    
    print(f"📤 Sending request:")
    print(json.dumps(payload, indent=2))
    print("\n⏳ Waiting for response (this may take 60-90 seconds)...\n")
    
    start = time.time()
    
    try:
        response = requests.post(
            f"{BASE_URL}/recommend",
            json=payload,
            timeout=300
        )
        
        elapsed = time.time() - start
        
        if response.status_code == 200:
            result = response.json()
            
            print(f"✅ Success! (took {elapsed:.1f}s)")
            print(f"\n📊 Results:")
            print(f"   Company: {result['company']}")
            print(f"   Overall Score: {result['overall_score']}/100")
            print(f"   Grade: {result['grade']}")
            
            recommendations = result['recommendations']
            
            print(f"\n👤 User Recommendations:")
            user_recs = recommendations.get('user_recommendations', {})
            
            print(f"\n   Immediate Actions ({len(user_recs.get('immediate_actions', []))}):")
            for action in user_recs.get('immediate_actions', [])[:3]:
                print(f"      • {action.get('action', 'N/A')}")
                print(f"        How: {action.get('how_to', 'N/A')[:60]}...")
            
            print(f"\n🏢 Stakeholder Recommendations:")
            stakeholder = recommendations.get('stakeholder_recommendations', {})
            
            print(f"\n   Executive Summary:")
            summary = stakeholder.get('executive_summary', 'N/A')
            print(f"      {summary[:200]}...")
            
            print(f"\n   Critical Fixes ({len(stakeholder.get('critical_fixes', []))}):")
            for fix in stakeholder.get('critical_fixes', [])[:3]:
                print(f"      • {fix.get('category', 'N/A')}: {fix.get('current_issue', 'N/A')[:50]}...")
            
            return True
        else:
            print(f"❌ Error {response.status_code}")
            print(f"   {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Exception: {e}")
        return False


def test_analyze_endpoint():
    """Test /analyze-v2 to ensure it still works"""
    print_section("TEST 3: /analyze-v2 Endpoint (Baseline)")
    
    payload = {
        "company_filter": "Microsoft",
        "top_k": 20
    }
    
    print(f"📤 Sending request:")
    print(json.dumps(payload, indent=2))
    print("\n⏳ Waiting for response (this may take 60-90 seconds)...\n")
    
    start = time.time()
    
    try:
        response = requests.post(
            f"{BASE_URL}/analyze-v2",
            json=payload,
            timeout=300
        )
        
        elapsed = time.time() - start
        
        if response.status_code == 200:
            result = response.json()
            
            print(f"✅ Success! (took {elapsed:.1f}s)")
            print(f"\n📊 Compliance Scores:")
            compliance = result.get('compliance', {})
            print(f"   LLM Score: {compliance.get('llm_score', 0)}/100")
            print(f"   GDPR Score: {compliance.get('gdpr_score', 0)}/100")
            print(f"   Combined: {compliance.get('combined_score', 0)}/100")
            print(f"   Grade: {compliance.get('grade', 'N/A')}")
            
            print(f"\n🎯 Category Breakdown:")
            categories = compliance.get('category_scores', {})
            for cat, data in list(categories.items())[:5]:
                score = data.get('score', 0)
                severity = data.get('severity', 'N/A')
                print(f"      {cat}: {score:.0f}/100 ({severity})")
            
            # Check for score_result
            score_result = result.get('score_result', {})
            print(f"\n✓ score_result present: {bool(score_result)}")
            print(f"✓ overall_score: {score_result.get('overall_score', 0)}")
            
            return True
        else:
            print(f"❌ Error {response.status_code}")
            print(f"   {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Exception: {e}")
        return False


def test_complete_workflow():
    """Test the complete workflow"""
    print_section("TEST 4: Complete Workflow")
    
    print("This test will run all three endpoints in sequence:\n")
    print("   1. /analyze-v2")
    print("   2. /explain")
    print("   3. /recommend")
    print("\n⏳ Total estimated time: 3-5 minutes\n")
    
    company = "Microsoft"
    
    # Step 1: Analyze
    print("━"*70)
    print("STEP 1: Analyzing policy...")
    print("━"*70)
    
    analyze_payload = {"company_filter": company, "top_k": 15}
    analyze_start = time.time()
    
    try:
        analyze_response = requests.post(
            f"{BASE_URL}/analyze-v2",
            json=analyze_payload,
            timeout=300
        )
        
        if analyze_response.status_code != 200:
            print(f"❌ Analyze failed: {analyze_response.status_code}")
            return False
        
        analyze_time = time.time() - analyze_start
        analysis = analyze_response.json()
        score = analysis['compliance']['llm_score']
        
        print(f"✅ Analysis complete (took {analyze_time:.1f}s)")
        print(f"   Score: {score}/100")
        
    except Exception as e:
        print(f"❌ Analyze exception: {e}")
        return False
    
    # Step 2: Explain
    print("\n" + "━"*70)
    print("STEP 2: Generating explanation...")
    print("━"*70)
    
    explain_payload = {"company": company, "top_k": 15}
    explain_start = time.time()
    
    try:
        explain_response = requests.post(
            f"{BASE_URL}/explain",
            json=explain_payload,
            timeout=300
        )
        
        if explain_response.status_code != 200:
            print(f"❌ Explain failed: {explain_response.status_code}")
            print(f"   {explain_response.text}")
            return False
        
        explain_time = time.time() - explain_start
        explanation = explain_response.json()
        
        print(f"✅ Explanation complete (took {explain_time:.1f}s)")
        print(f"   Key findings: {len(explanation['explanation']['key_findings'])}")
        print(f"   Insights: {len(explanation['explanation']['actionable_insights'])}")
        
    except Exception as e:
        print(f"❌ Explain exception: {e}")
        return False
    
    # Step 3: Recommend
    print("\n" + "━"*70)
    print("STEP 3: Generating recommendations...")
    print("━"*70)
    
    recommend_payload = {"company": company, "top_k": 15}
    recommend_start = time.time()
    
    try:
        recommend_response = requests.post(
            f"{BASE_URL}/recommend",
            json=recommend_payload,
            timeout=300
        )
        
        if recommend_response.status_code != 200:
            print(f"❌ Recommend failed: {recommend_response.status_code}")
            print(f"   {recommend_response.text}")
            return False
        
        recommend_time = time.time() - recommend_start
        recommendations = recommend_response.json()
        
        print(f"✅ Recommendations complete (took {recommend_time:.1f}s)")
        
        recs = recommendations['recommendations']
        user_actions = len(recs.get('user_recommendations', {}).get('immediate_actions', []))
        stakeholder_fixes = len(recs.get('stakeholder_recommendations', {}).get('critical_fixes', []))
        
        print(f"   User actions: {user_actions}")
        print(f"   Stakeholder fixes: {stakeholder_fixes}")
        
    except Exception as e:
        print(f"❌ Recommend exception: {e}")
        return False
    
    # Summary
    total_time = analyze_time + explain_time + recommend_time
    
    print("\n" + "="*70)
    print("📊 WORKFLOW SUMMARY")
    print("="*70)
    print(f"   Total time: {total_time:.1f}s")
    print(f"   Analyze: {analyze_time:.1f}s")
    print(f"   Explain: {explain_time:.1f}s")
    print(f"   Recommend: {recommend_time:.1f}s")
    print(f"\n✅ Complete workflow successful!")
    
    return True


def main():
    """Run all tests"""
    print("\n" + "╔"+ "="*68 + "╗")
    print("║" + " "*15 + "PRIVACY POLICY API TEST SUITE" + " "*23 + "║")
    print("╚"+ "="*68 + "╝")
    
    print("\n📋 Tests to run:")
    print("   1. /explain endpoint (seamless)")
    print("   2. /recommend endpoint (seamless)")
    print("   3. /analyze-v2 endpoint (baseline)")
    print("   4. Complete workflow")
    
    input("\n⏎ Press Enter to start tests...")
    
    results = {
        "explain": False,
        "recommend": False,
        "analyze": False,
        "workflow": False
    }
    
    # Run tests
    results["explain"] = test_explain_endpoint()
    time.sleep(2)
    
    results["recommend"] = test_recommend_endpoint()
    time.sleep(2)
    
    results["analyze"] = test_analyze_endpoint()
    time.sleep(2)
    
    results["workflow"] = test_complete_workflow()
    
    # Final summary
    print("\n\n" + "╔"+ "="*68 + "╗")
    print("║" + " "*22 + "TEST RESULTS" + " "*34 + "║")
    print("╚"+ "="*68 + "╝\n")
    
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"   {test_name:15} : {status}")
    
    total = sum(results.values())
    print(f"\n📊 Total: {total}/{len(results)} tests passed")
    
    if total == len(results):
        print("\n🎉 All tests passed! Your API is working perfectly!")
    else:
        print("\n⚠️ Some tests failed. Check the logs above for details.")


if __name__ == "__main__":
    main()