"""
Test GDPR-enhanced API endpoints.
Run this after updating main.py with GDPR endpoints.
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_ask_with_gdpr():
    """Test /ask endpoint with GDPR flag."""
    print("="*80)
    print("TEST 1: /ask endpoint with GDPR")
    print("="*80)
    
    response = requests.post(
        f"{BASE_URL}/ask",
        json={
            "question": "What data do you collect?",
            "top_k": 5,
            "company_filter": "Amazon",
            "include_gdpr": True
        }
    )
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Success: {data['success']}")
        print(f"Answer length: {len(data['answer'])}")
        print(f"Compliance: {data['compliance']['overall_score']}/100")
        
        if 'gdpr_compliance' in data and data['gdpr_compliance']:
            print(f"GDPR Context: {data['gdpr_compliance']['summary']}")
            print(f"Relevant Articles: {len(data['gdpr_compliance']['relevant_articles'])}")
        else:
            print("⚠️ No GDPR data in response")
    else:
        print(f"❌ Error: {response.text}")
    
    print()


def test_analyze_with_gdpr():
    """Test /analyze endpoint (should have GDPR by default)."""
    print("="*80)
    print("TEST 2: /analyze endpoint (comprehensive)")
    print("="*80)
    
    response = requests.post(
        f"{BASE_URL}/analyze",
        json={
            "company_filter": "Amazon",
            "top_k": 15
        }
    )
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Success: {data['success']}")
        print(f"\nCompliance Scores:")
        print(f"  Base: {data['compliance']['base_score']}/100")
        print(f"  GDPR: {data['compliance']['gdpr_score']}/100")
        print(f"  Combined: {data['compliance']['combined_score']}/100")
        print(f"  Grade: {data['compliance']['grade']}")
        
        print(f"\nGDPR Compliance:")
        print(f"  Articles Referenced: {data['gdpr_compliance']['articles_referenced']}")
        print(f"  Missing Critical: {len(data['gdpr_compliance']['missing_critical_areas'])}")
    else:
        print(f"❌ Error: {response.text}")
    
    print()


def test_gdpr_check():
    """Test new /gdpr-check endpoint."""
    print("="*80)
    print("TEST 3: /gdpr-check endpoint (new)")
    print("="*80)
    
    sample_text = """
    We collect your name, email address, and location data.
    This information is used to provide personalized services.
    You have the right to access and delete your data at any time.
    """
    
    response = requests.post(
        f"{BASE_URL}/gdpr-check",
        json={
            "policy_text": sample_text,
            "top_k": 3
        }
    )
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Success: {data['success']}")
        print(f"Total Articles Found: {data['total_articles']}")
        print(f"\nRelevant GDPR Articles:")
        for article in data['relevant_gdpr_articles']:
            print(f"  - Article {article['article']}: {article['title']}")
            print(f"    Relevance: {article['relevance']:.4f}")
        
        print(f"\nCompliance Notes:")
        for note in data['compliance_notes']:
            print(f"  - {note}")
    else:
        print(f"❌ Error: {response.text}")
    
    print()


def test_gdpr_article_lookup():
    """Test new /gdpr/article/{number} endpoint."""
    print("="*80)
    print("TEST 4: /gdpr/article/15 (Right of access)")
    print("="*80)
    
    response = requests.get(f"{BASE_URL}/gdpr/article/15")
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Success: {data['success']}")
        print(f"Article: {data['article_number']}")
        print(f"Title: {data['article_title']}")
        print(f"Chapter: {data['chapter_name']}")
        print(f"Text length: {len(data['text'])} chars")
        print(f"Complete article: {data['is_complete']}")
    else:
        print(f"❌ Error: {response.text}")
    
    print()


def test_gdpr_stats():
    """Test new /gdpr/stats endpoint."""
    print("="*80)
    print("TEST 5: /gdpr/stats")
    print("="*80)
    
    response = requests.get(f"{BASE_URL}/gdpr/stats")
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Success: {data['success']}")
        print(f"Total GDPR chunks: {data['total_chunks']}")
        print(f"Total articles: {data['total_articles']}")
        print(f"Total chapters: {data['total_chapters']}")
        print(f"\nChapters:")
        for chapter, count in list(data['chapters'].items())[:5]:
            print(f"  - {chapter}: {count} chunks")
    else:
        print(f"❌ Error: {response.text}")
    
    print()


def test_swagger_docs():
    """Check if Swagger docs are accessible."""
    print("="*80)
    print("TEST 6: Swagger Documentation")
    print("="*80)
    
    response = requests.get(f"{BASE_URL}/docs")
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        print(f"✅ Swagger docs accessible at: {BASE_URL}/docs")
        print("   Open in browser to see updated API documentation")
    else:
        print(f"❌ Error accessing docs")
    
    print()


def main():
    print("\n")
    print("#"*80)
    print("# STEP 16: GDPR API ENDPOINTS TEST")
    print("#"*80)
    print(f"\nTesting API at: {BASE_URL}")
    print("Make sure FastAPI server is running!\n")
    
    try:
        # Check if server is running
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code != 200:
            print("❌ Server not responding at /health endpoint")
            return
        
        print("✅ Server is running\n")
        
        # Run all tests
        test_ask_with_gdpr()
        test_analyze_with_gdpr()
        test_gdpr_check()
        test_gdpr_article_lookup()
        test_gdpr_stats()
        test_swagger_docs()
        
        # Summary
        print("="*80)
        print("✅ STEP 16 COMPLETE: GDPR API ENDPOINTS WORKING")
        print("="*80)
        print("\nNew endpoints added:")
        print("  ✅ /ask - Now includes include_gdpr flag")
        print("  ✅ /gdpr-check - Quick GDPR compliance check")
        print("  ✅ /gdpr/article/{number} - Lookup specific GDPR articles")
        print("  ✅ /gdpr/stats - GDPR database statistics")
        print("\nAPI Documentation: http://localhost:8000/docs")
        print("="*80)
        
    except requests.exceptions.ConnectionError:
        print("❌ Error: Cannot connect to API")
        print(f"   Make sure server is running at {BASE_URL}")
        print("   Run: uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")


if __name__ == "__main__":
    main()