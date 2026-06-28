import json


def normalize_score_result(raw_payload, fallback_payload=None):
    """Normalize score_result similar to API endpoint logic for debugging."""
    score_result = raw_payload.get('score_result', fallback_payload or {})

    if isinstance(score_result, str):
        try:
            score_result = json.loads(score_result)
            print("[SIM] Parsed score_result from JSON string")
        except Exception:
            print("[SIM] Failed to parse score_result string; using empty dict")
            score_result = {}

    cs = score_result.get('category_scores') if isinstance(score_result, dict) else None
    if isinstance(cs, str):
        try:
            score_result['category_scores'] = json.loads(cs)
            print("[SIM] Parsed category_scores from JSON string")
        except Exception:
            print("[SIM] Failed to parse category_scores string; converting to empty dict")
            score_result['category_scores'] = {}
    elif isinstance(cs, list):
        # Try to reconstruct dict from common list shapes
        try:
            if all(isinstance(item, (list, tuple)) and len(item) == 2 for item in cs):
                score_result['category_scores'] = dict(cs)
                print("[SIM] Reconstructed category_scores from list of pairs")
            elif all(isinstance(item, dict) and ('category' in item or 'name' in item) for item in cs):
                reconstructed = {}
                for item in cs:
                    key = item.get('category') or item.get('name')
                    val = {k: v for k, v in item.items() if k not in ('category', 'name')}
                    reconstructed[key] = val
                score_result['category_scores'] = reconstructed
                print("[SIM] Reconstructed category_scores from list of dicts")
            else:
                print("[SIM] Unrecognized category_scores list shape; converting to empty dict")
                score_result['category_scores'] = {}
        except Exception as e:
            print(f"[SIM] Failed to reconstruct category_scores from list: {e}")
            score_result['category_scores'] = {}

    return score_result


def main():
    # Sample well-formed score_result
    sample = {
        "overall_score": 52.5,
        "grade": "D",
        "category_scores": {
            "Data Collection": {"score": 60, "severity": "MEDIUM", "reasoning": "...", "evidence": "...", "gdpr_articles": [5,6]},
            "Tracking & Profiling": {"score": 50, "severity": "HIGH", "reasoning": "...", "evidence": "...", "gdpr_articles": [7]}
        },
        "detailed_evaluations": [],
        "total_categories_evaluated": 2
    }

    cases = {
        "proper": {"score_result": sample},
        "double_serialized": {"score_result": json.dumps(sample)},
        "category_scores_string": {"score_result": {**sample, "category_scores": json.dumps(sample['category_scores'])}},
        "category_scores_list": {"score_result": {**sample, "category_scores": list(sample['category_scores'].items())}}
    }

    for name, payload in cases.items():
        print('\n--- CASE:', name, '---')
        normalized = normalize_score_result(payload)
        print('Type:', type(normalized))
        cs = normalized.get('category_scores')
        print('category_scores type:', type(cs))
        if isinstance(cs, dict):
            print('category keys:', list(cs.keys()))
        else:
            print('category_scores preview:', cs)


if __name__ == '__main__':
    main()
