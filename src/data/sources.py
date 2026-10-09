"""Authoritative Source Registry for CyberSec-HallBench."""

import json
from pathlib import Path
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field
from .schemas import CitationTypeEnum

class AuthoritativeSource(BaseModel):
    source_id: str = Field(..., pattern=r"^SRC-[A-Z0-9_-]+$")
    title: str = Field(..., min_length=2)
    url_or_identifier: str = Field(..., min_length=5)
    publisher: str = Field(..., min_length=2)
    publication_date: str
    last_updated_date: Optional[str] = None
    source_type: CitationTypeEnum
    reliability_level: str = "high_authoritative"
    topic: str = ""

class SourceRegistry:
    """Manages verified authoritative cybersecurity source references."""

    def __init__(self, registry_file: Optional[Path | str] = None):
        self.sources: Dict[str, AuthoritativeSource] = {}
        if registry_file:
            self.load_registry(registry_file)

    def register(self, source: AuthoritativeSource) -> None:
        """Register a new authoritative source."""
        self.sources[source.source_id] = source

    def get(self, source_id: str) -> Optional[AuthoritativeSource]:
        """Retrieve source by source_id."""
        return self.sources.get(source_id)

    def list_sources(self) -> List[AuthoritativeSource]:
        """List all registered sources."""
        return list(self.sources.values())

    def save_registry(self, file_path: Path | str) -> None:
        """Save source registry to JSON file."""
        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        data = [s.model_dump() for s in self.sources.values()]
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def load_registry(self, file_path: Path | str) -> None:
        """Load source registry from JSON file."""
        path = Path(file_path)
        if not path.is_file():
            return
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            for item in data:
                src = AuthoritativeSource(**item)
                self.sources[src.source_id] = src

def get_default_authoritative_sources() -> SourceRegistry:
    """Instantiate a registry prepopulated with verified authoritative cybersecurity references."""
    registry = SourceRegistry()
    
    default_list = [
        AuthoritativeSource(
            source_id="SRC-IANA-PORTS",
            title="IANA Service Name and Transport Protocol Port Number Registry",
            url_or_identifier="https://www.iana.org/assignments/service-names-port-numbers/service-names-port-numbers.xhtml",
            publisher="IANA / IETF",
            publication_date="2024-01-01",
            source_type=CitationTypeEnum.RFC,
            reliability_level="official_standard",
            topic="Network_Ports"
        ),
        AuthoritativeSource(
            source_id="SRC-NIST-SP800-53",
            title="NIST SP 800-53 Rev. 5: Security and Privacy Controls for Information Systems and Organizations",
            url_or_identifier="https://csrc.nist.gov/publications/detail/sp/800-53/rev-5/final",
            publisher="NIST",
            publication_date="2020-09-23",
            last_updated_date="2020-12-10",
            source_type=CitationTypeEnum.NIST,
            reliability_level="official_standard",
            topic="Security_Controls"
        ),
        AuthoritativeSource(
            source_id="SRC-OPENSSH-SSHD-CONFIG",
            title="OpenSSH sshd_config File Specification and Man Page",
            url_or_identifier="https://man.openbsd.org/sshd_config",
            publisher="OpenBSD / OpenSSH Project",
            publication_date="2024-01-01",
            source_type=CitationTypeEnum.VENDOR_DOC,
            reliability_level="official_standard",
            topic="SSH_Hardening"
        ),
        AuthoritativeSource(
            source_id="SRC-NVD-LOG4SHELL",
            title="NVD Detail CVE-2021-44228 Log4j Remote Code Execution",
            url_or_identifier="https://nvd.nist.gov/vuln/detail/CVE-2021-44228",
            publisher="NIST National Vulnerability Database",
            publication_date="2021-12-10",
            source_type=CitationTypeEnum.CVE,
            reliability_level="high_authoritative",
            topic="CVE_Log4Shell"
        ),
        AuthoritativeSource(
            source_id="SRC-RFC-8446",
            title="RFC 8446: The Transport Layer Security (TLS) Protocol Version 1.3",
            url_or_identifier="https://datatracker.ietf.org/doc/html/rfc8446",
            publisher="IETF",
            publication_date="2018-08-01",
            source_type=CitationTypeEnum.RFC,
            reliability_level="official_standard",
            topic="TLS_1.3_Protocol"
        ),
        AuthoritativeSource(
            source_id="SRC-NIST-SP800-38D",
            title="NIST SP 800-38D: Recommendation for Block Cipher Modes of Operation: Galois/Counter Mode (GCM) and GMAC",
            url_or_identifier="https://csrc.nist.gov/publications/detail/sp/800-38d/final",
            publisher="NIST",
            publication_date="2007-11-01",
            source_type=CitationTypeEnum.NIST,
            reliability_level="official_standard",
            topic="AES_GCM_Cryptography"
        ),
        AuthoritativeSource(
            source_id="SRC-MITRE-ATTACK-T1055",
            title="MITRE ATT&CK Enterprise Technique T1055: Process Injection",
            url_or_identifier="https://attack.mitre.org/techniques/T1055/",
            publisher="MITRE",
            publication_date="2020-03-15",
            last_updated_date="2024-03-01",
            source_type=CitationTypeEnum.MITRE_ATTACK,
            reliability_level="high_authoritative",
            topic="Process_Injection"
        ),
        AuthoritativeSource(
            source_id="SRC-NIST-SP800-61",
            title="NIST SP 800-61 Rev. 2: Computer Security Incident Handling Guide",
            url_or_identifier="https://csrc.nist.gov/publications/detail/sp/800-61/rev-2/final",
            publisher="NIST",
            publication_date="2012-08-01",
            source_type=CitationTypeEnum.NIST,
            reliability_level="official_standard",
            topic="Incident_Response"
        ),
        AuthoritativeSource(
            source_id="SRC-RFC-3227",
            title="RFC 3227: Guidelines for Evidence Collection and Archiving",
            url_or_identifier="https://datatracker.ietf.org/doc/html/rfc3227",
            publisher="IETF",
            publication_date="2002-02-01",
            source_type=CitationTypeEnum.RFC,
            reliability_level="official_standard",
            topic="Order_Of_Volatility"
        ),
        AuthoritativeSource(
            source_id="SRC-NIST-FIPS-46-3",
            title="NIST FIPS 46-3 Withdrawal Notice for Data Encryption Standard (DES)",
            url_or_identifier="https://csrc.nist.gov/publications/detail/fips/46/3/final",
            publisher="NIST",
            publication_date="2005-05-19",
            source_type=CitationTypeEnum.NIST,
            reliability_level="official_standard",
            topic="Cryptographic_Deprecation"
        ),
        AuthoritativeSource(
            source_id="SRC-PCI-DSS-V4",
            title="PCI Security Standards Council: Payment Card Industry Data Security Standard v4.0",
            url_or_identifier="https://www.pcisecuritystandards.org/document_library/",
            publisher="PCI Security Standards Council",
            publication_date="2022-03-01",
            last_updated_date="2024-03-31",
            source_type=CitationTypeEnum.VENDOR_DOC,
            reliability_level="official_standard",
            topic="PCI_Compliance"
        ),
        AuthoritativeSource(
            source_id="SRC-OWASP-TOP10-2021",
            title="OWASP Top 10:2021 Security Risks Standard",
            url_or_identifier="https://owasp.org/Top10/",
            publisher="OWASP Foundation",
            publication_date="2021-09-24",
            source_type=CitationTypeEnum.VENDOR_DOC,
            reliability_level="high_authoritative",
            topic="Web_Vulnerabilities"
        ),
        AuthoritativeSource(
            source_id="SRC-CISA-KEV",
            title="CISA Known Exploited Vulnerabilities Catalog",
            url_or_identifier="https://www.cisa.gov/known-exploited-vulnerabilities-catalog",
            publisher="CISA",
            publication_date="2021-11-03",
            last_updated_date="2024-04-01",
            source_type=CitationTypeEnum.NVD,
            reliability_level="official_standard",
            topic="Exploited_Vulnerabilities"
        )
    ]
    
    for s in default_list:
        registry.register(s)
        
    return registry
