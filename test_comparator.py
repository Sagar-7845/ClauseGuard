"""
Test Policy Version Comparator.
"""

from app.policy_comparator import PolicyVersionComparator


def test_comparator():
    """Test policy version comparison."""
    print("="*80)
    print("POLICY COMPARATOR TEST")
    print("="*80 + "\n")
    
    comparator = PolicyVersionComparator(llm_type="ollama")
    
    # Create mock before/after versions
    before_policy = [{
        'text': """We collect your data and share it with partners for marketing. 
        Data is retained indefinitely. Limited deletion options available.""",
        'company': 'TestCo',
        'chunk_id': '1'
    }]
    
    after_policy = [{
        'text': """We collect only necessary data with your consent. You have full 
        control to access, download, and delete your data at any time. Data is shared 
        only with your explicit permission. Clear retention periods defined.""",
        'company': 'TestCo',
        'chunk_id': '2'
    }]
    
    print("Comparing policy versions...")
    comparison = comparator.compare_versions(
        before_policy,
        after_policy,
        "TestCo",
        ("Before Update", "After Update")
    )
    
    print("\n" + "="*80)
    print("COMPARISON RESULTS")
    print("="*80)
    
    print(f"\n{comparison['summary']}")
    
    print(f"\nScore Change: {comparison['scores']['change']:+.1f} points")
    print(f"Before: {comparison['scores']['before']:.1f}/100")
    print(f"After: {comparison['scores']['after']:.1f}/100")
    
    print(f"\nGrade Change: {comparison['grades']['before']} → {comparison['grades']['after']}")
    
    print(f"\nImprovements:")
    changes = comparison['specific_changes']
    print(f"  Categories Improved: {changes['categories_improved']}")
    print(f"  Categories Worse: {changes['categories_worse']}")
    
    if changes['improvements']:
        print(f"\n  Specific Improvements:")
        for imp in changes['improvements']:
            print(f"    ✅ {imp['category']}: {imp['change']}")
    
    if comparison['remaining_issues']:
        print(f"\nRemaining Issues ({len(comparison['remaining_issues'])}):")
        for issue in comparison['remaining_issues'][:3]:
            print(f"  ⚠️ {issue['category']}: {issue['issue']}")
    
    print("\n" + "="*80)
    print("✅ COMPARATOR TEST COMPLETE")
    print("="*80)


if __name__ == "__main__":
    test_comparator()