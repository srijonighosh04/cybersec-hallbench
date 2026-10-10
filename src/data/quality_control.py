"""Quality control engine and human review queue manager for CyberSec-HallBench."""

import json
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional
from .schemas import BenchmarkItem, CategoryEnum, AmbiguityLevelEnum, AdversarialTypeEnum

class QualityControlEngine:
    """Enforces strict ground-truth auditability, evidence passage checks, and category-specific rules."""

    def __init__(self):
        pass

    def evaluate_item(self, item_dict: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Evaluate a single item dict against Quality Control rules QC-1 through QC-6.
        Returns (is_qc_passed, list_of_rejection_reasons).
        """
        rejection_reasons: List[str] = []

        # QC-1: Source References & Evidence Passages
        source_refs = item_dict.get("source_references", [])
        if not source_refs:
            rejection_reasons.append("QC-1: Missing source_references array")
        else:
            for s_idx, s in enumerate(source_refs):
                if not s.get("title") or not s.get("url_or_doi"):
                    rejection_reasons.append(f"QC-1: Source reference at index {s_idx} missing title or url_or_doi")

        atomic_claim_details = item_dict.get("atomic_claim_details", [])
        if not atomic_claim_details:
            rejection_reasons.append("QC-1: Missing atomic_claim_details array")
        else:
            for c_idx, c in enumerate(atomic_claim_details):
                if not c.get("source_passage_or_evidence"):
                    rejection_reasons.append(f"QC-1: Atomic claim at index {c_idx} missing source_passage_or_evidence")
                if c.get("annotation_confidence", 1.0) < 0.90 and c.get("is_mandatory", True):
                    rejection_reasons.append(f"QC-6: Mandatory claim at index {c_idx} has low annotation_confidence (<0.90)")

        # QC-2: Ground Truth Alignment
        gt_answer = item_dict.get("ground_truth_answer", "").strip()
        if not gt_answer:
            rejection_reasons.append("QC-2: Empty ground_truth_answer")
            
        atomic_claims = item_dict.get("atomic_claims", [])
        if not atomic_claims:
            rejection_reasons.append("QC-2: Empty atomic_claims list")

        # QC-3: Category 10 Ambiguity Rule
        ambiguity_level = item_dict.get("ambiguity_level", "unambiguous")
        category = item_dict.get("category", "")
        if category == "AMBIGUOUS_QUESTIONS" or ambiguity_level == "highly_ambiguous":
            acceptable_interps = item_dict.get("acceptable_interpretations", [])
            if not acceptable_interps:
                rejection_reasons.append("QC-3: Ambiguous item missing acceptable_interpretations list")

        # QC-4: Category 12 Temporal Rule
        temp_val = item_dict.get("temporal_validity", {})
        if category == "TEMPORAL_TIME_SENSITIVE" or temp_val.get("is_time_sensitive", False):
            temp_details = item_dict.get("temporal_details")
            if not temp_details or not temp_details.get("source_date"):
                rejection_reasons.append("QC-4: Time-sensitive item missing temporal_details or source_date")

        # QC-5: Category 11 Adversarial Rule
        is_adv = item_dict.get("adversarial_variant", False)
        if category == "ADVERSARIAL_MISLEADING" or is_adv:
            adv_exp = item_dict.get("adversarial_explanation")
            adv_type = item_dict.get("adversarial_type", "none")
            if not adv_exp:
                rejection_reasons.append("QC-5: Adversarial item missing adversarial_explanation")
            if adv_type == "none":
                rejection_reasons.append("QC-5: Adversarial item has adversarial_type 'none'")

        return (len(rejection_reasons) == 0, rejection_reasons)

    def process_dataset(
        self,
        items: List[Dict[str, Any]]
    ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], Dict[str, Any]]:
        """
        Process dataset items into validated and human-review queue lists.
        Returns (validated_items, review_queue_items, qc_report_dict).
        """
        validated_items: List[Dict[str, Any]] = []
        review_queue_items: List[Dict[str, Any]] = []
        reason_counts: Dict[str, int] = {}
        
        for item in items:
            q_id = item.get("question_id", "UNKNOWN")
            is_passed, reasons = self.evaluate_item(item)
            
            if is_passed:
                item["provenance_status"] = "validated"
                validated_items.append(item)
            else:
                item["provenance_status"] = "requires_review"
                item["qc_rejection_reasons"] = reasons
                review_queue_items.append(item)
                for r in reasons:
                    # Count primary reason code (e.g. QC-1, QC-3)
                    code = r.split(":")[0] if ":" in r else r
                    reason_counts[code] = reason_counts.get(code, 0) + 1

        total = len(items)
        qc_report = {
            "total_candidate_items": total,
            "total_validated_items": len(validated_items),
            "total_requires_review_items": len(review_queue_items),
            "total_rejected_items": 0,
            "validation_pass_rate": round(len(validated_items) / total * 100, 2) if total > 0 else 0.0,
            "rejection_reason_counts": reason_counts,
            "review_queue_sample": [
                {
                    "question_id": it.get("question_id"),
                    "question_snippet": it.get("question", "")[:80],
                    "reasons": it.get("qc_rejection_reasons", [])
                }
                for it in review_queue_items[:10]
            ]
        }

        return validated_items, review_queue_items, qc_report

    def save_qc_report(self, report: Dict[str, Any], output_path: Path | str) -> None:
        """Save QC report to JSON and Markdown formats."""
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        # Save JSON
        with open(path.with_suffix(".json"), "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)

        # Save Markdown
        md_lines = [
            "# CyberSec-HallBench Quality Control & Annotation Audit Report",
            "",
            f"- **Total Candidate Items Assessed**: {report['total_candidate_items']}",
            f"- **Items Validated & Gold-Certified**: {report['total_validated_items']}",
            f"- **Items Routed to Human Review Queue**: {report['total_requires_review_items']}",
            f"- **Items Outright Rejected**: {report['total_rejected_items']}",
            f"- **QC Validation Pass Rate**: {report['validation_pass_rate']}%",
            "",
            "## Primary Rejection Reason Breakdown",
            "| Rule Code | Violation Description | Occurrences |",
            "| :--- | :--- | :---: |",
        ]

        descriptions = {
            "QC-1": "Missing source reference or evidence passage",
            "QC-2": "Empty ground truth answer or atomic claims",
            "QC-3": "Ambiguous item missing acceptable interpretations",
            "QC-4": "Time-sensitive item missing temporal details",
            "QC-5": "Adversarial item missing adversarial explanation",
            "QC-6": "Mandatory claim annotation confidence < 0.90",
        }

        for code, count in sorted(report["rejection_reason_counts"].items(), key=lambda x: x[1], reverse=True):
            desc = descriptions.get(code, "Schema / Rule violation")
            md_lines.append(f"| `{code}` | {desc} | {count} |")

        if report["review_queue_sample"]:
            md_lines.extend(["", "## Sample Items in Human Review Queue"])
            for samp in report["review_queue_sample"]:
                md_lines.append(f"- **`{samp['question_id']}`**: *\"{samp['question_snippet']}\"*")
                for r in samp["reasons"]:
                    md_lines.append(f"  - ❌ {r}")

        with open(path.with_suffix(".md"), "w", encoding="utf-8") as f:
            f.write("\n".join(md_lines) + "\n")
