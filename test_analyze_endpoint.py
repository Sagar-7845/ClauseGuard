#!/usr/bin/env python3
"""Quick test of analyze endpoint logic"""

import sys
import os
import json

# Force UTF-8
if sys.platform == 'win32':
    import io
    try:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')
    except:
        pass

print("[INFO] Starting analyze-v2 endpoint test...\n")

try:
    print("[1/5] Importing modules...")
    from app.complete_analysis import CompletePrivacyAnalyzer
    print("[OK] Modules imported\n")
    
    print("[2/5] Initializing analyzer...")
    analyzer = CompletePrivacyAnalyzer(llm_type="ollama")
    print("[OK] Analyzer initialized\n")
    
    print("[3/5] Running analysis request (this may take a while)...")
    result = analyzer.comprehensive_policy_analysis(
        company_filter="Google",
        top_k=10
    )
    print("[OK] Analysis request completed\n")
    
    print("[4/5] Checking result structure...")
    if result.get('success'):
        print("[OK] Result marked as successful")
        
        # Check key fields
        required_fields = ['company', 'executive_summary', 'compliance', 'detailed_analysis', 'gdpr_compliance', 'recommendations']
        missing = [f for f in required_fields if f not in result]
        
        if missing:
            print(f"[WARNING] Missing fields: {missing}")
        else:
            print(f"[OK] All required fields present")
        
        # Check for data
        compliance = result.get('compliance', {})
        print(f"[OK] LLM Score: {compliance.get('llm_score', 'N/A')}/100")
        
        recommendations = result.get('recommendations', {})
        print(f"[OK] Risky clauses: {recommendations.get('total_risky_clauses', 'N/A')}")
    else:
        print(f"[ERROR] Analysis failed: {result.get('error', 'Unknown')}")
        sys.exit(1)
    
    print("\n[5/5] Test completed successfully!")
    print("[OK] No obvious errors detected\n")
    
except KeyboardInterrupt:
    print("\n[INTERRUPTED] Test cancelled by user")
    sys.exit(0)
except Exception as e:
    print(f"\n[ERROR] Test failed: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
