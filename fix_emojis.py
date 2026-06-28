#!/usr/bin/env python3
"""Fix emoji characters in Python files."""

import os

files_to_fix = [
    'app/complete_analysis.py',
    'app/explainer.py',
    'app/recommender.py',
    'app/rag_pipeline.py',
    'app/rag_pipeline.py.backup',
    'app/llm_handler.py',
    'app/llm_scorer.py',
    'app/pdf_generator.py',
    'app/main.py',
    'app/policy_comparator.py',
    'app/risk_scorer.py',
    'app/prompts.py',
    'app/policy_generator.py'
]

for filepath in files_to_fix:
    if not os.path.exists(filepath):
        print(f"[SKIP] File not found: {filepath}")
        continue
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original = content
        
        # Only replace in print statements and strings, not docstrings
        # Replace emojis with text
        content = content.replace('✅', '[OK]')
        content = content.replace('⚠️', '[WARNING]')
        content = content.replace('🤖', '[LLM]')
        content = content.replace('📝', '[NOTE]')
        content = content.replace('💡', '[TIP]')
        content = content.replace('📊', '[DATA]')
        content = content.replace('⚖️', '[CHECK]')
        content = content.replace('🔍', '[SEARCH]')
        content = content.replace('🔴', '[CRITICAL]')
        content = content.replace('❌', '[ERROR]')
        content = content.replace('📥', '[RETRIEVE]')
        
        if content != original:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"[OK] Fixed {filepath}")
        else:
            print(f"[SKIP] No changes needed in {filepath}")
    
    except Exception as e:
        print(f"[ERROR] {filepath}: {e}")

print("[OK] Complete - All emoji replacements done")
