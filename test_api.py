import requests
import json

BASE_URL = "http://localhost:8000"

def test_api():
    """Test all API endpoints."""
    print("="*70)
    print("API ENDPOINT TESTS")
    print("="*70 + "\n")
    
    # Test 1: Health check
    print("TEST 1: Health Check")
    print("-"*70)
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}\n")
    
    # Test 2: Get companies
    print("TEST 2: Get Companies")
    print("-"*70)
    response = requests.get(f"{BASE_URL}/companies")
    data = response.json()
    print(f"Status: {response.status_code}")
    print(f"Companies found: {data['count']}")
    print(f"Companies: {', '.join(data['companies'][:5])}...\n")
    companies = data['companies']
    
    # Test 3: Ask question
    print("TEST 3: Ask Question")
    print("-"*70)
    response = requests.post(
        f"{BASE_URL}/ask",
        json={
            "question": "What data is collected?",
            "top_k": 5
        }
    )
    data = response.json()
    print(f"Status: {response.status_code}")
    if data.get('success'):
        print(f"Answer: {data['answer'][:150]}...")
        print(f"Compliance: {data['compliance']['overall_score']}/100")
        print(f"Safety: {data['safety']['rank']}/10")
        print(f"Total Risks: {data['risks']['total']}\n")
    
    # Test 4: Comprehensive analysis
    print("TEST 4: Comprehensive Analysis")
    print("-"*70)
    response = requests.post(
        f"{BASE_URL}/analyze",
        json={
            "company_filter": companies[0] if companies else None,
            "top_k": 15
        }
    )
    data = response.json()
    print(f"Status: {response.status_code}")
    if data.get('success'):
        print(f"Company: {data['company']}")
        print(f"Compliance: {data['compliance']['overall_score']}/100")
        print(f"Safety: {data['safety']['rank']}/10")
        print(f"Risks: {data['risks']['total_detected']}")
        print(f"Recommendations: {len(data['recommendations'])}\n")
    
    # Test 5: Compare companies
    print("TEST 5: Compare Companies")
    print("-"*70)
    test_companies = companies[:3] if len(companies) >= 3 else companies
    response = requests.post(
        f"{BASE_URL}/compare",
        json={
            "question": "third party data sharing",
            "companies": test_companies,
            "top_k": 3
        }
    )
    data = response.json()
    print(f"Status: {response.status_code}")
    if data.get('success'):
        print(f"Compared: {len(data['companies_compared'])} companies")
        print(f"Rankings:")
        for rank in data['ranking']:
            print(f"  {rank['rank']}. {rank['company']} - {rank['compliance_score']}/100")
    
    # Test 6: Statistics
    print("\nTEST 6: Get Statistics")
    print("-"*70)
    response = requests.get(f"{BASE_URL}/stats")
    data = response.json()
    print(f"Status: {response.status_code}")
    if data.get('success'):
        stats = data['statistics']
        print(f"Total Companies: {stats['total_companies']}")
        print(f"Total Chunks: {stats['total_chunks']}")
        print(f"Vector Dimension: {stats['vector_dimension']}")
    
    print("\n" + "="*70)
    print("✅ All API tests complete!")
    print("="*70)

if __name__ == "__main__":
    try:
        test_api()
    except requests.exceptions.ConnectionError:
        print("❌ Error: Could not connect to API")
        print("   Make sure the server is running:")
        print("   uvicorn app.main:app --reload")