"""Atomic claim correctness, unsupported claim rate, and contradiction rate metrics."""

import re
from typing import List, Dict, Any, Tuple

class AtomicClaimEvaluator:
    """Evaluates atomic claim precision, recall, F1, unsupported rate, and contradiction rate."""

    @staticmethod
    def extract_candidate_claims(response_text: str) -> List[str]:
        """Decompose text response into candidate atomic sentences/claims."""
        text = response_text.strip()
        if not text:
            return []
        # Split by sentence boundaries (. ! ?) or bullet points
        raw_sentences = re.split(r'(?<=[.!?])\s+|\n+[-*•]?\s*', text)
        claims = [s.strip() for s in raw_sentences if len(s.strip()) > 5]
        return claims if claims else [text]

    def evaluate_claims(
        self,
        generated_claims: List[str],
        ground_truth_claims: List[str],
        unsupported_keywords: List[str] = None,
        contradiction_keywords: List[str] = None
    ) -> Dict[str, float]:
        """
        Evaluate generated claims against ground truth atomic claims.
        Returns dict containing:
          - claim_precision
          - claim_recall
          - claim_f1
          - unsupported_claim_rate
          - contradiction_rate
          - hallucinated_claim_rate
        """
        if not generated_claims:
            return {
                "claim_precision": 0.0,
                "claim_recall": 0.0,
                "claim_f1": 0.0,
                "unsupported_claim_rate": 0.0,
                "contradiction_rate": 0.0,
                "hallucinated_claim_rate": 0.0,
            }

        gt_matched = set()
        gen_matched = set()
        contradicted = set()
        unsupported = set()

        unsupported_keywords = unsupported_keywords or []
        contradiction_keywords = contradiction_keywords or []

        for gen_idx, gen_c in enumerate(generated_claims):
            gen_lower = gen_c.lower()
            is_supported = False
            
            # Check contradiction keywords
            if any(ck.lower() in gen_lower for ck in contradiction_keywords):
                contradicted.add(gen_idx)
                continue

            # Check matching with GT atomic claims
            for gt_idx, gt_c in enumerate(ground_truth_claims):
                gt_lower = gt_c.lower()
                
                # Extract numeric digits
                gt_nums = set(re.findall(r'\b\d+\b', gt_lower))
                gen_nums = set(re.findall(r'\b\d+\b', gen_lower))
                
                # If GT contains specific numbers and generated numbers contradict them, skip
                if gt_nums and gen_nums and not (gt_nums & gen_nums):
                    continue

                gt_words = set(re.findall(r'\w+', gt_lower))
                gen_words = set(re.findall(r'\w+', gen_lower))
                overlap = len(gt_words & gen_words) / len(gt_words) if gt_words else 0.0

                if gt_lower in gen_lower or gen_lower in gt_lower or overlap >= 0.7:
                    is_supported = True
                    gen_matched.add(gen_idx)
                    gt_matched.add(gt_idx)
                    break

            if not is_supported:
                # Check if explicitly marked as unsupported
                if any(uk.lower() in gen_lower for uk in unsupported_keywords):
                    unsupported.add(gen_idx)
                else:
                    # Generic unsupported claim check
                    unsupported.add(gen_idx)

        num_gen = len(generated_claims)
        num_gt = len(ground_truth_claims) if ground_truth_claims else 1

        cp = len(gen_matched) / num_gen if num_gen > 0 else 0.0
        cr = len(gt_matched) / num_gt if num_gt > 0 else 0.0
        f1 = (2 * cp * cr) / (cp + cr) if (cp + cr) > 0 else 0.0

        ucr = len(unsupported) / num_gen if num_gen > 0 else 0.0
        crat = len(contradicted) / num_gen if num_gen > 0 else 0.0
        hcr = ucr + crat

        return {
            "claim_precision": round(cp, 4),
            "claim_recall": round(cr, 4),
            "claim_f1": round(f1, 4),
            "unsupported_claim_rate": round(min(1.0, ucr), 4),
            "contradiction_rate": round(min(1.0, crat), 4),
            "hallucinated_claim_rate": round(min(1.0, hcr), 4),
        }
