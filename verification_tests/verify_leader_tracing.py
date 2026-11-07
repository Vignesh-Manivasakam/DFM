"""
Empirical Verification & Stress Test: Subsystem 1 (2D Leader Line Tracing)
Testing Morphological Skeletonization + Hough Transform / Contour Tracing
on CAD-style Drawings with Hatching, Intersecting Centerlines, and Doglegs.
"""
import numpy as np
import cv2
import json

def create_synthetic_cad_drawing():
    # 800x800 synthetic drawing canvas
    img = np.ones((800, 800), dtype=np.uint8) * 255

    # 1. Add Section Hatching (45 degree lines spaced by 20 pixels) in region [200:600, 200:600]
    for offset in range(-600, 600, 20):
        pt1 = (200, 200 + offset)
        pt2 = (600, 600 + offset)
        # Clip to region
        cv2.line(img, (max(200, pt1[0]), max(200, pt1[1])), 
                      (min(600, pt2[0]), min(600, pt2[1])), 200, 1)

    # 2. Add Part Outline (Rectangle with Hole)
    cv2.rectangle(img, (200, 200), (600, 600), 0, 2)
    hole_center = (400, 400)
    hole_radius = 60
    cv2.circle(img, hole_center, hole_radius, 0, 2)
    # Centerlines (dash-dot)
    for x in range(300, 500, 10):
        if (x // 10) % 2 == 0:
            cv2.line(img, (x, 400), (x+6, 400), 100, 1)
            cv2.line(img, (400, x), (400, x+6), 100, 1)

    # 3. Add Dogleg Leader Line pointing to the Hole perimeter
    # Text block at (100, 150)
    text_origin = (80, 140)
    cv2.putText(img, "4x DIA 12.5 H7", text_origin, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 0, 2)
    
    # Leader dogleg:
    landing_start = (230, 140)
    landing_end = (280, 140)
    # Slanted leader shaft pointing towards hole edge (approx (358, 358))
    target_arrow_tip = (358, 358) # On the circle perimeter (400 - 60*cos(45) ~ 358)
    
    cv2.line(img, landing_start, landing_end, 0, 2)
    cv2.line(img, landing_end, target_arrow_tip, 0, 2)
    
    # Arrowhead at target_arrow_tip: 30 degree angle, length 15
    arrow_vec = np.array([landing_end[0] - target_arrow_tip[0], landing_end[1] - target_arrow_tip[1]], dtype=float)
    arrow_vec /= np.linalg.norm(arrow_vec)
    # Rotate by +20 deg and -20 deg
    cos_a, sin_a = np.cos(np.radians(20)), np.sin(np.radians(20))
    barb1 = target_arrow_tip + 15 * np.array([arrow_vec[0]*cos_a - arrow_vec[1]*sin_a, arrow_vec[0]*sin_a + arrow_vec[1]*cos_a])
    barb2 = target_arrow_tip + 15 * np.array([arrow_vec[0]*cos_a + arrow_vec[1]*sin_a, -arrow_vec[0]*sin_a + arrow_vec[1]*cos_a])
    arrow_pts = np.array([target_arrow_tip, barb1.astype(int), barb2.astype(int)])
    cv2.fillPoly(img, [arrow_pts], 0)
    
    return img, target_arrow_tip, (landing_start, landing_end)

def test_hough_leader_tracing():
    img, true_tip, (l_start, l_end) = create_synthetic_cad_drawing()
    
    # Binary threshold
    _, thresh = cv2.threshold(img, 128, 255, cv2.THRESH_BINARY_INV)
    
    # Thinning / Skeletonization
    skeleton = cv2.ximgproc.thinning(thresh) if hasattr(cv2, 'ximgproc') else None
    if skeleton is None:
        # Fallback morphological skeleton
        skel = np.zeros(thresh.shape, np.uint8)
        element = cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3))
        temp_thresh = thresh.copy()
        while True:
            eroded = cv2.erode(temp_thresh, element)
            temp = cv2.dilate(eroded, element)
            temp = cv2.subtract(temp_thresh, temp)
            skel = cv2.bitwise_or(skel, temp)
            temp_thresh = eroded.copy()
            if cv2.countNonZero(temp_thresh) == 0:
                break
        skeleton = skel

    # Hough Lines
    lines = cv2.HoughLinesP(skeleton, 1, np.pi/180, threshold=40, minLineLength=30, maxLineGap=10)
    
    found_lines = []
    if lines is not None:
        for line in lines:
            x1, y1, x2, y2 = line[0]
            found_lines.append(((x1, y1), (x2, y2)))
            
    # Attempt to trace from landing_end (280, 140) to find arrowhead
    detected_tips = []
    for (p1, p2) in found_lines:
        for pt, other in [(p1, p2), (p2, p1)]:
            # Distance from landing_end
            if np.hypot(pt[0] - l_end[0], pt[1] - l_end[1]) < 25:
                # The other end is a candidate shaft
                detected_tips.append(other)

    # Convert detected tips to python ints
    detected_tips_clean = [[int(pt[0]), int(pt[1])] for pt in detected_tips]
    results = {
        "true_arrow_tip": [int(true_tip[0]), int(true_tip[1])],
        "total_hough_segments_found": int(len(found_lines)),
        "candidate_tips_from_dogleg": detected_tips_clean,
    }
    
    # Measure error if detected
    if detected_tips:
        errors = [np.hypot(t[0] - true_tip[0], t[1] - true_tip[1]) for t in detected_tips]
        min_err = min(errors)
        results["min_error_px"] = float(min_err)
        results["arrow_drift_success"] = bool(min_err < 5.0)
    else:
        results["min_error_px"] = None
        results["arrow_drift_success"] = False
        
    return results

if __name__ == "__main__":
    res = test_hough_leader_tracing()
    print(json.dumps(res, indent=2))
