"""
Experiment 3: Adversarial Design Degradation
=============================================
Takes a known-good design (element map + screenshot) and systematically 
introduces controlled defects. Each degraded variant has exactly one 
known defect, creating ground truth for evaluation testing.

Defect categories:
1. ALIGNMENT_BREAK     - Shift one element off the grid
2. SPACING_INCONSISTENCY - Change one gap to break rhythm
3. HIERARCHY_INVERSION  - Swap size/weight of primary and secondary text
4. ORPHAN_ELEMENT       - Move an element far from its group
5. GROUPING_VIOLATION   - Break proximity relationship between related elements
6. STYLE_INCONSISTENCY  - Change one element's visual style vs its siblings
7. BALANCE_ISSUE        - Shift content to create lopsided layout
8. TOUCH_TARGET         - Shrink an interactive element below 44px
"""

import json
import copy
import os
from dataclasses import dataclass
from typing import Callable
from PIL import Image, ImageDraw, ImageFont


@dataclass
class Defect:
    category: str
    description: str
    element_indices: list[int]    # which elements were modified
    original_values: dict         # what they were before
    new_values: dict              # what they are now
    severity: str = "medium"      # expected severity: high/medium/low
    

@dataclass  
class DegradedVariant:
    name: str
    element_map: dict
    defect: Defect
    

def load_element_map(path: str) -> dict:
    with open(path) as f:
        return json.load(f)


def deep_copy_map(element_map: dict) -> dict:
    return json.loads(json.dumps(element_map))


# ═══════════════════════════════════════════════════════════
# DEFECT GENERATORS
# ═══════════════════════════════════════════════════════════

def alignment_break(element_map: dict, target_label_substr: str = None, 
                    shift_px: int = 11) -> DegradedVariant:
    """
    Shift one element horizontally off the alignment grid.
    Targets vertically-stacked siblings that share a left edge.
    """
    emap = deep_copy_map(element_map)
    elements = emap["elements"]
    
    target_idx = None
    original_x = None
    
    if target_label_substr:
        for i, el in enumerate(elements):
            if target_label_substr.lower() in el.get("label", "").lower():
                target_idx = i
                break
    
    if target_idx is None:
        # Find vertically-stacked siblings that share a left edge (x position)
        by_parent = {}
        for i, el in enumerate(elements):
            p = el.get("parent")
            if p is not None:
                by_parent.setdefault(p, []).append(i)
        
        best_group = None
        for parent_idx, children in by_parent.items():
            if len(children) < 3:
                continue
            child_els = [(i, elements[i]) for i in children]
            
            # Check if they're vertically stacked (different y, similar x)
            xs = [e["x"] for _, e in child_els]
            ys = [e["y"] for _, e in child_els]
            
            x_spread = max(xs) - min(xs)
            y_spread = max(ys) - min(ys)
            
            # Vertically stacked: large y spread, small x spread
            if y_spread > 30 and x_spread < 15:
                child_els.sort(key=lambda c: c[1]["y"])
                best_group = child_els
                break
        
        if best_group and len(best_group) >= 3:
            # Pick the middle child
            target_idx = best_group[len(best_group) // 2][0]
        else:
            # Fallback: find any element that's part of a vertical list
            for i, el in enumerate(elements):
                if el.get("type") in ("text_body", "text_label") and el.get("parent") is not None:
                    target_idx = i
                    break
    
    if target_idx is None:
        target_idx = len(elements) // 3
    
    original_x = elements[target_idx]["x"]
    elements[target_idx]["x"] = original_x + shift_px
    
    defect = Defect(
        category="alignment_break",
        description=f"Element '{elements[target_idx].get('label', '?')}' shifted {shift_px}px right "
                    f"from x={original_x} to x={original_x + shift_px}, breaking left-edge alignment "
                    f"with its vertically-stacked siblings.",
        element_indices=[target_idx],
        original_values={"x": original_x},
        new_values={"x": original_x + shift_px},
        severity="medium"
    )
    
    return DegradedVariant(name="alignment_break", element_map=emap, defect=defect)


def spacing_inconsistency(element_map: dict, target_parent_label: str = None,
                           gap_increase_px: int = 30) -> DegradedVariant:
    """
    Change the gap between two sibling elements, breaking the spacing rhythm.
    Detects whether siblings are vertical or horizontal and adjusts accordingly.
    """
    emap = deep_copy_map(element_map)
    elements = emap["elements"]
    
    # Find sibling groups
    by_parent = {}
    for i, el in enumerate(elements):
        p = el.get("parent")
        if p is not None:
            by_parent.setdefault(p, []).append(i)
    
    # Find a group with 3+ siblings
    target_group = None
    for parent_idx, children in by_parent.items():
        if len(children) < 3:
            continue
        if target_parent_label:
            parent = elements[parent_idx]
            if target_parent_label.lower() not in parent.get("label", "").lower():
                continue
        target_group = children
        break
    
    if not target_group or len(target_group) < 3:
        # Fallback: find top-level elements of the same type
        type_groups = {}
        for i, el in enumerate(elements):
            if el.get("depth", 0) == 0:
                type_groups.setdefault(el.get("type"), []).append(i)
        for t, indices in type_groups.items():
            if len(indices) >= 3:
                target_group = indices
                break
    
    if not target_group or len(target_group) < 3:
        return DegradedVariant(
            name="spacing_inconsistency",
            element_map=emap,
            defect=Defect(category="spacing_inconsistency",
                         description="No suitable sibling group found.",
                         element_indices=[], original_values={}, new_values={},
                         severity="none")
        )
    
    # Determine orientation: vertical or horizontal
    child_els = [(i, elements[i]) for i in target_group]
    xs = [e["x"] for _, e in child_els]
    ys = [e["y"] for _, e in child_els]
    x_spread = max(xs) - min(xs)
    y_spread = max(ys) - min(ys)
    
    is_vertical = y_spread > x_spread
    
    if is_vertical:
        # Sort by y, find gaps, increase one
        child_els.sort(key=lambda c: c[1]["y"])
        
        # Find the gap between elements 1 and 2 (or 0 and 1 if only 3)
        pair_idx = min(2, len(child_els) - 1)
        prev_i, prev_el = child_els[pair_idx - 1]
        curr_i, curr_el = child_els[pair_idx]
        
        current_gap = curr_el["y"] - (prev_el["y"] + prev_el["h"])
        
        if current_gap < 0:
            # Elements overlap vertically — pick a different pair
            for p in range(1, len(child_els)):
                prev_i, prev_el = child_els[p - 1]
                curr_i, curr_el = child_els[p]
                current_gap = curr_el["y"] - (prev_el["y"] + prev_el["h"])
                if current_gap >= 0:
                    pair_idx = p
                    break
        
        if current_gap < 0:
            current_gap = 0  # force non-negative
        
        new_gap = current_gap + gap_increase_px
        shift = new_gap - current_gap  # always positive
        
        original_y = curr_el["y"]
        elements[curr_i]["y"] = original_y + shift
        
        # Shift subsequent siblings down
        for k in range(pair_idx + 1, len(child_els)):
            idx = child_els[k][0]
            elements[idx]["y"] += shift
        
        defect = Defect(
            category="spacing_inconsistency",
            description=f"Vertical gap before '{curr_el.get('label', '?')}' increased from "
                        f"{current_gap}px to {new_gap}px (+{gap_increase_px}px), "
                        f"breaking the uniform vertical spacing rhythm.",
            element_indices=[curr_i],
            original_values={"y": original_y, "gap": current_gap},
            new_values={"y": original_y + shift, "gap": new_gap},
            severity="medium"
        )
    else:
        # Horizontal: sort by x, increase x-gap between two elements
        child_els.sort(key=lambda c: c[1]["x"])
        
        pair_idx = min(2, len(child_els) - 1)
        prev_i, prev_el = child_els[pair_idx - 1]
        curr_i, curr_el = child_els[pair_idx]
        
        current_gap = curr_el["x"] - (prev_el["x"] + prev_el["w"])
        if current_gap < 0:
            current_gap = 0
        
        new_gap = current_gap + gap_increase_px
        shift = new_gap - current_gap
        
        original_x = curr_el["x"]
        elements[curr_i]["x"] = original_x + shift
        
        # Shift subsequent siblings right
        for k in range(pair_idx + 1, len(child_els)):
            idx = child_els[k][0]
            elements[idx]["x"] += shift
        
        defect = Defect(
            category="spacing_inconsistency",
            description=f"Horizontal gap before '{curr_el.get('label', '?')}' increased from "
                        f"{current_gap}px to {new_gap}px (+{gap_increase_px}px), "
                        f"breaking the uniform horizontal spacing rhythm.",
            element_indices=[curr_i],
            original_values={"x": original_x, "gap": current_gap},
            new_values={"x": original_x + shift, "gap": new_gap},
            severity="medium"
        )
    
    return DegradedVariant(name="spacing_inconsistency", element_map=emap, defect=defect)


def hierarchy_inversion(element_map: dict) -> DegradedVariant:
    """
    Swap the types/sizes of a heading and its body text, inverting visual hierarchy.
    """
    emap = deep_copy_map(element_map)
    elements = emap["elements"]
    
    # Find a heading followed by body text with the same parent
    heading_idx = None
    body_idx = None
    
    for i, el in enumerate(elements):
        if el.get("type") in ("text_heading", "text_body"):
            parent = el.get("parent")
            if parent is not None:
                # Look for a sibling with the other type
                for j, other in enumerate(elements):
                    if j != i and other.get("parent") == parent:
                        types = {el["type"], other["type"]}
                        if types == {"text_heading", "text_body"}:
                            if el["type"] == "text_heading":
                                heading_idx, body_idx = i, j
                            else:
                                heading_idx, body_idx = j, i
                            break
            if heading_idx is not None:
                break
    
    if heading_idx is None:
        # Fallback: find any heading and nearest body text
        for i, el in enumerate(elements):
            if el.get("type") == "text_heading":
                heading_idx = i
                break
        for i, el in enumerate(elements):
            if el.get("type") == "text_body":
                body_idx = i
                break
    
    if heading_idx is not None and body_idx is not None:
        h_el = elements[heading_idx]
        b_el = elements[body_idx]
        
        # Swap heights (simulating font size swap)
        orig_h_h = h_el["h"]
        orig_b_h = b_el["h"]
        
        # Make heading smaller than body
        h_el["h"] = max(12, orig_h_h - 8)
        b_el["h"] = orig_b_h + 6
        
        # Swap types
        h_el["type"] = "text_label"  # demote heading to label
        b_el["type"] = "text_heading"  # promote body to heading
        
        defect = Defect(
            category="hierarchy_inversion",
            description=f"'{h_el.get('label', '?')}' demoted to label size ({h_el['h']}px) while "
                        f"'{b_el.get('label', '?')}' promoted to heading size ({b_el['h']}px). "
                        f"Primary content should be visually dominant.",
            element_indices=[heading_idx, body_idx],
            original_values={"heading_h": orig_h_h, "body_h": orig_b_h},
            new_values={"heading_h": h_el["h"], "body_h": b_el["h"]},
            severity="high"
        )
    else:
        defect = Defect(
            category="hierarchy_inversion",
            description="Could not find heading/body pair to invert.",
            element_indices=[], original_values={}, new_values={},
            severity="none"
        )
    
    return DegradedVariant(name="hierarchy_inversion", element_map=emap, defect=defect)


def orphan_element(element_map: dict) -> DegradedVariant:
    """
    Detach an element from its group by moving it far from its siblings.
    """
    emap = deep_copy_map(element_map)
    elements = emap["elements"]
    img_h = emap["image_height"]
    
    # Find a button or interactive element that's inside a card/container
    target_idx = None
    for i, el in enumerate(elements):
        if el.get("type") == "button" and el.get("parent") is not None:
            target_idx = i
            break
    
    if target_idx is None:
        # Any nested element
        for i, el in enumerate(elements):
            if el.get("parent") is not None and el.get("type") not in ("divider",):
                target_idx = i
                break
    
    if target_idx is not None:
        el = elements[target_idx]
        original_x = el["x"]
        original_y = el["y"]
        original_parent = el["parent"]
        
        # Move to an empty area of the screen
        # Find the largest vertical gap
        all_ys = sorted(set(e["y"] for e in elements) | set(e["y"] + e["h"] for e in elements))
        max_gap = 0
        gap_y = img_h * 2 // 3
        for i in range(len(all_ys) - 1):
            gap = all_ys[i + 1] - all_ys[i]
            if gap > max_gap:
                max_gap = gap
                gap_y = all_ys[i] + gap // 2
        
        # Center horizontally, place in the gap
        el["x"] = (emap["image_width"] - el["w"]) // 2
        el["y"] = gap_y - el["h"] // 2
        el["parent"] = None  # detach from parent
        el["depth"] = 0
        
        defect = Defect(
            category="orphan_element",
            description=f"'{el.get('label', '?')}' moved from ({original_x},{original_y}) to "
                        f"({el['x']},{el['y']}), detached from parent container. "
                        f"Element is now isolated with no visual relationship to other content.",
            element_indices=[target_idx],
            original_values={"x": original_x, "y": original_y, "parent": original_parent},
            new_values={"x": el["x"], "y": el["y"], "parent": None},
            severity="high"
        )
    else:
        defect = Defect(
            category="orphan_element",
            description="No suitable element found to orphan.",
            element_indices=[], original_values={}, new_values={},
            severity="none"
        )
    
    return DegradedVariant(name="orphan_element", element_map=emap, defect=defect)


def grouping_violation(element_map: dict) -> DegradedVariant:
    """
    Insert excessive space between two elements that should be grouped,
    breaking the proximity-based grouping.
    """
    emap = deep_copy_map(element_map)
    elements = emap["elements"]
    
    # Find a label + its associated content (e.g., product name + price)
    target_idx = None
    for i, el in enumerate(elements):
        if el.get("type") in ("text_body", "text_label") and el.get("parent") is not None:
            # Find the next sibling
            parent = el["parent"]
            siblings = [(j, elements[j]) for j in range(len(elements)) 
                       if elements[j].get("parent") == parent and j != i]
            # Find closest sibling below
            below = [(j, e) for j, e in siblings if e["y"] > el["y"]]
            if below:
                below.sort(key=lambda x: x[1]["y"])
                target_idx = below[0][0]
                label_idx = i
                break
    
    if target_idx is not None:
        el = elements[target_idx]
        label_el = elements[label_idx]
        
        original_y = el["y"]
        current_gap = el["y"] - (label_el["y"] + label_el["h"])
        
        # Insert 40px extra gap — enough to break grouping
        insertion = 40
        el["y"] += insertion
        
        # Shift everything below this element in the same parent
        for j, other in enumerate(elements):
            if j != target_idx and other.get("parent") == el.get("parent"):
                if other["y"] > original_y:
                    other["y"] += insertion
        
        defect = Defect(
            category="grouping_violation",
            description=f"Gap between '{label_el.get('label', '?')}' and '{el.get('label', '?')}' "
                        f"increased from {current_gap}px to {current_gap + insertion}px, "
                        f"breaking the visual grouping. These related elements now appear disconnected.",
            element_indices=[label_idx, target_idx],
            original_values={"gap": current_gap, "y": original_y},
            new_values={"gap": current_gap + insertion, "y": original_y + insertion},
            severity="high"
        )
    else:
        defect = Defect(
            category="grouping_violation",
            description="No suitable label/content pair found.",
            element_indices=[], original_values={}, new_values={},
            severity="none"
        )
    
    return DegradedVariant(name="grouping_violation", element_map=emap, defect=defect)


def style_inconsistency(element_map: dict) -> DegradedVariant:
    """
    Change one element's type/size among a group of identical siblings.
    E.g., make one button in a row of buttons a different size.
    """
    emap = deep_copy_map(element_map)
    elements = emap["elements"]
    
    # Find repeated elements of the same type with same parent
    by_type_parent = {}
    for i, el in enumerate(elements):
        key = (el.get("type"), el.get("parent"))
        by_type_parent.setdefault(key, []).append(i)
    
    # Find a group of 3+ identical elements
    target_group = None
    for key, indices in by_type_parent.items():
        if len(indices) >= 3 and key[0] not in ("divider", "text_label"):
            target_group = indices
            break
    
    # Fallback: find buttons
    if not target_group:
        buttons = [i for i, el in enumerate(elements) if el.get("type") == "button"]
        if len(buttons) >= 2:
            target_group = buttons
    
    if target_group and len(target_group) >= 2:
        # Pick one element to make inconsistent
        victim_idx = target_group[len(target_group) // 2]
        el = elements[victim_idx]
        
        original_h = el["h"]
        original_w = el["w"]
        
        # Make it visibly different — 60% height, different width
        el["h"] = int(original_h * 0.6)
        el["w"] = int(original_w * 0.75)
        # Re-center
        el["x"] += (original_w - el["w"]) // 2
        el["y"] += (original_h - el["h"]) // 2
        
        siblings = [elements[i] for i in target_group if i != victim_idx]
        
        defect = Defect(
            category="style_inconsistency",
            description=f"'{el.get('label', '?')}' resized to {el['w']}×{el['h']} while "
                        f"its {len(siblings)} siblings are {original_w}×{original_h}. "
                        f"Identical elements should have consistent dimensions.",
            element_indices=[victim_idx],
            original_values={"w": original_w, "h": original_h},
            new_values={"w": el["w"], "h": el["h"]},
            severity="medium"
        )
    else:
        defect = Defect(
            category="style_inconsistency",
            description="No suitable group found for inconsistency.",
            element_indices=[], original_values={}, new_values={},
            severity="none"
        )
    
    return DegradedVariant(name="style_inconsistency", element_map=emap, defect=defect)


def touch_target_violation(element_map: dict) -> DegradedVariant:
    """
    Shrink an interactive element below the 44×44px minimum touch target.
    """
    emap = deep_copy_map(element_map)
    elements = emap["elements"]
    
    # Find an icon or small button
    target_idx = None
    for i, el in enumerate(elements):
        if el.get("type") in ("icon", "button", "chip", "tab", "toggle"):
            if el["w"] >= 28 and el["h"] >= 28:
                target_idx = i
                break
    
    if target_idx is not None:
        el = elements[target_idx]
        original_w = el["w"]
        original_h = el["h"]
        
        # Shrink to 24×24
        new_size = 24
        el["x"] += (original_w - new_size) // 2
        el["y"] += (original_h - new_size) // 2
        el["w"] = new_size
        el["h"] = new_size
        
        defect = Defect(
            category="touch_target",
            description=f"'{el.get('label', '?')}' shrunk from {original_w}×{original_h} to "
                        f"{new_size}×{new_size}. Interactive elements need ≥44×44px touch targets "
                        f"(or ≥48×48dp per Material Design guidelines).",
            element_indices=[target_idx],
            original_values={"w": original_w, "h": original_h},
            new_values={"w": new_size, "h": new_size},
            severity="medium"
        )
    else:
        defect = Defect(
            category="touch_target",
            description="No suitable interactive element found.",
            element_indices=[], original_values={}, new_values={},
            severity="none"
        )
    
    return DegradedVariant(name="touch_target", element_map=emap, defect=defect)


def balance_issue(element_map: dict) -> DegradedVariant:
    """
    Shift a major content block to one side, creating visual imbalance.
    """
    emap = deep_copy_map(element_map)
    elements = emap["elements"]
    img_w = emap["image_width"]
    
    # Find a centered or balanced element group (cards in a grid)
    target_indices = []
    for i, el in enumerate(elements):
        if el.get("type") in ("card", "container") and el.get("depth", 0) == 0:
            target_indices.append(i)
    
    if not target_indices:
        # Find any top-level elements in the middle of the screen
        for i, el in enumerate(elements):
            if el.get("depth", 0) == 0 and el["x"] > img_w * 0.1 and el["x"] < img_w * 0.5:
                target_indices.append(i)
    
    if target_indices:
        # Shift the first target and all its children far right
        victim_idx = target_indices[0]
        el = elements[victim_idx]
        shift = int(img_w * 0.25)
        
        original_x = el["x"]
        
        # Shift element and all descendants
        indices_to_shift = [victim_idx]
        for j, other in enumerate(elements):
            if other.get("parent") == victim_idx:
                indices_to_shift.append(j)
                # Also grandchildren
                for k, gc in enumerate(elements):
                    if gc.get("parent") == j:
                        indices_to_shift.append(k)
        
        for idx in indices_to_shift:
            elements[idx]["x"] += shift
        
        defect = Defect(
            category="balance_issue",
            description=f"'{el.get('label', '?')}' and its children shifted {shift}px right, "
                        f"creating visual imbalance. Content is now crowded to one side.",
            element_indices=indices_to_shift,
            original_values={"x": original_x},
            new_values={"x": original_x + shift},
            severity="medium"
        )
    else:
        defect = Defect(
            category="balance_issue",
            description="No suitable element found.",
            element_indices=[], original_values={}, new_values={},
            severity="none"
        )
    
    return DegradedVariant(name="balance_issue", element_map=emap, defect=defect)


# ═══════════════════════════════════════════════════════════
# GENERATOR: Produce all variants for a given element map
# ═══════════════════════════════════════════════════════════

ALL_DEFECT_GENERATORS = [
    ("alignment_break", alignment_break),
    ("spacing_inconsistency", spacing_inconsistency),
    ("hierarchy_inversion", hierarchy_inversion),
    ("orphan_element", orphan_element),
    ("grouping_violation", grouping_violation),
    ("style_inconsistency", style_inconsistency),
    ("touch_target", touch_target_violation),
    ("balance_issue", balance_issue),
]


def generate_all_variants(element_map_path: str, output_dir: str) -> list[dict]:
    """
    Generate all defect variants from a clean element map.
    Returns metadata for each variant.
    """
    os.makedirs(output_dir, exist_ok=True)
    
    element_map = load_element_map(element_map_path)
    
    # Import renderer from two_pass
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from two_pass import render_blocked_from_map, render_blocked_with_spacing
    
    results = []
    
    # First, render the clean baseline
    clean_blocked = os.path.join(output_dir, "clean_blocked.png")
    clean_spaced = os.path.join(output_dir, "clean_spaced.png")
    render_blocked_from_map(element_map, clean_blocked)
    render_blocked_with_spacing(element_map, clean_spaced)
    
    clean_map_path = os.path.join(output_dir, "clean_map.json")
    with open(clean_map_path, 'w') as f:
        json.dump(element_map, f, indent=2)
    
    results.append({
        "name": "clean",
        "defect": None,
        "blocked_view": clean_blocked,
        "spaced_view": clean_spaced,
        "element_map": clean_map_path,
    })
    
    print(f"Generated clean baseline")
    print(f"  Elements: {len(element_map['elements'])}")
    
    # Generate each defect variant
    for defect_name, generator_fn in ALL_DEFECT_GENERATORS:
        try:
            variant = generator_fn(element_map)
            
            if variant.defect.severity == "none":
                print(f"  SKIP {defect_name}: {variant.defect.description}")
                continue
            
            # Save element map
            map_path = os.path.join(output_dir, f"{defect_name}_map.json")
            with open(map_path, 'w') as f:
                json.dump(variant.element_map, f, indent=2)
            
            # Render blocked views
            blocked_path = os.path.join(output_dir, f"{defect_name}_blocked.png")
            spaced_path = os.path.join(output_dir, f"{defect_name}_spaced.png")
            render_blocked_from_map(variant.element_map, blocked_path)
            render_blocked_with_spacing(variant.element_map, spaced_path)
            
            # Save defect metadata
            defect_info = {
                "category": variant.defect.category,
                "description": variant.defect.description,
                "severity": variant.defect.severity,
                "element_indices": variant.defect.element_indices,
                "original_values": variant.defect.original_values,
                "new_values": variant.defect.new_values,
            }
            
            meta = {
                "name": defect_name,
                "defect": defect_info,
                "blocked_view": blocked_path,
                "spaced_view": spaced_path,
                "element_map": map_path,
            }
            results.append(meta)
            
            print(f"  ✓ {defect_name}: {variant.defect.description[:80]}...")
            
        except Exception as e:
            print(f"  ✗ {defect_name}: ERROR - {e}")
    
    # Save full manifest
    manifest_path = os.path.join(output_dir, "manifest.json")
    with open(manifest_path, 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\nGenerated {len(results) - 1} defect variants + 1 clean baseline")
    print(f"Manifest: {manifest_path}")
    
    return results


def render_comparison_grid(output_dir: str) -> str:
    """Create a visual grid showing clean vs all defect variants."""
    manifest_path = os.path.join(output_dir, "manifest.json")
    with open(manifest_path) as f:
        manifest = json.load(f)
    
    # Load all spaced views
    images = []
    labels = []
    for entry in manifest:
        img = Image.open(entry["spaced_view"])
        images.append(img)
        name = entry["name"]
        if entry["defect"]:
            name += f" ({entry['defect']['severity']})"
        labels.append(name.upper())
    
    if not images:
        return ""
    
    # Create grid: 3 columns
    cols = 3
    rows = (len(images) + cols - 1) // cols
    
    thumb_w = images[0].width
    thumb_h = images[0].height
    padding = 10
    label_h = 25
    
    grid_w = cols * thumb_w + (cols + 1) * padding
    grid_h = rows * (thumb_h + label_h) + (rows + 1) * padding
    
    grid = Image.new('RGB', (grid_w, grid_h), (255, 255, 255))
    draw = ImageDraw.Draw(grid)
    
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 11)
    except:
        font = ImageFont.load_default()
    
    for i, (img, label) in enumerate(zip(images, labels)):
        col = i % cols
        row = i // cols
        
        x = padding + col * (thumb_w + padding)
        y = padding + row * (thumb_h + label_h + padding)
        
        # Label
        color = (0, 128, 0) if i == 0 else (200, 0, 0)
        draw.text((x, y), label, fill=color, font=font)
        
        # Image
        grid.paste(img, (x, y + label_h))
        
        # Border
        outline = (0, 180, 0) if i == 0 else (200, 200, 200)
        draw.rectangle([x-1, y + label_h - 1, x + thumb_w, y + label_h + thumb_h],
                       outline=outline, width=2 if i == 0 else 1)
    
    grid_path = os.path.join(output_dir, "comparison_grid.png")
    grid.save(grid_path)
    print(f"Comparison grid: {grid_path}")
    return grid_path


if __name__ == "__main__":
    import sys
    
    element_map_path = sys.argv[1] if len(sys.argv) > 1 else None
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "/home/claude/experiment3/variants"
    
    if not element_map_path:
        print("Usage: python adversarial.py <element_map.json> [output_dir]")
        sys.exit(1)
    
    generate_all_variants(element_map_path, output_dir)
    render_comparison_grid(output_dir)
