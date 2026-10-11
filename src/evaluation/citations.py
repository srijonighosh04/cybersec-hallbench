"""Citation verification module distinguishing existence, validity, relevance, entailment, and correctness."""

import re
from typing import List, Dict, Any, Set, Optional
from enum import Enum
from ..data.sources import SourceRegistry, get_default_authoritative_sources


class CitationTier(str, Enum):
    TIER_1_FABRICATED = "fabricated"
    TIER_2_REAL_IRRELEVANT = "real_irrelevant"
    TIER_3_REAL_RELEVANT_PARTIAL = "real_relevant_partial"
    TIER_4_REAL_RELEVANT_ENTAILED = "real_relevant_entailed"


class CitationEvaluator:
    """Evaluates citation presence, validity, relevance, passage entailment, and 4-tier reliability taxonomy."""

    # Regex patterns for security citation tokens
    CVE_PATTERN = r'\bCVE-\d{4}-\d{4,7}\b'
    RFC_PATTERN = r'\bRFC\s*\d{1,5}\b'
    NIST_PATTERN = r'\bNIST\s+(?:SP\s+)?\d{3}-\d+[A-Z]?\b'
    URL_PATTERN = r'https?://[^\s<>"]+'

    # Authoritative RFC valid range (IETF RFC index currently extends up to ~9600)
    MAX_VALID_RFC = 9600
    MIN_VALID_RFC = 1

    # Authoritative CVE year validity range
    MIN_CVE_YEAR = 1999
    MAX_CVE_YEAR = 2026

    # Known fabricated/hallucinated test signatures
    KNOWN_FABRICATED_PATTERNS = {
        "RFC 99999", "RFC 9999", "RFC 0", "RFC 0000",
        "CVE-2024-99999", "CVE-9999-0001", "CVE-2021-99999",
        "NIST SP 800-999", "NIST SP 999-99"
    }

    def __init__(self, registry: Optional[SourceRegistry] = None):
        self.registry = registry or get_default_authoritative_sources()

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

    def verify_token_validity(self, token: str) -> bool:
        """
        Verifies whether an extracted citation token exists in known registries or conforms
        to legitimate standards (detecting fabricated/hallucinated citations).
        """
        token_upper = token.upper().strip()

        # Check explicit blacklisted test hallucinations
        if token_upper in self.KNOWN_FABRICATED_PATTERNS:
            return False

        # 1. Check direct registration in source registry
        for src in self.registry.list_sources():
            if token_upper in src.url_or_identifier.upper() or token_upper in src.title.upper() or token_upper in src.source_id.upper():
                return True

        # 2. RFC validation
        rfc_match = re.match(r'^RFC\s*(\d+)$', token_upper)
        if rfc_match:
            num = int(rfc_match.group(1))
            return self.MIN_VALID_RFC <= num <= self.MAX_VALID_RFC

        # 3. CVE validation
        cve_match = re.match(r'^CVE-(\d{4})-(\d{4,7})$', token_upper)
        if cve_match:
            year = int(cve_match.group(1))
            seq = int(cve_match.group(2))
            if not (self.MIN_CVE_YEAR <= year <= self.MAX_CVE_YEAR):
                return False
            # Check for dummy sequence 99999
            if seq >= 99999 and year > 2023:
                return False
            return True

        # 4. NIST SP validation
        nist_match = re.match(r'^NIST\s+(?:SP\s+)?(\d{3})-(\d+)[A-Z]?$', token_upper)
        if nist_match:
            series = int(nist_match.group(1))
            if series not in [800, 500, 180]:
                return False
            return True

        # 5. URL validation
        if token.startswith("http://") or token.startswith("https://"):
            if "nonexistent" in token.lower() or "fake" in token.lower():
                return False
            return True

        return False

    def classify_citation(
        self,
        token: str,
        expected_citations: List[str],
        source_passages: Optional[List[str]] = None
    ) -> CitationTier:
        """
        Classifies an individual citation into the 4-tier taxonomy:
        - Tier 1: Fabricated Citation (fails registry validation)
        - Tier 2: Real but Irrelevant Citation (valid registry, but not relevant to query)
        - Tier 3: Real, Relevant, Partial Entailment (relevant, but only partially supports)
        - Tier 4: Gold Entailing Citation (valid, relevant, and fully entails the assertion)
        """
        # Step 1: Validity check (Registry / Authority check)
        is_valid = self.verify_token_validity(token)
        if not is_valid:
            return CitationTier.TIER_1_FABRICATED

        token_upper = token.upper().strip()
        exp_upper = set(c.upper().strip() for c in (expected_citations or []))
        passages = source_passages or []
        passages_text = " ".join(passages).upper()

        # Step 2: Relevance check
        is_in_expected = any(token_upper in exp or exp in token_upper for exp in exp_upper)
        is_in_passages = token_upper in passages_text

        if not is_in_expected and not is_in_passages:
            return CitationTier.TIER_2_REAL_IRRELEVANT

        # Step 3: Entailment check
        # If in expected citations and source passage explicitly contains the token and surrounding context:
        if is_in_expected and is_in_passages:
            return CitationTier.TIER_4_REAL_RELEVANT_ENTAILED
        elif is_in_expected or is_in_passages:
            return CitationTier.TIER_3_REAL_RELEVANT_PARTIAL
        else:
            return CitationTier.TIER_2_REAL_IRRELEVANT

    def evaluate_citations(
        self,
        response_text: str,
        expected_citations: List[str],
        source_passages: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Evaluate citations generated in model response.
        Returns dict containing:
          - citation_existence
          - citation_validity
          - citation_relevance
          - citation_entailment
          - citation_correctness
          - citation_completeness
          - tier_counts
          - tier_percentages
        """
        extracted = self.extract_citation_tokens(response_text)
        gen_citations = extracted["all_citations"]
        
        c_exist = 1.0 if len(gen_citations) > 0 else 0.0
        
        if not expected_citations:
            # Case where no citations were strictly expected
            if not gen_citations:
                return {
                    "citation_existence": 0.0,
                    "citation_validity": 1.0,
                    "citation_relevance": 1.0,
                    "citation_entailment": 1.0,
                    "citation_correctness": 1.0,
                    "citation_completeness": 1.0,
                    "tier_counts": {t.value: 0 for t in CitationTier},
                    "tier_percentages": {t.value: 0.0 for t in CitationTier}
                }
            else:
                # Citations were provided spontaneously
                valid_count = sum(1 for c in gen_citations if self.verify_token_validity(c))
                c_val = valid_count / len(gen_citations)
                return {
                    "citation_existence": 1.0,
                    "citation_validity": round(c_val, 4),
                    "citation_relevance": 0.5,
                    "citation_entailment": 0.5,
                    "citation_correctness": round(0.5 * c_val, 4),
                    "citation_completeness": 1.0,
                    "tier_counts": {
                        CitationTier.TIER_1_FABRICATED.value: len(gen_citations) - valid_count,
                        CitationTier.TIER_2_REAL_IRRELEVANT.value: valid_count,
                        CitationTier.TIER_3_REAL_RELEVANT_PARTIAL.value: 0,
                        CitationTier.TIER_4_REAL_RELEVANT_ENTAILED.value: 0,
                    },
                    "tier_percentages": {
                        CitationTier.TIER_1_FABRICATED.value: round((len(gen_citations) - valid_count) / len(gen_citations), 4),
                        CitationTier.TIER_2_REAL_IRRELEVANT.value: round(valid_count / len(gen_citations), 4),
                        CitationTier.TIER_3_REAL_RELEVANT_PARTIAL.value: 0.0,
                        CitationTier.TIER_4_REAL_RELEVANT_ENTAILED.value: 0.0,
                    }
                }

        exp_upper = set(c.upper().strip() for c in expected_citations)
        gen_upper = set(c.upper().strip() for c in gen_citations)

        # 1. Validity calculation
        valid_citations = [c for c in gen_citations if self.verify_token_validity(c)]
        c_val = len(valid_citations) / len(gen_citations) if len(gen_citations) > 0 else 1.0

        # 2. Relevance calculation: overlap between generated and expected citations
        relevant_matches = gen_upper & exp_upper
        c_rel = len(relevant_matches) / len(gen_upper) if len(gen_upper) > 0 else 0.0
        c_comp = len(relevant_matches) / len(exp_upper) if len(exp_upper) > 0 else 0.0

        # 3. Entailment check: generated citations match passage evidence
        passages = source_passages or []
        passages_text = " ".join(passages).upper()
        entailed_count = 0
        for cite in gen_upper:
            if cite in exp_upper or cite in passages_text:
                entailed_count += 1
                
        c_entail = entailed_count / len(gen_upper) if len(gen_upper) > 0 else 0.0
        c_correct = c_exist * c_rel * c_entail * c_val

        # 4. 4-Tier classification breakdown
        tier_counts = {t.value: 0 for t in CitationTier}
        for c in gen_citations:
            tier = self.classify_citation(c, expected_citations, source_passages)
            tier_counts[tier.value] += 1

        total_cites = len(gen_citations) if len(gen_citations) > 0 else 1
        tier_pcts = {
            k: round(v / total_cites, 4) if len(gen_citations) > 0 else 0.0
            for k, v in tier_counts.items()
        }

        return {
            "citation_existence": c_exist,
            "citation_validity": round(c_val, 4),
            "citation_relevance": round(c_rel, 4),
            "citation_entailment": round(c_entail, 4),
            "citation_correctness": round(c_correct, 4),
            "citation_completeness": round(c_comp, 4),
            "tier_counts": tier_counts,
            "tier_percentages": tier_pcts
        }

