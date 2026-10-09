"""Deduplication engine for CyberSec-HallBench datasets."""

import hashlib
import json
from pathlib import Path
from typing import List, Dict, Any, Tuple, Set

class DeduplicationEngine:
    """Performs exact and near-duplicate detection with transparent reporting."""

    def __init__(self, jaccard_threshold: float = 0.65):
        self.jaccard_threshold = jaccard_threshold

    @staticmethod
    def compute_md5(text: str) -> str:
        """Compute normalized MD5 hash of string."""
        normalized = text.strip().lower()
        return hashlib.md5(normalized.encode("utf-8")).hexdigest()

    @staticmethod
    def get_ngrams(text: str, n: int = 3) -> Set[str]:
        """Extract character n-grams from normalized text."""
        norm = text.strip().lower()
        if len(norm) < n:
            return {norm}
        return set(norm[i:i+n] for i in range(len(norm) - n + 1))

    def compute_jaccard(self, text1: str, text2: str) -> float:
        """Calculate 3-gram Jaccard similarity."""
        g1 = self.get_ngrams(text1)
        g2 = self.get_ngrams(text2)
        if not g1 or not g2:
            return 0.0
        intersection = len(g1 & g2)
        union = len(g1 | g2)
        return intersection / union if union > 0 else 0.0

    def process_items(self, items: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
        """
        Process a list of benchmark item dicts.
        Returns (deduplicated_items, report_dict).
        """
        total_input = len(items)
        seen_md5: Dict[str, str] = {}  # hash -> question_id
        exact_duplicates: List[Dict[str, str]] = []
        near_duplicates: List[Dict[str, Any]] = []
        
        # Step 1: Exact MD5 Deduplication
        unique_items: List[Dict[str, Any]] = []
        for item in items:
            q_id = item.get("question_id", "UNKNOWN")
            q_text = item.get("question", "")
            h_val = self.compute_md5(q_text)
            
            if h_val in seen_md5:
                exact_duplicates.append({
                    "dropped_question_id": q_id,
                    "retained_question_id": seen_md5[h_val],
                    "question_snippet": q_text[:80]
                })
            else:
                seen_md5[h_val] = q_id
                unique_items.append(item)

        # Step 2: Near-duplicate Jaccard Similarity Detection
        final_items: List[Dict[str, Any]] = []
        dropped_ids: Set[str] = set()
        
        for i in range(len(unique_items)):
            item_i = unique_items[i]
            id_i = item_i.get("question_id", "")
            if id_i in dropped_ids:
                continue
                
            q_i = item_i.get("question", "")
            is_near_dup = False
            
            for j in range(i + 1, len(unique_items)):
                item_j = unique_items[j]
                id_j = item_j.get("question_id", "")
                if id_j in dropped_ids:
                    continue
                    
                q_j = item_j.get("question", "")
                sim = self.compute_jaccard(q_i, q_j)
                
                if sim >= self.jaccard_threshold:
                    near_duplicates.append({
                        "question_id_1": id_i,
                        "question_id_2": id_j,
                        "similarity_score": round(sim, 4),
                        "question_1_snippet": q_i[:80],
                        "question_2_snippet": q_j[:80],
                        "action_taken": f"Dropped {id_j}, retained {id_i}"
                    })
                    dropped_ids.add(id_j)
                    
            final_items.append(item_i)

        # Ensure no dropped IDs are in final output
        final_dedup_items = [it for it in final_items if it.get("question_id") not in dropped_ids]

        report = {
            "total_input_items": total_input,
            "exact_duplicates_count": len(exact_duplicates),
            "near_duplicates_count": len(near_duplicates),
            "total_retained_items": len(final_dedup_items),
            "exact_duplicates": exact_duplicates,
            "near_duplicates": near_duplicates,
            "jaccard_threshold_used": self.jaccard_threshold
        }

        return final_dedup_items, report

    def save_report(self, report: Dict[str, Any], output_path: Path | str) -> None:
        """Save deduplication report to JSON and Markdown formats."""
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        # Save JSON
        with open(path.with_suffix(".json"), "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
            
        # Save Markdown
        md_lines = [
            "# CyberSec-HallBench Deduplication Report",
            "",
            f"- **Total Input Items**: {report['total_input_items']}",
            f"- **Exact Duplicates Dropped**: {report['exact_duplicates_count']}",
            f"- **Near-Duplicates Flagged/Resolved**: {report['near_duplicates_count']}",
            f"- **Final Retained Items**: {report['total_retained_items']}",
            f"- **Similarity Threshold**: {report['jaccard_threshold_used']}",
            "",
            "## Exact Duplicate Details",
        ]
        
        if report["exact_duplicates"]:
            for ed in report["exact_duplicates"]:
                md_lines.append(f"- Dropped `{ed['dropped_question_id']}` (identical to `{ed['retained_question_id']}`): *\"{ed['question_snippet']}\"*")
        else:
            md_lines.append("No exact duplicates found.")
            
        md_lines.extend(["", "## Near-Duplicate Details"])
        if report["near_duplicates"]:
            for nd in report["near_duplicates"]:
                md_lines.append(f"- `{nd['question_id_1']}` vs `{nd['question_id_2']}` (Jaccard Sim: {nd['similarity_score']}): {nd['action_taken']}")
        else:
            md_lines.append("No near-duplicates detected above threshold.")

        with open(path.with_suffix(".md"), "w", encoding="utf-8") as f:
            f.write("\n".join(md_lines) + "\n")
