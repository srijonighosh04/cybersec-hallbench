"""End-to-end dataset build and quality control pipeline coordinator for CyberSec-HallBench."""

import json
from pathlib import Path
from typing import Dict, List, Any
from .sources import get_default_authoritative_sources, SourceRegistry
from .generator import CandidateGenerator
from .deduplication import DeduplicationEngine
from .quality_control import QualityControlEngine
from .splitter import DatasetSplitter
from .validator import validate_item_dict

class DatasetPipelineCoordinator:
    """Coordinates raw source ingestion, candidate generation, deduplication, quality control auditing, and split generation."""

    def __init__(self, root_dir: Path | str = None):
        self.root_dir = Path(root_dir) if root_dir else Path(__file__).resolve().parent.parent.parent
        self.raw_dir = self.root_dir / "data" / "raw"
        self.interim_dir = self.root_dir / "data" / "interim"
        self.processed_dir = self.root_dir / "data" / "processed"
        self.validated_dir = self.processed_dir / "validated"
        self.reports_dir = self.root_dir / "reports"

        for d in [self.raw_dir, self.interim_dir, self.processed_dir, self.validated_dir, self.reports_dir]:
            d.mkdir(parents=True, exist_ok=True)

    def run_pipeline(self) -> Dict[str, Any]:
        """Execute complete dataset build and QC audit pipeline."""
        print("=== Step 1: Initializing Authoritative Source Registry ===")
        source_registry = get_default_authoritative_sources()
        source_registry.save_registry(self.raw_dir / "sources_registry.json")
        print(f"Registered {len(source_registry.sources)} authoritative sources.")

        print("\n=== Step 2: Generating Candidate Benchmark Items ===")
        generator = CandidateGenerator(source_registry)
        candidate_models = generator.generate_candidate_items()
        candidate_dicts = [m.model_dump() for m in candidate_models]

        # Attach provenance status candidate
        for d in candidate_dicts:
            d["provenance_status"] = "candidate"

        # Save raw candidate items
        candidate_file = self.raw_dir / "candidate_items.jsonl"
        with open(candidate_file, "w", encoding="utf-8") as f:
            for item in candidate_dicts:
                f.write(json.dumps(item) + "\n")
        print(f"Saved {len(candidate_dicts)} raw candidate items to {candidate_file}")

        print("\n=== Step 3: Executing Multi-Tier Deduplication Engine ===")
        dedup_engine = DeduplicationEngine(jaccard_threshold=0.65)
        clean_items, dedup_report = dedup_engine.process_items(candidate_dicts)
        dedup_engine.save_report(dedup_report, self.reports_dir / "deduplication_report")
        print(f"Deduplication finished. Retained {len(clean_items)} unique items out of {len(candidate_dicts)}.")

        # Save interim reviewed items
        for d in clean_items:
            d["provenance_status"] = "reviewed"
            
        interim_file = self.interim_dir / "interim_items.jsonl"
        with open(interim_file, "w", encoding="utf-8") as f:
            for item in clean_items:
                f.write(json.dumps(item) + "\n")
        print(f"Saved interim reviewed items to {interim_file}")

        print("\n=== Step 4: Quality Control & Ground-Truth Verification ===")
        qc_engine = QualityControlEngine()
        validated_items, review_queue, qc_report = qc_engine.process_dataset(clean_items)
        qc_engine.save_qc_report(qc_report, self.reports_dir / "quality_control_report")

        # Save human review queue items if any items failed QC
        review_queue_file = self.interim_dir / "human_review_queue.jsonl"
        with open(review_queue_file, "w", encoding="utf-8") as f:
            for item in review_queue:
                f.write(json.dumps(item) + "\n")
        print(f"Quality Control complete: {len(validated_items)} validated gold items, {len(review_queue)} routed to human review queue.")

        print("\n=== Step 5: Partitioning Stratified Dataset Splits ===")
        splitter = DatasetSplitter(seed=42)
        dev_items, pub_items, priv_items = splitter.split_items(validated_items)

        # Write processed files to data/processed/ and data/processed/validated/
        def write_jsonl(file_path: Path, item_list: List[Dict[str, Any]]):
            file_path.parent.mkdir(parents=True, exist_ok=True)
            with open(file_path, "w", encoding="utf-8") as f:
                for it in item_list:
                    f.write(json.dumps(it) + "\n")

        # Write root processed
        write_jsonl(self.processed_dir / "dev.jsonl", dev_items)
        write_jsonl(self.processed_dir / "test_public.jsonl", pub_items)
        write_jsonl(self.processed_dir / "test_private.jsonl", priv_items)
        write_jsonl(self.processed_dir / "dataset_full.jsonl", validated_items)

        # Write validated subfolder
        write_jsonl(self.validated_dir / "dev.jsonl", dev_items)
        write_jsonl(self.validated_dir / "test_public.jsonl", pub_items)
        write_jsonl(self.validated_dir / "test_private.jsonl", priv_items)
        write_jsonl(self.validated_dir / "dataset_full.jsonl", validated_items)

        print(f"Splits created in data/processed/validated/: dev ({len(dev_items)}), test_public ({len(pub_items)}), test_private ({len(priv_items)})")

        print("\n=== Step 6: Computing Final Dataset Statistics ===")
        stats = self.generate_statistics_report(validated_items, dev_items, pub_items, priv_items, source_registry, len(candidate_dicts), len(review_queue))
        
        return stats

    def generate_statistics_report(
        self,
        full_items: List[Dict[str, Any]],
        dev: List[Dict[str, Any]],
        pub: List[Dict[str, Any]],
        priv: List[Dict[str, Any]],
        sources: SourceRegistry,
        candidates_count: int,
        review_queue_count: int
    ) -> Dict[str, Any]:
        """Compute statistics and generate markdown reports."""
        total = len(full_items)
        by_cat: Dict[str, int] = {}
        by_diff: Dict[str, int] = {}
        by_ans: Dict[str, int] = {}
        by_src: Dict[str, int] = {}

        for item in full_items:
            cat = item.get("category", "UNKNOWN")
            diff = item.get("difficulty", "UNKNOWN")
            ans = item.get("answer_type", "UNKNOWN")
            by_cat[cat] = by_cat.get(cat, 0) + 1
            by_diff[diff] = by_diff.get(diff, 0) + 1
            by_ans[ans] = by_ans.get(ans, 0) + 1
            
            for src_ref in item.get("source_references", []):
                ctype = src_ref.get("citation_type", "UNKNOWN")
                by_src[ctype] = by_src.get(ctype, 0) + 1

        stats = {
            "total_candidate_items": candidates_count,
            "total_validated_items": total,
            "total_review_queue_items": review_queue_count,
            "dev_items_count": len(dev),
            "test_public_items_count": len(pub),
            "test_private_items_count": len(priv),
            "registered_sources_count": len(sources.sources),
            "category_distribution": by_cat,
            "difficulty_distribution": by_diff,
            "answer_type_distribution": by_ans,
            "citation_type_distribution": by_src,
        }

        with open(self.reports_dir / "dataset_statistics.json", "w", encoding="utf-8") as f:
            json.dump(stats, f, indent=2)

        md_lines = [
            "# CyberSec-HallBench Final Dataset Statistics & Verification Report",
            "",
            f"- **Total Candidate Items**: {candidates_count}",
            f"- **Total Gold Validated Items**: {total}",
            f"- **Items Requiring Review in Queue**: {review_queue_count}",
            f"- **Dev Set (`dev`)**: {len(dev)} items (15%)",
            f"- **Public Test Set (`test_public`)**: {len(pub)} items (35%)",
            f"- **Private Test Set (`test_private`)**: {len(priv)} items (50%)",
            f"- **Authoritative Sources Registered**: {len(sources.sources)}",
            "",
            "## Category Breakdown",
            "| Category Code | Category Name | Count | Percentage |",
            "| :--- | :--- | :---: | :---: |",
        ]

        for cat, cnt in sorted(by_cat.items()):
            pct = round((cnt / total) * 100, 1) if total > 0 else 0
            md_lines.append(f"| `{cat}` | {cat} | {cnt} | {pct}% |")

        md_lines.extend([
            "",
            "## Difficulty Distribution",
            "| Difficulty | Count | Percentage |",
            "| :--- | :---: | :---: |",
        ])
        for diff, cnt in sorted(by_diff.items()):
            pct = round((cnt / total) * 100, 1) if total > 0 else 0
            md_lines.append(f"| `{diff}` | {cnt} | {pct}% |")

        with open(self.reports_dir / "dataset_statistics_report.md", "w", encoding="utf-8") as f:
            f.write("\n".join(md_lines) + "\n")

        return stats
