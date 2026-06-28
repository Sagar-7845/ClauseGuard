import time
import requests
import json
from statistics import mean, stdev

BASE_URL = "http://localhost:8000"

def test_api_response_times():
    """Test API endpoint response times."""
    print("="*70)
    print("API RESPONSE TIME TESTS")
    print("="*70)
    
    test_queries = [
        "What data is collected?",
        "How is data shared with third parties?",
        "Can I delete my account?",
        "What cookies are used?",
        "How long is data retained?"
    ]
    
    times = []
    results = []
    
    for i, query in enumerate(test_queries, 1):
        print(f"\nTest {i}/5: '{query}'")
        start = time.time()
        
        try:
            response = requests.post(
                f"{BASE_URL}/ask",
                json={"question": query, "top_k": 5},
                timeout=300
            )
            elapsed = time.time() - start
            times.append(elapsed)
            
            if response.status_code == 200:
                data = response.json()
                cache_hit = data.get('cache_hit', False)
                results.append({
                    "query": query,
                    "time": elapsed,
                    "cache_hit": cache_hit,
                    "compliance": data['compliance']['overall_score'],
                    "risks": data['risks']['total']
                })
                print(f"  Time: {elapsed:.2f}s")
                print(f"  Cache Hit: {cache_hit}")
                print(f"  Compliance: {data['compliance']['overall_score']}/100")
            else:
                print(f"  Error: {response.status_code}")
        except requests.exceptions.Timeout:
            print(f"  Timeout after 300s")
        except Exception as e:
            print(f"  Error: {e}")
    
    return times, results


def test_cache_effectiveness():
    """Test if caching is working by asking same question twice."""
    print("\n" + "="*70)
    print("CACHE EFFECTIVENESS TEST")
    print("="*70)
    
    query = "What personal information is collected?"
    
    print("\nFirst request (should be slow)...")
    start = time.time()
    response1 = requests.post(
        f"{BASE_URL}/ask",
        json={"question": query, "top_k": 5},
        timeout=300
    )
    time1 = time.time() - start
    cache_hit1 = response1.json().get('cache_hit', False) if response1.status_code == 200 else False
    
    print(f"  Time: {time1:.2f}s")
    print(f"  Cache Hit: {cache_hit1}")
    
    print("\nSecond request (should be fast if cached)...")
    start = time.time()
    response2 = requests.post(
        f"{BASE_URL}/ask",
        json={"question": query, "top_k": 5},
        timeout=300
    )
    time2 = time.time() - start
    cache_hit2 = response2.json().get('cache_hit', False) if response2.status_code == 200 else False
    
    print(f"  Time: {time2:.2f}s")
    print(f"  Cache Hit: {cache_hit2}")
    
    if cache_hit2:
        speedup = time1 / time2
        print(f"\n  Speedup: {speedup:.1f}x faster!")
        print(f"  Time saved: {time1 - time2:.2f}s")
    else:
        print("\n  Warning: Cache not working properly")
    
    return time1, time2, cache_hit2


def check_monitoring_stats():
    """Check current monitoring statistics."""
    print("\n" + "="*70)
    print("MONITORING STATISTICS")
    print("="*70)
    
    # Query stats
    response = requests.get(f"{BASE_URL}/monitoring/query-stats?last_n=10")
    if response.status_code == 200:
        stats = response.json()['stats']
        print("\nQuery Statistics (last 10):")
        print(f"  Total Queries: {stats['total_queries']}")
        print(f"  Success Rate: {stats['success_rate']:.1f}%")
        print(f"  Avg Response Time: {stats['avg_response_time']:.2f}s")
        print(f"  Avg Compliance Score: {stats.get('avg_compliance_score', 'N/A')}")
    
    # Cache stats
    response = requests.get(f"{BASE_URL}/monitoring/cache-stats")
    if response.status_code == 200:
        cache = response.json()['cache']
        print("\nCache Statistics:")
        print(f"  Cached Entries: {cache['size']}/{cache['max_size']}")
        print(f"  TTL: {cache['ttl_seconds']}s ({cache['ttl_seconds']/60:.0f} minutes)")


def generate_recommendations(avg_time, cache_working):
    """Generate optimization recommendations."""
    print("\n" + "="*70)
    print("OPTIMIZATION RECOMMENDATIONS")
    print("="*70 + "\n")
    
    recommendations = []
    
    if avg_time > 60:
        recommendations.append({
            "priority": "HIGH",
            "issue": f"LLM response time is very slow ({avg_time:.0f}s average)",
            "solutions": [
                "Switch to llama3.2:1b model (3-5x faster)",
                "Reduce top_k from 10 to 3-5 chunks",
                "Use response streaming for better UX",
                "Consider using OpenAI API for faster responses"
            ]
        })
    
    if cache_working:
        recommendations.append({
            "priority": "LOW",
            "issue": "Caching is working well",
            "solutions": [
                "Consider increasing cache size for more entries",
                "Implement cache warming for common questions"
            ]
        })
    else:
        recommendations.append({
            "priority": "HIGH",
            "issue": "Caching not working properly",
            "solutions": [
                "Check cache implementation in main.py",
                "Verify cache_hit flag in responses"
            ]
        })
    
    recommendations.append({
        "priority": "MEDIUM",
        "issue": "General optimizations",
        "solutions": [
            "Implement async processing for long-running queries",
            "Add database indexing for faster retrieval",
            "Use CDN for static assets",
            "Implement rate limiting to prevent abuse"
        ]
    })
    
    for i, rec in enumerate(recommendations, 1):
        print(f"{i}. [{rec['priority']}] {rec['issue']}")
        for sol in rec['solutions']:
            print(f"   - {sol}")
        print()


def main():
    print("\n")
    print("#"*70)
    print("# PERFORMANCE OPTIMIZATION SUITE")
    print("#"*70)
    print("\nMake sure FastAPI server is running at", BASE_URL)
    print("\nStarting tests...\n")
    
    try:
        # Test 1: API response times
        times, results = test_api_response_times()
        
        if times:
            avg_time = mean(times)
            print("\n" + "="*70)
            print("RESPONSE TIME SUMMARY")
            print("="*70)
            print(f"Average: {avg_time:.2f}s")
            print(f"Min: {min(times):.2f}s")
            print(f"Max: {max(times):.2f}s")
            if len(times) > 1:
                print(f"Std Dev: {stdev(times):.2f}s")
        
        # Test 2: Cache effectiveness
        time1, time2, cache_working = test_cache_effectiveness()
        
        # Test 3: Check monitoring
        check_monitoring_stats()
        
        # Generate recommendations
        if times:
            generate_recommendations(mean(times), cache_working)
        
        print("="*70)
        print("PERFORMANCE TESTING COMPLETE")
        print("="*70)
        
    except requests.exceptions.ConnectionError:
        print("\nError: Cannot connect to API")
        print(f"Make sure server is running at {BASE_URL}")
    except Exception as e:
        print(f"\nError: {e}")


if __name__ == "__main__":
    main()