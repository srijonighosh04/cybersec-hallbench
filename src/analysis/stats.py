"""Statistical analysis utilities for benchmark outputs."""

from typing import List, Dict, Any

def compute_summary_statistics(scores: List[float]) -> Dict[str, float]:
    """Compute mean, std deviation, min, max for metric scores."""
    if not scores:
        return {"mean": 0.0, "std": 0.0, "min": 0.0, "max": 0.0, "count": 0}
        
    n = len(scores)
    mean_val = sum(scores) / n
    variance = sum((x - mean_val) ** 2 for x in scores) / n if n > 1 else 0.0
    std_val = variance ** 0.5
    
    return {
        "mean": round(mean_val, 4),
        "std": round(std_val, 4),
        "min": round(min(scores), 4),
        "max": round(max(scores), 4),
        "count": n,
    }
