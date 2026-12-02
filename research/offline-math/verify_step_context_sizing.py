"""
Empirical Verification & Stress Test: Subsystem 2 (3D STEP Context Sizing & Scaling)
Tests JSON payload scaling, token estimation, and feature loss under strict 25KB-35KB limits.
"""
import json
import sys

def generate_feature(f_id, f_type="blind_counterbore_hole"):
    return {
        "feature_id": f"feat_{f_id:04d}",
        "type": f_type,
        "diameter_mm": round(6.0 + (f_id % 20) * 0.5, 2),
        "depth_mm": round(15.0 + (f_id % 15) * 2.0, 2),
        "counterbore_diameter_mm": round(10.0 + (f_id % 10) * 0.5, 2),
        "counterbore_depth_mm": 5.0,
        "depth_to_diameter_ratio": round((15.0 + (f_id % 15) * 2.0) / (6.0 + (f_id % 20) * 0.5), 2),
        "tool_axis": [0.0, 0.0, -1.0 if f_id % 2 == 0 else 1.0],
        "associated_face_ids": [f"face_{f_id*3}", f"face_{f_id*3+1}", f"face_{f_id*3+2}"],
        "pmi": {
            "tolerance": "H7 (+0.015/-0.000)" if f_id % 3 == 0 else "±0.1",
            "surface_finish_ra": 1.6 if f_id % 4 == 0 else 3.2
        },
        "preliminary_dfm_flags": [
            "L_D_RATIO_EXCEEDS_5X_TOOL_CHATTER_RISK" if (f_id % 5 == 0) else "STANDARD_TOOLING_AVAILABLE"
        ]
    }

def build_part_payload(num_features):
    features = [generate_feature(i) for i in range(num_features)]
    payload = {
        "model_metadata": {
            "file_name": "industrial_housing_complex.step",
            "bounding_box_mm": [250.0, 180.0, 95.0],
            "volume_cm3": 1420.5,
            "surface_area_cm2": 3120.0,
            "material": "Cast Aluminum A380",
            "primary_process": "CNC_3_AXIS_MILLING",
            "estimated_setups": 4
        },
        "critical_metrics": {
            "min_wall_thickness_mm": 1.10,
            "min_internal_radius_mm": 0.5,
            "max_hole_depth_ratio": 6.8,
            "undercut_feature_count": 5
        },
        "semantic_features": features
    }
    return payload

def run_context_stress_test():
    test_feature_counts = [10, 25, 50, 100, 200, 500]
    results = []
    
    for count in test_feature_counts:
        payload = build_part_payload(count)
        # Compact JSON (no indentation, minimal whitespace)
        compact_str = json.dumps(payload, separators=(',', ':'))
        compact_bytes = len(compact_str.encode('utf-8'))
        
        # Indented JSON
        pretty_str = json.dumps(payload, indent=2)
        pretty_bytes = len(pretty_str.encode('utf-8'))
        
        # Token estimation: standard heuristic for JSON is ~3.2 characters per token in cl100k/o200k
        est_tokens = len(compact_str) // 3.2
        
        fits_25kb = compact_bytes <= 25 * 1024
        fits_35kb = compact_bytes <= 35 * 1024
        
        results.append({
            "feature_count": count,
            "compact_kb": round(compact_bytes / 1024, 2),
            "pretty_kb": round(pretty_bytes / 1024, 2),
            "est_tokens": int(est_tokens),
            "fits_25kb_budget": fits_25kb,
            "fits_35kb_budget": fits_35kb,
            "truncation_needed_for_25kb": not fits_25kb,
            "surviving_features_in_25kb": count if fits_25kb else int((25 * 1024 - 400) / (compact_bytes / count))
        })
        
    return results

if __name__ == "__main__":
    res = run_context_stress_test()
    print(json.dumps(res, indent=2))
