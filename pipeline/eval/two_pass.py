"""
Two-Pass Design Critique System
================================
Pass 1: Claude extracts structured element map from screenshot
Pass 2: Render blocked view from element map, send both views for critique

This file contains:
- The extraction prompt and response parser
- The blocked view renderer (takes element map JSON as input)
- The critique prompt for pass 2
- A runner that orchestrates both passes
- A manual mode that accepts a pre-generated element map JSON
"""

import base64
import json
import os
import urllib.request
import urllib.error
from dataclasses import dataclass
from PIL import Image, ImageDraw, ImageFont
from enum import Enum


API_URL = "https://api.anthropic.com/v1/messages"
MODEL = "claude-sonnet-4-20250514"


# ═══════════════════════════════════════════════════════════
# PASS 1: Element Extraction
# ═══════════════════════════════════════════════════════════

EXTRACTION_SYSTEM = """You are a UI element detection system. Your job is to identify every 
visible UI element in a mobile app screenshot and return structured bounding box data.

You must return ONLY valid JSON with no other text. No markdown fences, no explanation."""

EXTRACTION_PROMPT = """Analyze this mobile app screenshot and identify every visible UI element.

For each element, provide:
- type: one of [nav, container, card, button, text_heading, text_body, text_label, 
  image, icon, input, divider, toggle, badge, chip, tab]
- x, y: top-left corner position in pixels (estimate from the image dimensions)
- w, h: width and height in pixels
- label: brief description of the content (e.g. "Settings title", "Search input", "Product card")
- depth: nesting level (0 = top-level page element, 1 = inside a container, 2 = inside a card, etc.)
- parent: index of parent element (null if top-level), using 0-based indexing

Important rules:
- The image dimensions are provided. Estimate coordinates as accurately as possible.
- Include EVERY visible element: text labels, icons, buttons, images, cards, nav bars, inputs, dividers.
- Containers/cards should list their children. A product card contains an image, title text, price text, and a button.
- Navigation bars (top status bar, bottom tab bar) are top-level containers.
- Text elements should be typed as text_heading, text_body, or text_label based on visual weight.
- Small interactive elements (hearts, arrows, toggles) are icons.
- Estimate bounding boxes to cover the full visual extent of each element including padding.

Return format:
{
  "image_width": <int>,
  "image_height": <int>,
  "elements": [
    {
      "type": "...",
      "x": <int>, "y": <int>, "w": <int>, "h": <int>,
      "label": "...",
      "depth": <int>,
      "parent": <int or null>
    }
  ]
}"""


def extract_elements_via_api(image_path: str) -> dict:
    """Pass 1: Send screenshot to Claude, get element map back."""
    img = Image.open(image_path)
    width, height = img.size
    
    with open(image_path, 'rb') as f:
        img_b64 = base64.b64encode(f.read()).decode('utf-8')
    
    prompt = f"Image dimensions: {width}×{height} pixels.\n\n{EXTRACTION_PROMPT}"
    
    payload = {
        "model": MODEL,
        "max_tokens": 4096,
        "system": EXTRACTION_SYSTEM,
        "messages": [{
            "role": "user",
            "content": [
                {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": img_b64}},
                {"type": "text", "text": prompt}
            ]
        }]
    }
    
    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(API_URL, data=data, headers={
        "Content-Type": "application/json",
        "anthropic-version": "2023-06-01",
        "x-api-key": os.environ.get("ANTHROPIC_API_KEY", ""),
    }, method="POST")
    
    with urllib.request.urlopen(req, timeout=120) as response:
        result = json.loads(response.read().decode('utf-8'))
        text = result["content"][0]["text"]
    
    return parse_element_map(text)


def parse_element_map(text: str) -> dict:
    """Parse Claude's JSON response into an element map."""
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[1] if "\n" in cleaned else cleaned[3:]
    if cleaned.startswith("json"):
        cleaned = cleaned[4:]
    if cleaned.endswith("```"):
        cleaned = cleaned[:-3]
    cleaned = cleaned.strip()
    
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}") + 1
        if start >= 0 and end > start:
            return json.loads(text[start:end])
        raise ValueError(f"Could not parse element map from response")


# ═══════════════════════════════════════════════════════════
# RENDERING: Element Map → Blocked View
# ═══════════════════════════════════════════════════════════

# Type → color mapping (RGB)
TYPE_COLORS = {
    # Structural
    "nav":           (171, 71, 188),    # Purple
    "container":     (176, 210, 232),   # Light blue
    "card":          (176, 210, 232),   # Light blue
    
    # Interactive
    "button":        (66, 133, 244),    # Blue
    "input":         (251, 188, 4),     # Yellow/amber
    "toggle":        (251, 188, 4),     # Yellow/amber
    "chip":          (100, 160, 233),   # Light blue
    "tab":           (100, 160, 233),   # Light blue
    
    # Content
    "text_heading":  (120, 120, 120),   # Dark gray
    "text_body":     (170, 170, 170),   # Medium gray
    "text_label":    (190, 190, 190),   # Light gray
    "image":         (52, 168, 83),     # Green
    "icon":          (234, 67, 53),     # Red
    "badge":         (234, 67, 53),     # Red
    "divider":       (220, 220, 220),   # Very light gray
}

# Simplified type labels for the blocked view
TYPE_LABELS = {
    "nav": "NAV",
    "container": "CONTAINER",
    "card": "CARD",
    "button": "BUTTON",
    "input": "INPUT",
    "toggle": "TOGGLE",
    "chip": "CHIP",
    "tab": "TAB",
    "text_heading": "H",
    "text_body": "P",
    "text_label": "LABEL",
    "image": "IMAGE",
    "icon": "ICON",
    "badge": "BADGE",
    "divider": "—",
}


def get_font(size):
    try:
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", size)
    except:
        return ImageFont.load_default()


def render_blocked_from_map(element_map: dict, output_path: str,
                             bg_color=(245, 245, 245)) -> str:
    """Render a blocked view from a Claude-extracted element map."""
    w = element_map["image_width"]
    h = element_map["image_height"]
    elements = element_map["elements"]
    
    img = Image.new('RGB', (w, h), bg_color)
    draw = ImageDraw.Draw(img)
    font = get_font(10)
    font_small = get_font(8)
    
    # Sort by depth (draw deeper elements on top) then by area descending within depth
    max_depth = max((e.get("depth", 0) for e in elements), default=0)
    
    for depth in range(max_depth + 1):
        layer = [e for e in elements if e.get("depth", 0) == depth]
        layer.sort(key=lambda e: e["w"] * e["h"], reverse=True)
        
        for el in layer:
            etype = el.get("type", "unknown")
            x, y, ew, eh = el["x"], el["y"], el["w"], el["h"]
            
            color = TYPE_COLORS.get(etype, (200, 200, 200))
            
            # Slightly darken nested elements for visual depth
            if depth > 0:
                factor = max(0.8, 1.0 - depth * 0.07)
                color = tuple(int(c * factor) for c in color)
            
            # Draw element
            radius = min(6, ew // 8, eh // 8)
            outline_color = (60, 60, 60) if depth == 0 else (100, 100, 100)
            outline_width = 2 if etype in ("card", "container", "nav") else 1
            
            draw.rounded_rectangle(
                [x, y, x + ew, y + eh],
                radius=radius, fill=color,
                outline=outline_color, width=outline_width
            )
            
            # Label
            label = TYPE_LABELS.get(etype, etype.upper())
            if ew > 30 and eh > 12:
                use_font = font if ew > 50 and eh > 18 else font_small
                bb = draw.textbbox((0, 0), label, font=use_font)
                tw, th = bb[2] - bb[0], bb[3] - bb[1]
                
                if tw < ew - 4 and th < eh - 2:
                    tx = x + (ew - tw) // 2
                    ty = y + (eh - th) // 2
                    bri = (color[0]*299 + color[1]*587 + color[2]*114) / 1000
                    tc = (20, 20, 20) if bri > 128 else (240, 240, 240)
                    draw.text((tx, ty), label, fill=tc, font=use_font)
    
    img.save(output_path)
    return output_path


def render_blocked_with_spacing(element_map: dict, output_path: str,
                                 bg_color=(245, 245, 245)) -> str:
    """Blocked view with spacing annotations between sibling elements."""
    render_blocked_from_map(element_map, output_path, bg_color)
    
    img = Image.open(output_path)
    draw = ImageDraw.Draw(img)
    font = get_font(9)
    
    elements = element_map["elements"]
    
    # Group elements by parent
    by_parent = {}
    for i, el in enumerate(elements):
        parent = el.get("parent")
        by_parent.setdefault(parent, []).append(el)
    
    # Annotate gaps between siblings
    line_color = (200, 40, 40)
    
    for parent_idx, siblings in by_parent.items():
        # Sort siblings by y position
        sorted_sibs = sorted(siblings, key=lambda e: e["y"])
        
        for i in range(len(sorted_sibs) - 1):
            curr = sorted_sibs[i]
            nxt = sorted_sibs[i + 1]
            
            # Check if they're roughly in the same column
            cx1, cx2 = curr["x"], curr["x"] + curr["w"]
            nx1, nx2 = nxt["x"], nxt["x"] + nxt["w"]
            x_overlap = min(cx2, nx2) - max(cx1, nx1)
            
            if x_overlap > min(curr["w"], nxt["w"]) * 0.2:
                gap = nxt["y"] - (curr["y"] + curr["h"])
                if 2 < gap < 200:
                    mid_x = max(cx1, nx1) + x_overlap // 2
                    top_y = curr["y"] + curr["h"]
                    bot_y = nxt["y"]
                    
                    # Dimension line
                    draw.line([(mid_x, top_y + 1), (mid_x, bot_y - 1)], fill=line_color, width=1)
                    draw.line([(mid_x - 3, top_y + 1), (mid_x + 3, top_y + 1)], fill=line_color, width=1)
                    draw.line([(mid_x - 3, bot_y - 1), (mid_x + 3, bot_y - 1)], fill=line_color, width=1)
                    draw.text((mid_x + 6, (top_y + bot_y) // 2 - 5),
                             f"{gap}px", fill=line_color, font=font)
            
            # Also check horizontal gaps for side-by-side elements
            if abs(curr["y"] - nxt["y"]) < max(curr["h"], nxt["h"]) * 0.5:
                # They're on the same row
                if nxt["x"] > curr["x"] + curr["w"]:
                    h_gap = nxt["x"] - (curr["x"] + curr["w"])
                    if 2 < h_gap < 200:
                        mid_y = max(curr["y"], nxt["y"]) + min(curr["h"], nxt["h"]) // 2
                        left_x = curr["x"] + curr["w"]
                        right_x = nxt["x"]
                        
                        draw.line([(left_x + 1, mid_y), (right_x - 1, mid_y)], fill=line_color, width=1)
                        draw.line([(left_x + 1, mid_y - 3), (left_x + 1, mid_y + 3)], fill=line_color, width=1)
                        draw.line([(right_x - 1, mid_y - 3), (right_x - 1, mid_y + 3)], fill=line_color, width=1)
                        draw.text((left_x + h_gap // 2 - 8, mid_y + 5),
                                 f"{h_gap}px", fill=line_color, font=font)
    
    img.save(output_path)
    return output_path


# ═══════════════════════════════════════════════════════════
# PASS 2: Design Critique
# ═══════════════════════════════════════════════════════════

CRITIQUE_SYSTEM = """You are an expert UI/UX designer performing a design review.
Analyze the provided mobile app screenshot for design problems.

For each problem, provide:
1. CATEGORY: One of [spacing_inconsistency, alignment_break, contrast_failure, 
   hierarchy_inversion, orphan_element, inconsistency, grouping_violation, 
   balance_issue, touch_target, accessibility, other]
2. LOCATION: Where on screen (describe by element name or position)
3. SEVERITY: high / medium / low
4. DESCRIPTION: What's wrong and why it matters
5. SUGGESTION: Specific fix recommendation

Be specific and concrete. Reference actual measurements from the spacing annotations.
Focus on spatial relationships, consistency, hierarchy, contrast, and grouping.

Respond in JSON:
{
  "problems": [
    {
      "category": "...",
      "location": "...",
      "severity": "...",
      "description": "...",
      "suggestion": "..."
    }
  ],
  "strengths": ["list of things done well"],
  "overall_quality": "good | acceptable | needs_work | poor",
  "summary": "Brief assessment"
}"""

CRITIQUE_PROMPT_BOTH = """You have TWO views of the same mobile app screen:

1. ORIGINAL SCREENSHOT — the actual rendered design
2. STRUCTURAL MAP — a blocked view where every UI element is replaced with a 
   color-coded rectangle showing its type:
   
   Colors:
   - Purple = Navigation (NAV)
   - Light Blue = Containers/Cards (CARD, CONTAINER) 
   - Blue = Buttons (BUTTON)
   - Yellow = Inputs/Toggles (INPUT)
   - Dark Gray = Headings (H)
   - Medium Gray = Body text (P)
   - Light Gray = Labels (LABEL)
   - Green = Images (IMAGE)
   - Red = Icons (ICON)
   
   Red dimension lines show pixel spacing between sibling elements.

USE BOTH VIEWS:
- The structural map reveals spatial relationships, spacing patterns, and hierarchy
- The original reveals contrast, readability, color choices, and visual polish
- Cross-reference: if the structural map shows uneven spacing, verify in the original

Identify EVERY design problem you can find. Be thorough."""


def run_critique_both(image_path: str, blocked_path: str) -> str:
    """Pass 2: Send both views to Claude for critique."""
    with open(image_path, 'rb') as f:
        raw_b64 = base64.b64encode(f.read()).decode('utf-8')
    with open(blocked_path, 'rb') as f:
        blocked_b64 = base64.b64encode(f.read()).decode('utf-8')
    
    payload = {
        "model": MODEL,
        "max_tokens": 3000,
        "system": CRITIQUE_SYSTEM,
        "messages": [{
            "role": "user",
            "content": [
                {"type": "text", "text": "ORIGINAL SCREENSHOT:"},
                {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": raw_b64}},
                {"type": "text", "text": "STRUCTURAL MAP WITH SPACING:"},
                {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": blocked_b64}},
                {"type": "text", "text": CRITIQUE_PROMPT_BOTH},
            ]
        }]
    }
    
    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(API_URL, data=data, headers={
        "Content-Type": "application/json",
        "anthropic-version": "2023-06-01",
        "x-api-key": os.environ.get("ANTHROPIC_API_KEY", ""),
    }, method="POST")
    
    with urllib.request.urlopen(req, timeout=120) as response:
        result = json.loads(response.read().decode('utf-8'))
        return result["content"][0]["text"]


# ═══════════════════════════════════════════════════════════
# ORCHESTRATOR
# ═══════════════════════════════════════════════════════════

def run_two_pass(image_path: str, output_dir: str = "/home/claude/experiment1/output",
                 element_map_path: str = None):
    """
    Full two-pass pipeline.
    
    If element_map_path is provided, skip Pass 1 and use the pre-extracted map.
    This allows manual/offline extraction (e.g., pasting Claude's output).
    """
    os.makedirs(output_dir, exist_ok=True)
    base = os.path.splitext(os.path.basename(image_path))[0]
    
    # ── Pass 1: Extract elements ──
    if element_map_path:
        print(f"Loading pre-extracted element map: {element_map_path}")
        with open(element_map_path) as f:
            element_map = json.load(f)
    else:
        print("Pass 1: Extracting elements via Claude API...")
        element_map = extract_elements_via_api(image_path)
    
    n_elements = len(element_map.get("elements", []))
    print(f"  Found {n_elements} elements")
    
    # Count types
    type_counts = {}
    for el in element_map.get("elements", []):
        t = el.get("type", "unknown")
        type_counts[t] = type_counts.get(t, 0) + 1
    print(f"  Types: {type_counts}")
    
    # Save element map
    map_path = os.path.join(output_dir, f"{base}_element_map.json")
    with open(map_path, 'w') as f:
        json.dump(element_map, f, indent=2)
    
    # ── Render blocked views ──
    print("\nRendering blocked views...")
    
    blocked_path = os.path.join(output_dir, f"{base}_claude_blocked.png")
    render_blocked_from_map(element_map, blocked_path)
    print(f"  Blocked view: {blocked_path}")
    
    spaced_path = os.path.join(output_dir, f"{base}_claude_spaced.png")
    render_blocked_with_spacing(element_map, spaced_path)
    print(f"  With spacing: {spaced_path}")
    
    # ── Pass 2: Critique ──
    if os.environ.get("ANTHROPIC_API_KEY"):
        print("\nPass 2: Running design critique...")
        critique = run_critique_both(image_path, spaced_path)
        
        critique_path = os.path.join(output_dir, f"{base}_critique.json")
        with open(critique_path, 'w') as f:
            f.write(critique)
        print(f"  Critique saved: {critique_path}")
        
        # Parse and display
        try:
            parsed = parse_element_map(critique)  # reuse JSON parser
            print(f"\n  Overall: {parsed.get('overall_quality', '?')}")
            print(f"  Problems found: {len(parsed.get('problems', []))}")
            for p in parsed.get("problems", []):
                print(f"    [{p.get('severity', '?')}] [{p.get('category', '?')}] {p.get('description', '?')[:80]}")
        except:
            print("  (Could not parse critique as structured JSON)")
    else:
        print("\nSkipping Pass 2 (no ANTHROPIC_API_KEY set)")
        print(f"To run: export ANTHROPIC_API_KEY=sk-ant-... && python two_pass.py {image_path}")
    
    return {
        "element_map": map_path,
        "blocked_view": blocked_path,
        "spaced_view": spaced_path,
    }


if __name__ == "__main__":
    import sys
    
    image_path = sys.argv[1] if len(sys.argv) > 1 else None
    map_path = sys.argv[2] if len(sys.argv) > 2 else None
    
    if not image_path:
        print("Usage:")
        print("  python two_pass.py <screenshot>                    # Full pipeline (needs API key)")
        print("  python two_pass.py <screenshot> <element_map.json> # Use pre-extracted map")
        sys.exit(1)
    
    run_two_pass(image_path, element_map_path=map_path)
