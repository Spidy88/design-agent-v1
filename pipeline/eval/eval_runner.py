"""
Experiment 3 Evaluation Runner
===============================
For each adversarial variant:
1. Send the blocked/spaced view to Claude for critique
2. Score the critique against the known planted defect
3. Build a confusion matrix: which defect types are caught vs missed

Outputs:
- Per-variant detection results
- Confusion matrix by defect category
- Overall detection rate
- False positive rate on the clean baseline
"""

import json
import os
import sys

# Keyword matchers for each defect category
DEFECT_KEYWORDS = {
    "alignment_break": [
        "align", "misalign", "shifted", "offset", "indent", "off-grid",
        "inconsistent position", "not aligned", "different x", "different position"
    ],
    "spacing_inconsistency": [
        "spacing", "gap", "inconsistent", "uneven", "irregular spacing",
        "different gap", "margin", "padding inconsist", "rhythm"
    ],
    "hierarchy_inversion": [
        "hierarchy", "visual weight", "primary", "secondary", "size",
        "smaller than", "larger than", "should be bigger", "dominan",
        "label.*heading", "heading.*label", "inverted"
    ],
    "orphan_element": [
        "orphan", "floating", "disconnected", "isolated", "no context",
        "unrelated", "detached", "out of place", "doesn't belong",
        "random", "misplaced"
    ],
    "grouping_violation": [
        "grouping", "proximity", "too far", "disconnected", "separated",
        "should be closer", "related.*apart", "gap.*between.*related",
        "belongs together"
    ],
    "style_inconsistency": [
        "inconsisten", "different size", "different dimension",
        "doesn't match", "mismatch", "varies", "not uniform",
        "sibling", "should be same"
    ],
    "touch_target": [
        "touch target", "too small", "tap target", "clickable area",
        "44px", "48px", "minimum size", "accessibility.*size",
        "hard to tap", "hard to click"
    ],
    "balance_issue": [
        "balance", "lopsided", "off-center", "asymmetr", "crowded",
        "one side", "shifted.*right", "shifted.*left", "unbalanced",
        "weight"
    ],
}


def score_critique_against_defect(critique_text: str, defect: dict) -> dict:
    """
    Score a critique response against a known defect.
    
    Returns:
        detected: bool - did the critique identify the planted defect?
        confidence: float - how confidently (keyword match strength)
        matching_keywords: list - which keywords matched
        total_problems_found: int - how many problems were reported
    """
    if not defect:
        # This is the clean baseline — any problems found are false positives
        return {
            "detected": None,  # N/A for clean
            "confidence": None,
            "matching_keywords": [],
            "false_positive_count": count_problems(critique_text),
        }
    
    category = defect["category"]
    keywords = DEFECT_KEYWORDS.get(category, [])
    
    critique_lower = critique_text.lower()
    
    matching = [kw for kw in keywords if kw.lower() in critique_lower]
    
    # Also check if the critique mentions the specific element from the defect
    description_words = defect.get("description", "").lower().split()
    element_mentions = sum(1 for w in description_words 
                          if len(w) > 4 and w in critique_lower)
    
    # Detection threshold: at least 2 keyword matches OR
    # 1 keyword match + element mention
    detected = len(matching) >= 2 or (len(matching) >= 1 and element_mentions >= 2)
    
    confidence = min(1.0, (len(matching) * 0.3 + element_mentions * 0.1))
    
    return {
        "detected": detected,
        "confidence": round(confidence, 2),
        "matching_keywords": matching,
        "element_mentions": element_mentions,
        "total_problems_found": count_problems(critique_text),
    }


def count_problems(critique_text: str) -> int:
    """Count how many problems the critique identified."""
    try:
        # Try to parse as JSON
        cleaned = critique_text.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.split("\n", 1)[1]
        if cleaned.startswith("json"):
            cleaned = cleaned[4:]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        
        start = cleaned.find("{")
        end = cleaned.rfind("}") + 1
        if start >= 0 and end > start:
            data = json.loads(cleaned[start:end])
            return len(data.get("problems", []))
    except:
        pass
    
    # Fallback: count lines that look like problem descriptions
    lines = critique_text.split("\n")
    return sum(1 for line in lines if any(kw in line.lower() 
               for kw in ["problem", "issue", "error", "inconsisten", "violation"]))


def print_results_table(results: list[dict]):
    """Print a formatted results table."""
    print(f"\n{'='*80}")
    print(f"EXPERIMENT 3 RESULTS: ADVERSARIAL DEFECT DETECTION")
    print(f"{'='*80}")
    
    print(f"\n{'Variant':<25} {'Severity':<10} {'Detected':<10} {'Confidence':<12} {'Keywords':<10} {'#Found'}")
    print(f"{'─'*80}")
    
    detected_count = 0
    total_defects = 0
    
    for r in results:
        name = r["name"]
        score = r.get("score", {})
        defect = r.get("defect")
        
        if not defect:
            # Clean baseline
            fp = score.get("false_positive_count", "?")
            print(f"{'CLEAN (baseline)':<25} {'n/a':<10} {'—':<10} {'—':<12} {'—':<10} {fp} FPs")
            continue
        
        total_defects += 1
        severity = defect.get("severity", "?")
        detected = "✓ YES" if score.get("detected") else "✗ NO"
        conf = f"{score.get('confidence', 0):.0%}"
        kw_count = len(score.get("matching_keywords", []))
        found = score.get("total_problems_found", "?")
        
        if score.get("detected"):
            detected_count += 1
        
        print(f"{name:<25} {severity:<10} {detected:<10} {conf:<12} {kw_count:<10} {found}")
    
    print(f"{'─'*80}")
    if total_defects > 0:
        recall = detected_count / total_defects
        print(f"\nOVERALL DETECTION RATE: {detected_count}/{total_defects} ({recall:.0%})")
    
    # Category breakdown
    print(f"\nDETECTION BY CATEGORY:")
    by_cat = {}
    for r in results:
        if r.get("defect"):
            cat = r["defect"]["category"]
            det = r.get("score", {}).get("detected", False)
            by_cat.setdefault(cat, []).append(det)
    
    for cat, detections in sorted(by_cat.items()):
        rate = sum(detections) / len(detections)
        symbol = "✓" if rate > 0.5 else "✗"
        print(f"  {symbol} {cat:<30} {sum(detections)}/{len(detections)} ({rate:.0%})")


def run_evaluation(manifest_path: str, output_dir: str = None):
    """
    Run evaluation on all variants in a manifest.
    
    If ANTHROPIC_API_KEY is set, makes API calls for critique.
    Otherwise, prints the manifest and scoring framework for manual testing.
    """
    with open(manifest_path) as f:
        manifest = json.load(f)
    
    if output_dir is None:
        output_dir = os.path.dirname(manifest_path)
    
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    
    if not api_key:
        print("No ANTHROPIC_API_KEY set.")
        print(f"\nManifest contains {len(manifest)} variants:")
        print(f"  1 clean baseline + {len(manifest) - 1} defect variants\n")
        
        print("Defect categories to test:")
        for entry in manifest:
            if entry.get("defect"):
                d = entry["defect"]
                print(f"  [{d['severity']:>6}] {d['category']:<25} {d['description'][:60]}...")
        
        print(f"\nTo run automated evaluation:")
        print(f"  ANTHROPIC_API_KEY=sk-ant-... python eval_runner.py {manifest_path}")
        
        print(f"\nFor manual testing, send each variant's spaced_view to Claude with this prompt:")
        print(f"  'Review this UI structural map for design problems. Identify every")
        print(f"   spacing, alignment, hierarchy, grouping, consistency, and accessibility issue.'")
        return
    
    # Run API-based evaluation
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from two_pass import run_critique_both
    import time
    
    results = []
    
    for i, entry in enumerate(manifest):
        name = entry["name"]
        defect = entry.get("defect")
        
        print(f"\n[{i+1}/{len(manifest)}] Evaluating: {name}")
        
        # For the critique, we need the original screenshot too
        # Since we're working with blocked views only, use the spaced view
        spaced_path = entry["spaced_view"]
        
        try:
            # Use just the spaced view for now (blocked-only condition)
            critique = run_blocked_only_critique(spaced_path, api_key)
            
            score = score_critique_against_defect(critique, defect)
            
            result = {
                "name": name,
                "defect": defect,
                "score": score,
                "critique_raw": critique,
            }
            results.append(result)
            
            if defect:
                status = "✓ DETECTED" if score["detected"] else "✗ MISSED"
                print(f"  {status} (conf={score['confidence']}, keywords={score['matching_keywords']})")
            else:
                print(f"  Clean baseline: {score.get('false_positive_count', '?')} false positives")
            
            time.sleep(1.5)  # rate limit buffer
            
        except Exception as e:
            print(f"  ERROR: {e}")
            results.append({"name": name, "defect": defect, "score": {}, "error": str(e)})
    
    # Print results table
    print_results_table(results)
    
    # Save full results
    results_path = os.path.join(output_dir, "eval_results.json")
    with open(results_path, 'w') as f:
        json.dump(results, f, indent=2, default=str)
    print(f"\nFull results: {results_path}")


def run_blocked_only_critique(spaced_path: str, api_key: str) -> str:
    """Send just the blocked/spaced view for critique."""
    import base64
    import urllib.request
    
    with open(spaced_path, 'rb') as f:
        img_b64 = base64.b64encode(f.read()).decode('utf-8')
    
    payload = {
        "model": "claude-sonnet-4-20250514",
        "max_tokens": 2000,
        "system": "You are an expert UI designer reviewing a structural map of a mobile app. "
                  "Each element is color-coded by type. Red dimension lines show spacing in pixels. "
                  "Identify every design problem you find. Return JSON with a 'problems' array.",
        "messages": [{
            "role": "user",
            "content": [
                {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": img_b64}},
                {"type": "text", "text": 
                 "Review this structural map for design problems. Check:\n"
                 "- Spacing consistency between sibling elements\n"
                 "- Alignment of elements that should share edges\n"
                 "- Visual hierarchy (headings should be larger than body text)\n"
                 "- Orphaned/disconnected elements\n"
                 "- Grouping (related elements should be close together)\n"
                 "- Consistency of repeated elements (same type should have same size)\n"
                 "- Touch target sizes (interactive elements should be ≥44px)\n"
                 "- Visual balance\n\n"
                 "Return JSON: {\"problems\": [{\"category\": \"...\", \"description\": \"...\", "
                 "\"severity\": \"high|medium|low\"}]}"}
            ]
        }]
    }
    
    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=data,
        headers={
            "Content-Type": "application/json",
            "anthropic-version": "2023-06-01",
            "x-api-key": api_key,
        },
        method="POST"
    )
    
    with urllib.request.urlopen(req, timeout=120) as response:
        result = json.loads(response.read().decode('utf-8'))
        return result["content"][0]["text"]


if __name__ == "__main__":
    manifest = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/experiment3/variants/manifest.json"
    run_evaluation(manifest)
