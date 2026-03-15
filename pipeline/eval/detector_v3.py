"""
UI Element Detector v3 — Combined Approach
============================================
- Edge detection (v1's strength: finds element boundaries)
- Background subtraction (v2's strength: finds colored regions)
- Gradient-based text detection (new: specifically catches text blocks)
- v2's feature extraction + hierarchy + classification
"""

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional
import json


class ElementType(Enum):
    BUTTON = "button"
    TEXT = "text"
    IMAGE = "image"
    INPUT = "input"
    ICON = "icon"
    CONTAINER = "container"
    NAV = "nav"
    UNKNOWN = "unknown"


ELEMENT_COLORS = {
    ElementType.BUTTON:    (66, 133, 244),
    ElementType.TEXT:      (158, 158, 158),
    ElementType.IMAGE:     (52, 168, 83),
    ElementType.INPUT:     (251, 188, 4),
    ElementType.ICON:      (234, 67, 53),
    ElementType.CONTAINER: (176, 210, 232),
    ElementType.NAV:       (171, 71, 188),
    ElementType.UNKNOWN:   (200, 200, 200),
}


@dataclass
class DetectedElement:
    x: int
    y: int
    w: int
    h: int
    element_type: ElementType = ElementType.UNKNOWN
    confidence: float = 0.5
    depth: int = 0
    parent_idx: int = -1
    children: list = field(default_factory=list)
    source: str = ""  # which detection pass found this
    
    # Features
    mean_color: tuple = (0, 0, 0)
    color_variance: float = 0.0
    is_uniform: bool = False
    fill_ratio: float = 1.0  # how much of bbox is actually filled
    
    @property
    def area(self): return self.w * self.h
    @property
    def aspect_ratio(self): return self.w / max(self.h, 1)
    @property
    def center(self): return (self.x + self.w // 2, self.y + self.h // 2)
    
    def contains(self, other, margin=4):
        return (self.x - margin <= other.x and self.y - margin <= other.y and 
                self.x + self.w + margin >= other.x + other.w and 
                self.y + self.h + margin >= other.y + other.h and
                self.area > other.area * 1.2)
    
    def overlap_ratio(self, other):
        x1, y1 = max(self.x, other.x), max(self.y, other.y)
        x2, y2 = min(self.x + self.w, other.x + other.w), min(self.y + self.h, other.y + other.h)
        if x2 <= x1 or y2 <= y1: return 0.0
        inter = (x2 - x1) * (y2 - y1)
        return inter / max(min(self.area, other.area), 1)
    
    def to_dict(self):
        return {
            "x": int(self.x), "y": int(self.y), "w": int(self.w), "h": int(self.h),
            "type": self.element_type.value, "confidence": round(float(self.confidence), 2),
            "depth": int(self.depth), "source": self.source,
            "area": int(self.area), "aspect_ratio": round(float(self.aspect_ratio), 2),
            "is_uniform": bool(self.is_uniform),
            "mean_color": [int(c) for c in self.mean_color],
        }


class UIDetectorV3:
    def __init__(self, min_area=300, max_area_ratio=0.85, min_dim=8):
        self.min_area = min_area
        self.max_area_ratio = max_area_ratio
        self.min_dim = min_dim
    
    def detect(self, image_path: str) -> list[DetectedElement]:
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError(f"Could not load: {image_path}")
        
        img_h, img_w = img.shape[:2]
        img_area = img_h * img_w
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        smoothed = cv2.bilateralFilter(gray, 9, 75, 75)
        
        all_raw = []
        
        # ═══ PASS 1: Edge-based contour detection ═══
        # This is v1's approach — best for finding element boundaries
        for low, high in [(20, 80), (40, 120), (60, 160)]:
            edges = cv2.Canny(smoothed, low, high)
            kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
            edges = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)
            edges = cv2.dilate(edges, cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3)))
            
            contours, _ = cv2.findContours(edges, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
            for cnt in contours:
                x, y, w, h = cv2.boundingRect(cnt)
                if w * h < self.min_area or w * h > img_area * self.max_area_ratio:
                    continue
                if w < self.min_dim or h < self.min_dim:
                    continue
                all_raw.append(DetectedElement(x=int(x), y=int(y), w=int(w), h=int(h), source="edge"))
        
        # ═══ PASS 2: Background subtraction for colored regions ═══
        bg_color = self._detect_bg_color(img)
        for tol in [25, 45]:
            diff = np.sqrt(np.sum((img.astype(np.float32) - bg_color.astype(np.float32))**2, axis=2))
            mask = (diff > tol).astype(np.uint8) * 255
            mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, 
                                     cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5)))
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, 
                                     cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3)))
            
            n_labels, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
            for i in range(1, n_labels):
                x, y = int(stats[i, cv2.CC_STAT_LEFT]), int(stats[i, cv2.CC_STAT_TOP])
                w, h = int(stats[i, cv2.CC_STAT_WIDTH]), int(stats[i, cv2.CC_STAT_HEIGHT])
                px_area = int(stats[i, cv2.CC_STAT_AREA])
                if w * h < self.min_area or w * h > img_area * self.max_area_ratio:
                    continue
                if w < self.min_dim or h < self.min_dim:
                    continue
                fill = px_area / max(w * h, 1)
                if fill < 0.15:
                    continue
                el = DetectedElement(x=x, y=y, w=w, h=h, source="bg_sub")
                el.fill_ratio = fill
                all_raw.append(el)
        
        # ═══ PASS 3: Text detection via gradient density ═══
        grad_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        grad_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        grad = np.sqrt(grad_x**2 + grad_y**2).astype(np.uint8)
        _, grad_mask = cv2.threshold(grad, 25, 255, cv2.THRESH_BINARY)
        
        # Horizontal dilation to merge letters → words → lines
        grad_mask = cv2.dilate(grad_mask, 
                                cv2.getStructuringElement(cv2.MORPH_RECT, (10, 3)), iterations=2)
        # Light vertical close to merge tight line pairs
        grad_mask = cv2.morphologyEx(grad_mask, cv2.MORPH_CLOSE,
                                      cv2.getStructuringElement(cv2.MORPH_RECT, (2, 4)))
        
        contours_t, _ = cv2.findContours(grad_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for cnt in contours_t:
            x, y, w, h = cv2.boundingRect(cnt)
            if w * h < 200 or w < 12 or h < 6:
                continue
            if w * h > img_area * 0.4:
                continue
            all_raw.append(DetectedElement(x=int(x), y=int(y), w=int(w), h=int(h), source="text"))
        
        # ═══ PASS 4: Full-width sections (nav bars) ═══
        row_colors = img.mean(axis=1)
        row_diffs = np.sqrt(np.sum((row_colors - bg_color.astype(np.float32))**2, axis=1))
        is_fg = row_diffs > 20
        
        in_run, start = False, 0
        for y in range(img_h):
            if is_fg[y] and not in_run:
                start, in_run = y, True
            elif not is_fg[y] and in_run:
                if y - start > 30:
                    all_raw.append(DetectedElement(x=0, y=int(start), w=int(img_w), 
                                                    h=int(y - start), source="section"))
                in_run = False
        if in_run and img_h - start > 30:
            all_raw.append(DetectedElement(x=0, y=int(start), w=int(img_w), 
                                            h=int(img_h - start), source="section"))
        
        # ═══ Combine ═══
        deduped = self._deduplicate(all_raw)
        for el in deduped:
            self._extract_features(el, img)
        self._build_hierarchy(deduped)
        for el in deduped:
            self._classify(el, img, img_h, img_w, deduped)
        
        deduped.sort(key=lambda e: (e.y, e.x))
        return deduped
    
    def _detect_bg_color(self, img):
        h, w = img.shape[:2]
        samples = []
        for y in range(0, h, max(h // 20, 1)):
            samples.extend([img[y, 2], img[y, w-3]])
        for x in range(0, w, max(w // 20, 1)):
            samples.extend([img[2, x], img[h-3, x]])
        samples = np.array(samples, dtype=np.float32)
        # Simple: most common color among edge samples via median
        return np.median(samples, axis=0).astype(np.uint8)
    
    def _deduplicate(self, elements):
        if not elements: return []
        elements.sort(key=lambda e: e.area, reverse=True)
        kept = []
        for el in elements:
            is_dup = False
            for ex in kept:
                if (abs(el.x - ex.x) < 8 and abs(el.y - ex.y) < 8 and
                    abs(el.w - ex.w) < 12 and abs(el.h - ex.h) < 12):
                    is_dup = True; break
                if el.overlap_ratio(ex) > 0.7:
                    is_dup = True; break
            if not is_dup:
                kept.append(el)
        return kept
    
    def _extract_features(self, el, img):
        roi = img[el.y:el.y + el.h, el.x:el.x + el.w]
        if roi.size == 0: return
        mean_bgr = roi.mean(axis=(0, 1))
        el.mean_color = (int(mean_bgr[2]), int(mean_bgr[1]), int(mean_bgr[0]))
        el.color_variance = float(roi.std())
        el.is_uniform = el.color_variance < 25
    
    def _build_hierarchy(self, elements):
        by_area = sorted(range(len(elements)), key=lambda i: elements[i].area, reverse=True)
        for i in range(len(by_area)):
            el = elements[by_area[i]]
            best_parent, best_area = -1, float('inf')
            for j in range(len(by_area)):
                if by_area[j] == by_area[i]: continue
                parent = elements[by_area[j]]
                if parent.contains(el) and parent.area < best_area:
                    best_parent, best_area = by_area[j], parent.area
            if best_parent >= 0:
                el.parent_idx = best_parent
                elements[best_parent].children.append(by_area[i])
        for el in elements:
            depth, current = 0, el
            while current.parent_idx >= 0:
                depth += 1
                current = elements[current.parent_idx]
            el.depth = depth
    
    def _classify(self, el, img, img_h, img_w, all_elements):
        img_area = img_h * img_w
        rel_area = el.area / img_area
        ar = el.aspect_ratio
        has_children = len(el.children) > 0
        child_count = len(el.children)
        
        is_top = el.y < img_h * 0.12
        is_bottom = el.y + el.h > img_h * 0.88
        spans_width = el.w > img_w * 0.75
        
        is_dark = sum(el.mean_color) < 200
        is_saturated = max(el.mean_color) - min(el.mean_color) > 60
        
        # NAV
        if spans_width and (is_top or is_bottom) and el.h < img_h * 0.15:
            el.element_type = ElementType.NAV
            el.confidence = 0.85
            return
        
        # CONTAINER with children
        if child_count >= 2 and rel_area > 0.015:
            el.element_type = ElementType.CONTAINER
            el.confidence = 0.75
            return
        
        # IMAGE: high color variance, not text-shaped
        if el.color_variance > 40 and rel_area > 0.008 and not has_children and ar < 5:
            el.element_type = ElementType.IMAGE
            el.confidence = 0.7
            return
        
        # BUTTON: uniform fill, compact, dark or colorful
        if el.is_uniform and not has_children and 1.2 < ar < 12 and el.h < 70 and el.h > 15:
            if is_dark or is_saturated:
                el.element_type = ElementType.BUTTON
                el.confidence = 0.8
                return
        
        # INPUT: wide, shallow, light uniform
        if ar > 4 and el.h < 60 and el.h > 20 and el.is_uniform and not has_children:
            if not is_dark and el.w > img_w * 0.4:
                el.element_type = ElementType.INPUT
                el.confidence = 0.7
                return
        
        # ICON: small, squarish
        if el.area < 2500 and 0.4 < ar < 2.5 and not has_children:
            el.element_type = ElementType.ICON
            el.confidence = 0.6
            return
        
        # CONTAINER (single child)
        if child_count == 1 and rel_area > 0.02:
            el.element_type = ElementType.CONTAINER
            el.confidence = 0.5
            return
        
        # BUTTON: small uniform blocks (chips, tags)
        if el.is_uniform and not has_children and el.area < 5000 and el.h < 45:
            if is_dark or is_saturated:
                el.element_type = ElementType.BUTTON
                el.confidence = 0.5
                return
        
        # TEXT: came from text detection pass, or is a non-uniform leaf
        if el.source == "text" and not has_children:
            el.element_type = ElementType.TEXT
            el.confidence = 0.7
            return
        
        if not has_children and not el.is_uniform and ar > 1.0:
            el.element_type = ElementType.TEXT
            el.confidence = 0.5
            return
        
        el.element_type = ElementType.UNKNOWN
        el.confidence = 0.3


# ── Rendering ──

def get_font(size):
    try:
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", size)
    except: return ImageFont.load_default()


def render_blocked(original_path, elements, output_path, bg=(245, 245, 245)):
    orig = Image.open(original_path)
    w, h = orig.size
    out = Image.new('RGB', (w, h), bg)
    draw = ImageDraw.Draw(out)
    font = get_font(10)
    
    for depth in range(max((e.depth for e in elements), default=0) + 1):
        layer = sorted([e for e in elements if e.depth == depth], key=lambda e: e.area, reverse=True)
        for el in layer:
            color = ELEMENT_COLORS.get(el.element_type, ELEMENT_COLORS[ElementType.UNKNOWN])
            r = min(4, el.w // 8, el.h // 8)
            draw.rounded_rectangle([el.x, el.y, el.x + el.w, el.y + el.h],
                                    radius=r, fill=color, outline=(80, 80, 80), width=1)
            if el.w > 35 and el.h > 14:
                label = el.element_type.value.upper()
                bb = draw.textbbox((0, 0), label, font=font)
                tw, th = bb[2] - bb[0], bb[3] - bb[1]
                if tw < el.w - 4 and th < el.h - 2:
                    bri = (color[0] * 299 + color[1] * 587 + color[2] * 114) / 1000
                    tc = (20, 20, 20) if bri > 128 else (240, 240, 240)
                    draw.text((el.x + (el.w - tw)//2, el.y + (el.h - th)//2), label, fill=tc, font=font)
    out.save(output_path)


def render_blocked_with_spacing(original_path, elements, output_path, bg=(245, 245, 245)):
    render_blocked(original_path, elements, output_path, bg)
    img = Image.open(output_path)
    draw = ImageDraw.Draw(img)
    font = get_font(9)
    
    for depth in range(max((e.depth for e in elements), default=0) + 1):
        layer = sorted([e for e in elements if e.depth == depth], key=lambda e: e.y)
        for i in range(len(layer) - 1):
            curr = layer[i]
            for j in range(i+1, min(i+4, len(layer))):
                nxt = layer[j]
                x_ov = min(curr.x + curr.w, nxt.x + nxt.w) - max(curr.x, nxt.x)
                if x_ov > min(curr.w, nxt.w) * 0.3:
                    gap = nxt.y - (curr.y + curr.h)
                    if 2 < gap < 150:
                        mx = max(curr.x, nxt.x) + x_ov // 2
                        lc = (200, 40, 40)
                        draw.line([(mx, curr.y+curr.h+1), (mx, nxt.y-1)], fill=lc, width=1)
                        draw.line([(mx-3, curr.y+curr.h+1), (mx+3, curr.y+curr.h+1)], fill=lc, width=1)
                        draw.line([(mx-3, nxt.y-1), (mx+3, nxt.y-1)], fill=lc, width=1)
                        draw.text((mx+5, (curr.y+curr.h+nxt.y)//2 - 5), f"{gap}px", fill=lc, font=font)
                        break
    img.save(output_path)


def analyze_screenshot(image_path, output_dir="/home/claude/experiment1/output"):
    import os
    os.makedirs(output_dir, exist_ok=True)
    base = os.path.splitext(os.path.basename(image_path))[0]
    
    detector = UIDetectorV3()
    elements = detector.detect(image_path)
    
    blocked = os.path.join(output_dir, f"{base}_blocked_v3.png")
    render_blocked(image_path, elements, blocked)
    
    spaced = os.path.join(output_dir, f"{base}_spaced_v3.png")
    render_blocked_with_spacing(image_path, elements, spaced)
    
    results = {
        "element_count": len(elements),
        "elements": [e.to_dict() for e in elements],
        "type_distribution": {},
    }
    for el in elements:
        t = el.element_type.value
        results["type_distribution"][t] = results["type_distribution"].get(t, 0) + 1
    
    with open(os.path.join(output_dir, f"{base}_analysis_v3.json"), 'w') as f:
        json.dump(results, f, indent=2)
    
    return results


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        r = analyze_screenshot(sys.argv[1])
        print(json.dumps({"element_count": r["element_count"], 
                          "type_distribution": r["type_distribution"]}, indent=2))
    else:
        print("Usage: python detector_v3.py <screenshot>")
