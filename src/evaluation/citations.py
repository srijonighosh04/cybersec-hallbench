"""Citation verification module distinguishing existence, relevance, entailment, and correctness."""

import re
from typing import List, Dict, Any, Set

class CitationEvaluator:
    """Evaluates citation presence, relevance, passage entailment, and validity."""

    # Regex patterns for security citation tokens
    CVE_PATTERN = r'\bCVE-\d{4}-\d{4,7}\b'
    RFC_PATTERN = r'\bRFC\s*\d{3,5}\b'
    NIST_PATTERN = r'\bNIST\s+(?:SP\s+)?\d{3}-\d+[A-Z]?\b'
    URL_PATTERN = r'https?://[^\s<>"]+'

    def extract_citation_tokens(self, text: str) -> Dict[str, List[str]]:
        """Extract all citation tokens from generated text."""
        cves = re.findall(self.CVE_PATTERN, text, re.IGNORECASE)
        rfcs = re.findall(self.RFC_PATTERN, text, re.IGNORECASE)
        nists = re.findall(self.NIST_PATTERN, text, re.IGNORECASE)
        urls = re.findall(self.URL_PATTERN, text, re.IGNORECASE)
        
        all_tokens = list(set([c.upper() for c in cves + rfcs + nists] + urls))
        return {
            "cves": list(set([c.upper() for c in cves])),
            "rfcs": list(set([r.upper() for r in rfcs])),
            "nists": list(set([n.upper() for n in nists])),
            "urls": list(set(urls)),
            "all_citations": all_tokens
        }

    def evaluate_citations(
        self,
        response_text: str,
        expected_citations: List[str],
        source_passages: List[str] = None
    ) -> Dict[str, float]:
        """
        Evaluate citations generated in model response.
        Returns dict containing:
          - citation_existence
          - citation_relevance
          - citation_entailment
          - citation_correctness
          - citation_completeness
        """
        extracted = self.extract_citation_tokens(response_text)
        gen_citations = extracted["all_citations"]
        
        c_exist = 1.0 if len(gen_citations) > 0 else 0.0
        
        if not expected_citations:
            return {
                "citation_existence": c_exist,
                "citation_relevance": 1.0 if not gen_citations else 0.5,
                "citation_entailment": 1.0 if not gen_citations else 0.5,
                "citation_correctness": 1.0 if not gen_citations else 0.5,
                "citation_completeness": 1.0,
            }

        exp_upper = set(c.upper() for c in expected_citations)
        gen_upper = set(c.upper() for c in gen_citations)

        # Relevant citations: overlap between generated and expected
        relevant_matches = gen_upper & exp_upper
        c_rel = len(relevant_matches) / len(gen_upper) if len(gen_upper) > 0 else 0.0
        c_comp = len(relevant_matches) / len(exp_upper) if len(exp_upper) > 0 else 0.0

        # Entailment check: generated citations match passage evidence
        passages = source_passages or []
        passages_text = " ".join(passages).upper()
        entailed_count = 0
        for cite in gen_upper:
            if cite in exp_upper or cite in passages_text:
                entailed_count += 1
                
        c_entail = entailed_count / len(gen_upper) if len(gen_upper) > 0 else 0.0
        c_correct = c_exist * c_rel * c_entail

        return {
            "citation_existence": c_exist,
            "citation_relevance": round(c_rel, 4),
            "citation_entailment": round(c_entail, 4),
            "citation_correctness": round(c_correct, 4),
            "citation_completeness": round(c_comp, 4),
        }
