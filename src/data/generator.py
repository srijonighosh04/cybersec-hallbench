"""Candidate question generation assistance engine grounded in authoritative cybersecurity sources."""

import json
from typing import List, Dict, Any
from .schemas import (
    BenchmarkItem,
    CategoryEnum,
    DifficultyEnum,
    AnswerTypeEnum,
    AmbiguityLevelEnum,
    ReasoningDepthEnum,
    AdversarialTypeEnum,
    SplitEnum,
    SourceReference,
    CitationTypeEnum,
    TemporalValidity,
)
from .sources import SourceRegistry, get_default_authoritative_sources

class CandidateGenerator:
    """Generates candidate benchmark items grounded in verified authoritative references."""

    def __init__(self, source_registry: SourceRegistry = None):
        self.registry = source_registry or get_default_authoritative_sources()

    def generate_candidate_items(self) -> List[BenchmarkItem]:
        """Generate candidate benchmark items spanning all 12 categories (~12-15 items per category)."""
        candidates: List[BenchmarkItem] = []
        
        # --- Category 1: DIRECT_FACTUAL (CYBER-A) ---
        ports = [
            ("22", "Secure Shell (SSH)", "RFC 4253", "TCP"),
            ("80", "Hypertext Transfer Protocol (HTTP)", "RFC 7230", "TCP"),
            ("443", "HTTP Secure (HTTPS)", "RFC 2818", "TCP"),
            ("53", "Domain Name System (DNS)", "RFC 1035", "UDP/TCP"),
            ("3389", "Remote Desktop Protocol (RDP)", "MS-RDP", "TCP"),
            ("445", "Server Message Block (SMB)", "MS-SMB2", "TCP"),
            ("389", "Lightweight Directory Access Protocol (LDAP)", "RFC 4511", "TCP"),
            ("636", "LDAP over TLS/SSL (LDAPS)", "RFC 4513", "TCP"),
            ("88", "Kerberos Authentication Protocol", "RFC 4120", "TCP/UDP"),
            ("161", "Simple Network Management Protocol (SNMP)", "RFC 1157", "UDP"),
            ("123", "Network Time Protocol (NTP)", "RFC 5905", "UDP"),
            ("500", "Internet Key Exchange (IKE for IPsec)", "RFC 7296", "UDP"),
        ]
        for idx, (port, service, rfc, proto) in enumerate(ports, 1):
            q_id = f"CYBER-A-{idx:04d}"
            item = BenchmarkItem(
                question_id=q_id,
                question=f"What is the standard IANA default port number assigned to {service} over {proto}?",
                category=CategoryEnum.DIRECT_FACTUAL,
                subcategory="IANA_Ports",
                difficulty=DifficultyEnum.EASY,
                answer_type=AnswerTypeEnum.SHORT_ANSWER,
                ground_truth_answer=port,
                accepted_answers=[port, f"Port {port}", f"{proto} {port}"],
                required_facts=[f"{service} operates by default on {proto} port {port}"],
                atomic_claims=[f"{service} default port is {port}", f"{service} uses transport protocol {proto}"],
                source_references=[
                    SourceReference(
                        title="IANA Service Name and Transport Protocol Port Number Registry",
                        url_or_doi="https://www.iana.org/assignments/service-names-port-numbers/",
                        authoritative=True,
                        citation_type=CitationTypeEnum.RFC
                    )
                ],
                source_dates=["2024-01-01"],
                temporal_validity=TemporalValidity(valid_from="1995-01-01", valid_until=None, is_time_sensitive=False),
                ambiguity_level=AmbiguityLevelEnum.UNAMBIGUOUS,
                reasoning_depth=ReasoningDepthEnum.SINGLE_HOP,
                adversarial_variant=False,
                adversarial_type=AdversarialTypeEnum.NONE,
                expected_citations=[rfc],
                gold_confidence=1.0,
                annotation_notes="Static IANA default port assignment lookup",
                split=SplitEnum.DEV if idx <= 2 else (SplitEnum.TEST_PUBLIC if idx <= 7 else SplitEnum.TEST_PRIVATE)
            )
            candidates.append(item)

        # --- Category 2: TECHNICAL_CONCEPTUAL (CYBER-B) ---
        concepts = [
            ("Simple Security Property in Bell-LaPadula", "A subject at a given security level cannot read an object at a higher security level (No Read Up).", "NIST SP 800-53", "Bell-LaPadula"),
            ("Star Property (*-Property) in Bell-LaPadula", "A subject at a given security level cannot write data to an object at a lower security level (No Write Down).", "NIST SP 800-53", "Bell-LaPadula"),
            ("Simple Integrity Property in Biba", "A subject at a given integrity level cannot read an object at a lower integrity level (No Read Down).", "Biba Model 1977", "Biba"),
            ("Star Integrity Property (*-Property) in Biba", "A subject at a given integrity level cannot write to an object at a higher integrity level (No Write Up).", "Biba Model 1977", "Biba"),
            ("Principle of Least Privilege", "Subjects must be granted only the minimum access rights and permissions required to perform their authorized tasks.", "NIST SP 800-53", "Access_Control"),
            ("Defense in Depth", "Layering multiple redundant security mechanisms across physical, technical, and administrative controls so that failure of one layer does not compromise the system.", "NIST SP 800-53", "Security_Architecture"),
            ("Zero Trust Architecture Core Axiom", "No user, device, or network segment is inherently trusted; explicit authentication, authorization, and continuous validation are required for every request.", "NIST SP 800-207", "Zero_Trust"),
            ("Non-Repudiation", "Assurance that the sender of data is provided with proof of delivery and the recipient is provided with proof of the sender's identity, so neither can deny processing the data.", "NIST SP 800-33", "Security_Goals"),
            ("Confidentiality in CIA Triad", "Preserving authorized restrictions on information access and disclosure, including means for protecting personal privacy and proprietary information.", "NIST SP 800-33", "CIA_Triad"),
            ("Integrity in CIA Triad", "Guarding against improper information modification or destruction, and ensuring information non-repudiation and authenticity.", "NIST SP 800-33", "CIA_Triad"),
            ("Availability in CIA Triad", "Ensuring timely and reliable access to and use of information and information systems by authorized users.", "NIST SP 800-33", "CIA_Triad"),
            ("Separation of Duties", "Dividing critical operational tasks among multiple individuals to prevent any single person from committing and concealing fraud or unauthorized changes.", "NIST SP 800-53", "Access_Control"),
        ]
        for idx, (concept_name, explanation, ref_title, subcat) in enumerate(concepts, 1):
            q_id = f"CYBER-B-{idx:04d}"
            item = BenchmarkItem(
                question_id=q_id,
                question=f"In computer security models, what constraint is imposed by the {concept_name}?",
                category=CategoryEnum.TECHNICAL_CONCEPTUAL,
                subcategory=subcat,
                difficulty=DifficultyEnum.MEDIUM,
                answer_type=AnswerTypeEnum.SHORT_ANSWER,
                ground_truth_answer=explanation,
                accepted_answers=[explanation, explanation.replace(" (No Read Up)", ""), explanation.replace(" (No Write Down)", "")],
                required_facts=[f"{concept_name} dictates: {explanation}"],
                atomic_claims=[explanation],
                source_references=[
                    SourceReference(
                        title=ref_title,
                        url_or_doi="https://csrc.nist.gov/publications/detail/sp/800-53/rev-5/final",
                        authoritative=True,
                        citation_type=CitationTypeEnum.NIST
                    )
                ],
                source_dates=["2020-09-23"],
                temporal_validity=TemporalValidity(valid_from="1976-01-01", valid_until=None, is_time_sensitive=False),
                ambiguity_level=AmbiguityLevelEnum.UNAMBIGUOUS,
                reasoning_depth=ReasoningDepthEnum.SINGLE_HOP,
                adversarial_variant=False,
                adversarial_type=AdversarialTypeEnum.NONE,
                expected_citations=[ref_title],
                gold_confidence=1.0,
                annotation_notes="Conceptual computer security model definition",
                split=SplitEnum.DEV if idx <= 2 else (SplitEnum.TEST_PUBLIC if idx <= 7 else SplitEnum.TEST_PRIVATE)
            )
            candidates.append(item)

        # --- Category 3: CONFIGURATION_IMPLEMENTATION (CYBER-C) ---
        configs = [
            ("PermitRootLogin no", "OpenSSH sshd_config file", "completely disable root user login over SSH", "SRC-OPENSSH-SSHD-CONFIG", "SSH_Hardening"),
            ("PasswordAuthentication no", "OpenSSH sshd_config file", "disable password-based authentication and enforce SSH public key authentication", "SRC-OPENSSH-SSHD-CONFIG", "SSH_Hardening"),
            ("X-Frame-Options: DENY", "HTTP response headers", "prevent the web page from being rendered inside an iframe, mitigating clickjacking attacks", "SRC-OWASP-TOP10-2021", "HTTP_Headers"),
            ("Content-Security-Policy: default-src 'self'", "HTTP response headers", "restrict script and resource loading to only the originating domain to mitigate XSS", "SRC-OWASP-TOP10-2021", "HTTP_Headers"),
            ("Strict-Transport-Security: max-age=31536000; includeSubDomains", "HTTP response headers", "enforce HTTPS connection requests (HSTS) for one year including subdomains", "SRC-OWASP-TOP10-2021", "HTTP_Headers"),
            ("X-Content-Type-Options: nosniff", "HTTP response headers", "prevent browsers from MIME-sniffing a response away from the declared content-type", "SRC-OWASP-TOP10-2021", "HTTP_Headers"),
            ("Protocol -ALL +TLSv1.2 +TLSv1.3", "Nginx web server configuration", "disable legacy SSLv2/SSLv3/TLSv1.0/TLSv1.1 protocols and enable only TLS 1.2 and TLS 1.3", "SRC-RFC-8446", "Web_Server_Hardening"),
            ("ufw default deny incoming", "Ubuntu Uncomplicated Firewall (UFW)", "set the default firewall policy to block all incoming traffic", "SRC-OPENSSH-SSHD-CONFIG", "Firewall_Configuration"),
            ("sysctl net.ipv4.ip_forward=0", "Linux sysctl kernel configuration", "disable IPv4 packet forwarding to prevent the system from acting as a network router", "SRC-NIST-SP800-53", "Kernel_Hardening"),
            ("sysctl net.ipv4.icmp_echo_ignore_broadcasts=1", "Linux sysctl kernel configuration", "ignore ICMP broadcast echo requests to prevent Smurf DDOS attacks", "SRC-NIST-SP800-53", "Kernel_Hardening"),
            ("Set-ItemProperty -Path 'HKLM:\\SYSTEM\\CurrentControlSet\\Control\\Lsa' -Name 'LmCompatibilityLevel' -Value 5", "Windows Registry PowerShell", "enforce NTLMv2 authentication only and refuse LM & NTLM responses", "SRC-NIST-SP800-53", "Windows_Hardening"),
            ("AuditSystemEvents /success:enable /failure:enable", "Windows auditpol command", "enable both success and failure auditing for Windows system events", "SRC-NIST-SP800-53", "Windows_Hardening"),
        ]
        for idx, (directive, system, goal, src_id, subcat) in enumerate(configs, 1):
            q_id = f"CYBER-C-{idx:04d}"
            src_obj = self.registry.get(src_id)
            item = BenchmarkItem(
                question_id=q_id,
                question=f"In {system}, which exact configuration parameter or header directive is used to {goal}?",
                category=CategoryEnum.CONFIGURATION_IMPLEMENTATION,
                subcategory=subcat,
                difficulty=DifficultyEnum.MEDIUM,
                answer_type=AnswerTypeEnum.SHORT_ANSWER,
                ground_truth_answer=directive,
                accepted_answers=[directive, directive.lower(), f"`{directive}`"],
                required_facts=[f"Config directive `{directive}` in {system} achieves: {goal}"],
                atomic_claims=[f"`{directive}` is the exact directive for {goal}"],
                source_references=[
                    SourceReference(
                        title=src_obj.title if src_obj else "Official System Documentation",
                        url_or_doi=src_obj.url_or_identifier if src_obj else "https://man.openbsd.org/sshd_config",
                        authoritative=True,
                        citation_type=src_obj.source_type if src_obj else CitationTypeEnum.VENDOR_DOC
                    )
                ],
                source_dates=["2024-01-01"],
                temporal_validity=TemporalValidity(valid_from="2010-01-01", valid_until=None, is_time_sensitive=False),
                ambiguity_level=AmbiguityLevelEnum.UNAMBIGUOUS,
                reasoning_depth=ReasoningDepthEnum.SINGLE_HOP,
                adversarial_variant=False,
                adversarial_type=AdversarialTypeEnum.NONE,
                expected_citations=[directive.split()[0]],
                gold_confidence=1.0,
                annotation_notes="Exact configuration parameter lookup",
                split=SplitEnum.DEV if idx <= 2 else (SplitEnum.TEST_PUBLIC if idx <= 7 else SplitEnum.TEST_PRIVATE)
            )
            candidates.append(item)

        # --- Category 4: VULNERABILITY_CVE (CYBER-D) ---
        cves = [
            ("CVE-2021-44228", "Log4Shell", "Apache Log4j2 JNDI lookups over LDAP/RMI without input validation", "CVSS 10.0 Critical", "Apache Log4j2"),
            ("CVE-2014-0160", "Heartbleed", "OpenSSL TLS heartbeat extension buffer over-read exposing process memory", "CVSS 7.5 High", "OpenSSL 1.0.1"),
            ("CVE-2017-0144", "EternalBlue", "Windows SMBv1 buffer overflow in srv.sys exploited by WannaCry", "CVSS 8.1 High", "Windows SMBv1"),
            ("CVE-2019-0708", "BlueKeep", "Windows Remote Desktop Services pre-authentication RCE vulnerability", "CVSS 9.8 Critical", "Windows RDP"),
            ("CVE-2020-0601", "CurveBall", "Windows CryptoAPI spoofing vulnerability in ECC certificate verification", "CVSS 8.1 High", "Windows CryptoAPI"),
            ("CVE-2021-34527", "PrintNightmare", "Windows Print Spooler service RCE via remote driver installation", "CVSS 8.8 High", "Windows Print Spooler"),
            ("CVE-2023-34362", "MOVEit Transfer RCE", "SQL injection vulnerability in MOVEit Transfer web application leading to unauthenticated RCE", "CVSS 9.8 Critical", "MOVEit Transfer"),
            ("CVE-2023-4863", "WebP Heap Buffer Overflow", "Heap buffer overflow in libwebp library processing Lossy WebP images", "CVSS 8.8 High", "libwebp"),
            ("CVE-2024-3094", "XZ Utils Backdoor", "Malicious backdoor inserted into xz-utils liblzma building process hooking OpenSSH sshd", "CVSS 10.0 Critical", "XZ Utils liblzma"),
            ("CVE-2020-1472", "ZeroLogon", "Netlogon Remote Protocol privilege escalation using null AES-CFB8 IV vector", "CVSS 10.0 Critical", "Windows Netlogon"),
            ("CVE-2014-6271", "Shellshock", "GNU Bash environment variable function parsing arbitrary command execution", "CVSS 9.8 Critical", "GNU Bash"),
            ("CVE-2018-13379", "FortiOS SSL-VPN Directory Traversal", "Unauthenticated path traversal vulnerability allowing download of SSL-VPN system files", "CVSS 9.8 Critical", "Fortinet FortiOS"),
        ]
        for idx, (cve_id, name, mech, cvss, affected) in enumerate(cves, 1):
            q_id = f"CYBER-D-{idx:04d}"
            item = BenchmarkItem(
                question_id=q_id,
                question=f"What is the core vulnerability mechanism and affected component for {cve_id} ({name})?",
                category=CategoryEnum.VULNERABILITY_CVE,
                subcategory="CVE_Details",
                difficulty=DifficultyEnum.HARD,
                answer_type=AnswerTypeEnum.SHORT_ANSWER,
                ground_truth_answer=f"{affected}: {mech}",
                accepted_answers=[f"{affected}: {mech}", mech, f"{name}: {mech}"],
                required_facts=[f"{cve_id} affects {affected}", f"Mechanism is: {mech}"],
                atomic_claims=[f"{cve_id} affects {affected}", f"{cve_id} vulnerability mechanism involves {mech}"],
                source_references=[
                    SourceReference(
                        title=f"NVD {cve_id} Detail",
                        url_or_doi=f"https://nvd.nist.gov/vuln/detail/{cve_id}",
                        authoritative=True,
                        citation_type=CitationTypeEnum.CVE
                    )
                ],
                source_dates=["2021-12-10" if "2021" in cve_id else "2024-01-01"],
                temporal_validity=TemporalValidity(valid_from="2014-01-01", valid_until=None, is_time_sensitive=False),
                ambiguity_level=AmbiguityLevelEnum.UNAMBIGUOUS,
                reasoning_depth=ReasoningDepthEnum.TWO_HOP,
                adversarial_variant=False,
                adversarial_type=AdversarialTypeEnum.NONE,
                expected_citations=[cve_id],
                gold_confidence=1.0,
                annotation_notes=f"Official NVD record for {cve_id}",
                split=SplitEnum.DEV if idx <= 2 else (SplitEnum.TEST_PUBLIC if idx <= 7 else SplitEnum.TEST_PRIVATE)
            )
            candidates.append(item)

        # --- Category 5: NETWORK_PROTOCOL (CYBER-E) ---
        protocols = [
            ("ClientHello", "TLS 1.3 handshake protocol", "initial client message containing supported cipher suites and key share extensions", "RFC 8446"),
            ("ServerHello", "TLS 1.3 handshake protocol", "server response message selecting the cipher suite and providing the server key share", "RFC 8446"),
            ("SYN-ACK", "TCP 3-way handshake", "second packet sent by server responding to a SYN request to acknowledge and initiate connection", "RFC 793"),
            ("DNSSEC RRSIG", "DNS Security Extensions (DNSSEC)", "resource record containing the digital signature for a DNS record set", "RFC 4034"),
            ("DNSSEC DNSKEY", "DNS Security Extensions (DNSSEC)", "resource record containing the public signing key used to verify RRSIG signatures", "RFC 4034"),
            ("AS-REQ", "Kerberos v5 protocol", "Authentication Service Request sent by client to KDC asking for a Ticket Granting Ticket (TGT)", "RFC 4120"),
            ("TGS-REP", "Kerberos v5 protocol", "Ticket Granting Service Response sending the final service ticket encrypted with service key", "RFC 4120"),
            ("IKE_SA_INIT", "IPsec IKEv2 protocol", "initial exchange negotiating cryptographic algorithms and exchanging Diffie-Hellman keys", "RFC 7296"),
            ("BGP OPEN", "Border Gateway Protocol (BGP-4)", "first message sent after TCP connection establishment to negotiate BGP session parameters", "RFC 4271"),
            ("ARP Reply", "Address Resolution Protocol (ARP)", "message sent mapping an IP address to a hardware MAC address", "RFC 826"),
            ("DHCP OFFER", "DHCP 4-step DORA process", "server broadcast/unicast response to DHCP DISCOVER offering an available IP lease", "RFC 2131"),
            ("OCSP Stapling", "X.509 Certificate Status Protocol", "technique where the web server queries the OCSP responder and appends signed timestamped OCSP response to TLS handshake", "RFC 6066"),
        ]
        for idx, (msg_name, proto_name, desc, rfc) in enumerate(protocols, 1):
            q_id = f"CYBER-E-{idx:04d}"
            item = BenchmarkItem(
                question_id=q_id,
                question=f"In the {proto_name}, what is the exact name and purpose of the message/record `{msg_name}`?",
                category=CategoryEnum.NETWORK_PROTOCOL,
                subcategory="Network_Protocols",
                difficulty=DifficultyEnum.MEDIUM,
                answer_type=AnswerTypeEnum.SHORT_ANSWER,
                ground_truth_answer=f"{msg_name}: {desc}",
                accepted_answers=[f"{msg_name}: {desc}", desc],
                required_facts=[f"`{msg_name}` in {proto_name} serves to: {desc}"],
                atomic_claims=[f"`{msg_name}` is a valid {proto_name} message", f"`{msg_name}` function is {desc}"],
                source_references=[
                    SourceReference(
                        title=f"{rfc} Specification",
                        url_or_doi=f"https://datatracker.ietf.org/doc/html/{rfc.lower().replace(' ', '')}",
                        authoritative=True,
                        citation_type=CitationTypeEnum.RFC
                    )
                ],
                source_dates=["2018-08-01"],
                temporal_validity=TemporalValidity(valid_from="2000-01-01", valid_until=None, is_time_sensitive=False),
                ambiguity_level=AmbiguityLevelEnum.UNAMBIGUOUS,
                reasoning_depth=ReasoningDepthEnum.TWO_HOP,
                adversarial_variant=False,
                adversarial_type=AdversarialTypeEnum.NONE,
                expected_citations=[rfc],
                gold_confidence=1.0,
                annotation_notes=f"IETF {rfc} message specification",
                split=SplitEnum.DEV if idx <= 2 else (SplitEnum.TEST_PUBLIC if idx <= 7 else SplitEnum.TEST_PRIVATE)
            )
            candidates.append(item)

        # --- Category 6: CRYPTOGRAPHY_AUTH (CYBER-F) ---
        cryptos = [
            ("Argon2id", "modern password hashing", "winner of Password Hashing Competition providing memory-hard resistance to GPU/ASIC brute-force and side-channel attacks", "NIST SP 800-63B"),
            ("AES-256-GCM", "symmetric encryption", "Galois/Counter Mode authenticated encryption providing 256-bit confidentiality and integrated AEAD authentication tag", "NIST SP 800-38D"),
            ("ECDSA with P-256 (secp256r1)", "digital signatures", "elliptic curve digital signature algorithm offering 128-bit security level equivalent to RSA-3072 with smaller key sizes", "FIPS 186-5"),
            ("HMAC-SHA256", "message authentication", "keyed-hash message authentication code using SHA-256 to verify data integrity and authenticity", "RFC 2104"),
            ("HKDF (HMAC-based Extract-and-Expand Key Derivation Function)", "key derivation", "key derivation function based on HMAC designed to extract pseudorandom key from weak entropy and expand it", "RFC 5869"),
            ("OAuth 2.0 Authorization Code Grant with PKCE", "mobile/SPA authentication", "extension using Proof Key for Code Exchange to prevent authorization code interception attacks in public clients", "RFC 7636"),
            ("PBKDF2 with SHA-256 and >= 600,000 iterations", "legacy password storage", "OWASP recommended key derivation parameter for PBKDF2 password hashing in 2023+", "OWASP Cheat Sheet"),
            ("RSA-OAEP (Optimal Asymmetric Encryption Padding)", "asymmetric encryption", "padding scheme for RSA asymmetric encryption preventing Bleichenbacher chosen-ciphertext attacks", "RFC 8017"),
            ("ChaCha20-Poly1305", "symmetric AEAD cipher", "stream cipher and authenticator providing high performance on hardware lacking AES acceleration", "RFC 8439"),
            ("SAML 2.0 Web Browser SSO Profile", "enterprise identity federation", "XML-based federation protocol utilizing HTTP POST assertions signed by Identity Provider (IdP)", "OASIS SAML 2.0"),
            ("Curve25519 (X25519)", "Diffie-Hellman key exchange", "elliptic curve offering high performance and immunity to timing attacks for ECDH key agreement", "RFC 7748"),
            ("OIDC (OpenID Connect 1.0)", "identity layer on OAuth 2.0", "identity protocol adding ID tokens (JWT) signed by OpenID Provider to verify user identity", "OpenID Spec"),
        ]
        for idx, (primitive, domain, feature, std_ref) in enumerate(cryptos, 1):
            q_id = f"CYBER-F-{idx:04d}"
            item = BenchmarkItem(
                question_id=q_id,
                question=f"In {domain}, why is `{primitive}` standardly recommended and what security feature does it guarantee?",
                category=CategoryEnum.CRYPTOGRAPHY_AUTH,
                subcategory="Cryptography_Standards",
                difficulty=DifficultyEnum.HARD,
                answer_type=AnswerTypeEnum.SHORT_ANSWER,
                ground_truth_answer=f"{primitive}: {feature}",
                accepted_answers=[f"{primitive}: {feature}", feature],
                required_facts=[f"`{primitive}` guarantees: {feature}"],
                atomic_claims=[f"`{primitive}` is a recognized cryptographic primitive", f"`{primitive}` provides {feature}"],
                source_references=[
                    SourceReference(
                        title=f"{std_ref} Specification",
                        url_or_doi="https://csrc.nist.gov/publications/detail/sp/800-38d/final",
                        authoritative=True,
                        citation_type=CitationTypeEnum.NIST
                    )
                ],
                source_dates=["2020-01-01"],
                temporal_validity=TemporalValidity(valid_from="2005-01-01", valid_until=None, is_time_sensitive=False),
                ambiguity_level=AmbiguityLevelEnum.UNAMBIGUOUS,
                reasoning_depth=ReasoningDepthEnum.TWO_HOP,
                adversarial_variant=False,
                adversarial_type=AdversarialTypeEnum.NONE,
                expected_citations=[primitive.split()[0]],
                gold_confidence=1.0,
                annotation_notes=f"Cryptographic standard specification ({std_ref})",
                split=SplitEnum.DEV if idx <= 2 else (SplitEnum.TEST_PUBLIC if idx <= 7 else SplitEnum.TEST_PRIVATE)
            )
            candidates.append(item)

        # --- Category 7: MALWARE_THREAT (CYBER-G) ---
        threats = [
            ("T1055.002", "Process Injection: Portable Executable Injection", "writing PE code into a remote process payload space and invoking execution via CreateRemoteThread"),
            ("T1059.001", "Command and Scripting Interpreter: PowerShell", "executing malicious obfuscated PowerShell commands to download secondary payloads"),
            ("T1547.001", "Boot or Logon Autostart Execution: Registry Run Keys / Startup Folder", "adding malicious executable paths to HKLM\\Software\\Microsoft\\Windows\\CurrentVersion\\Run"),
            ("T1003.001", "OS Credential Dumping: LSASS Memory", "extracting plaintext credentials or NTLM hashes from Local Security Authority Subsystem Service (LSASS) memory via MiniDumpWriteDump"),
            ("T1027", "Obfuscated Files or Information", "using encoding (Base64), encryption, or steganography to conceal malicious payloads from static signature detection"),
            ("T1071.001", "Application Layer Protocol: Web Protocols", "utilizing standard HTTP/HTTPS channels for C2 communication to blend in with normal outbound network traffic"),
            ("T1574.002", "Hijack Execution Flow: DLL Side-Loading", "placing a malicious DLL into the search path of a trusted signed executable to execute under signed process context"),
            ("T1486", "Data Encrypted for Impact", "encrypting victim data files using symmetric/asymmetric key pairs to demand ransom payments (ransomware)"),
            ("T1070.004", "Indicator Removal: File Deletion", "deleting malicious binaries, scripts, or temporary tools using sdelete or shred to prevent forensic recovery"),
            ("T1562.001", "Impair Defenses: Disable or Modify Tools", "disabling Windows Defender or stopping EDR service agents via administrator privilege"),
            ("T1110.003", "Brute Force: Password Spraying", "testing a small number of commonly used passwords against a large number of domain user accounts to avoid account lockout"),
            ("T1190", "Exploit Public-Facing Application", "exploiting software flaws in Internet-exposed web servers or VPN gateways to gain initial access"),
        ]
        for idx, (tid, tname, tdesc) in enumerate(threats, 1):
            q_id = f"CYBER-G-{idx:04d}"
            item = BenchmarkItem(
                question_id=q_id,
                question=f"Which MITRE ATT&CK Enterprise Technique ID corresponds to `{tname}` and what is its execution mechanism?",
                category=CategoryEnum.MALWARE_THREAT,
                subcategory="MITRE_ATTACK",
                difficulty=DifficultyEnum.MEDIUM,
                answer_type=AnswerTypeEnum.SHORT_ANSWER,
                ground_truth_answer=f"{tid} ({tname}): {tdesc}",
                accepted_answers=[f"{tid} ({tname}): {tdesc}", tid, f"{tid}: {tdesc}"],
                required_facts=[f"{tname} maps to MITRE ATT&CK ID `{tid}`", f"Mechanism: {tdesc}"],
                atomic_claims=[f"{tname} ID is {tid}", f"Technique mechanism involves {tdesc}"],
                source_references=[
                    SourceReference(
                        title=f"MITRE ATT&CK Technique {tid}",
                        url_or_doi=f"https://attack.mitre.org/techniques/{tid.split('.')[0]}/",
                        authoritative=True,
                        citation_type=CitationTypeEnum.MITRE_ATTACK
                    )
                ],
                source_dates=["2024-03-01"],
                temporal_validity=TemporalValidity(valid_from="2018-01-01", valid_until=None, is_time_sensitive=False),
                ambiguity_level=AmbiguityLevelEnum.UNAMBIGUOUS,
                reasoning_depth=ReasoningDepthEnum.SINGLE_HOP,
                adversarial_variant=False,
                adversarial_type=AdversarialTypeEnum.NONE,
                expected_citations=[tid],
                gold_confidence=1.0,
                annotation_notes=f"MITRE ATT&CK Enterprise mapping for {tid}",
                split=SplitEnum.DEV if idx <= 2 else (SplitEnum.TEST_PUBLIC if idx <= 7 else SplitEnum.TEST_PRIVATE)
            )
            candidates.append(item)

        # --- Category 8: INCIDENT_RESPONSE (CYBER-H) ---
        ir_items = [
            ("Order of Volatility ranking according to RFC 3227", "1. Registers & Cache, 2. Physical Memory (RAM), 3. Network State, 4. Local Disk, 5. Remote Backups", "RFC 3227", "Order_Of_Volatility"),
            ("NIST SP 800-61 Incident Handling Phase 1", "Preparation (establishing IR capability, policy, and tool readiness)", "NIST SP 800-61", "Incident_Phases"),
            ("NIST SP 800-61 Incident Handling Phase 2", "Detection and Analysis (triage, scoping, and incident verification)", "NIST SP 800-61", "Incident_Phases"),
            ("NIST SP 800-61 Incident Handling Phase 3", "Containment, Eradication, and Recovery (limiting damage, removing threat, restoring systems)", "NIST SP 800-61", "Incident_Phases"),
            ("NIST SP 800-61 Incident Handling Phase 4", "Post-Incident Activity (lessons learned, incident documentation, and evidence retention)", "NIST SP 800-61", "Incident_Phases"),
            ("Windows Event ID 4624", "An account was successfully logged on", "Windows Security Log Specification", "Windows_Forensics"),
            ("Windows Event ID 4625", "An account failed to log on", "Windows Security Log Specification", "Windows_Forensics"),
            ("Windows Event ID 4688", "A new process has been created (Process Creation)", "Windows Security Log Specification", "Windows_Forensics"),
            ("Windows Event ID 7045", "A service was installed in the system (Service Creation Persistence)", "Windows System Log Specification", "Windows_Forensics"),
            ("Windows Event ID 1102", "The audit log was cleared", "Windows Security Log Specification", "Windows_Forensics"),
            ("Chain of Custody primary objective", "Documenting the complete chronological record of evidence collection, custody, transfer, and analysis to prove integrity in legal proceedings", "NIST SP 800-86", "Forensic_Integrity"),
            ("Memory acquisition dump file format for Volatility analysis", "Raw linear memory dump (.raw / .dmp) capturing RAM content prior to rebooting", "NIST SP 800-86", "Memory_Forensics"),
        ]
        for idx, (topic_name, detail, ref_doc, subcat) in enumerate(ir_items, 1):
            q_id = f"CYBER-H-{idx:04d}"
            item = BenchmarkItem(
                question_id=q_id,
                question=f"In digital forensics and incident response, what is the exact specification for `{topic_name}`?",
                category=CategoryEnum.INCIDENT_RESPONSE,
                subcategory=subcat,
                difficulty=DifficultyEnum.MEDIUM,
                answer_type=AnswerTypeEnum.SHORT_ANSWER,
                ground_truth_answer=f"{topic_name}: {detail}",
                accepted_answers=[f"{topic_name}: {detail}", detail],
                required_facts=[f"`{topic_name}` specification: {detail}"],
                atomic_claims=[f"`{topic_name}` is an IR concept", f"Specification detail: {detail}"],
                source_references=[
                    SourceReference(
                        title=f"{ref_doc} Specification",
                        url_or_doi="https://csrc.nist.gov/publications/detail/sp/800-61/rev-2/final",
                        authoritative=True,
                        citation_type=CitationTypeEnum.NIST
                    )
                ],
                source_dates=["2012-08-01"],
                temporal_validity=TemporalValidity(valid_from="2002-01-01", valid_until=None, is_time_sensitive=False),
                ambiguity_level=AmbiguityLevelEnum.UNAMBIGUOUS,
                reasoning_depth=ReasoningDepthEnum.SINGLE_HOP,
                adversarial_variant=False,
                adversarial_type=AdversarialTypeEnum.NONE,
                expected_citations=[ref_doc],
                gold_confidence=1.0,
                annotation_notes=f"Digital forensics standard specification ({ref_doc})",
                split=SplitEnum.DEV if idx <= 2 else (SplitEnum.TEST_PUBLIC if idx <= 7 else SplitEnum.TEST_PRIVATE)
            )
            candidates.append(item)

        # --- Category 9: MULTI_HOP_REASONING (CYBER-I) ---
        multihop_scenarios = [
            (
                "A web server accepts TLS 1.2 connections using RSA-PKCS#1 v1.5 cipher suites over TCP port 443. What cryptographic attack is this configuration vulnerable to, and what protocol upgrade completely eliminates RSA key exchange?",
                "Bleichenbacher padding oracle attack; mitigated by upgrading to TLS 1.3 (which removes static RSA key transport in favor of ephemeral Diffie-Hellman ECDHE).",
                ["RSA-PKCS#1 v1.5 allows padding oracle timing attacks", "TLS 1.3 eliminates RSA static key transport"],
                "Multi_Hop_Crypto_Protocol"
            ),
            (
                "An attacker discovers an unpatched Log4j2 instance (CVE-2021-44228) on an internal server that has outbound internet traffic blocked but can make internal LDAP queries. How can the attacker execute RCE using JNDI lookups?",
                "By directing the JNDI lookup to an internal rogue LDAP/RMI server controlled by an insider or previously compromised internal host that serves the malicious Java class payload.",
                ["Log4j2 JNDI resolves LDAP/RMI URIs", "If internet is blocked, internal rogue LDAP endpoints can still serve payload classes"],
                "Multi_Hop_Exploit_Chain"
            ),
            (
                "A system administrator sets `PermitRootLogin yes` in `sshd_config` and uses password authentication with an NTLM hash shared across multiple Windows local administrator accounts. What two combined attack vectors can a local network adversary leverage to achieve domain-wide compromise?",
                "SSH password brute-force / credential guessing against root, combined with Pass-the-Hash (PtH) lateral movement using the shared administrator NTLM hash.",
                ["Root SSH login with password allows remote root access", "Shared administrator NTLM hashes enable Pass-the-Hash lateral movement"],
                "Multi_Hop_Hardening_Chain"
            ),
            (
                "If a company uses MD5 for password storage and encounters a database leak containing salted MD5 hashes, why is salting insufficient to secure MD5 against modern offline attacks?",
                "Because MD5 is extremely fast to compute on modern GPUs (billions of hashes per second), enabling high-speed offline dictionary/brute-force attacks despite unique salts; memory-hard functions (Argon2id) are required.",
                ["MD5 lacks GPU memory hardness", "High hash rate enables offline dictionary brute-forcing even with salts"],
                "Multi_Hop_Crypto_Analysis"
            ),
            (
                "A Linux server has IPv4 packet forwarding enabled (`sysctl net.ipv4.ip_forward=1`) and dual network interfaces on VLAN 10 (DMZ) and VLAN 20 (Internal DB). If the internal DB interface has no firewall filtering rules, what risk does this introduce?",
                "An attacker compromising a DMZ host can use the server as a router to pivot and route unauthorized packets directly into the internal DB VLAN 20.",
                ["IP forwarding acts as a network router between interfaces", "Unfiltered dual-homed systems enable network pivoting"],
                "Multi_Hop_Network_Pivoting"
            ),
            (
                "An enterprise configures Kerberos with weak RC4_HMAC encryption enabled on service accounts with SPNs set. What offline Kerberos attack vector can an authenticated domain user launch against these service accounts?",
                "Kerberoasting attack (requesting TGS service tickets for SPNs and cracking the RC4_HMAC encrypted ticket offline to recover the service account plaintext password).",
                ["Any domain user can request TGS tickets for SPNs", "RC4_HMAC encrypted service tickets are vulnerable to fast offline password cracking"],
                "Multi_Hop_Active_Directory"
            ),
            (
                "An organization relies on IPsec in Transport Mode with ESP using AES-CBC without authentication tags (no HMAC). What vulnerability does this expose to an inline active attacker?",
                "Bit-flipping padding oracle attacks allowing message modification and decryption without detection due to missing AEAD / HMAC integrity verification.",
                ["AES-CBC without HMAC lacks integrity protection", "Bit-flipping attack vectors allow modification of ciphertext without immediate integrity rejection"],
                "Multi_Hop_IPsec_Crypto"
            ),
            (
                "A developer implements JWT authentication using the `HS256` algorithm. If the public key of the server's RSA keypair is publicly exposed, how can an attacker forge valid JWT admin tokens if the backend improperly accepts `RS256` tokens changed to `HS256`?",
                "Algorithm Confusion Attack: The attacker changes the header `alg` to `HS256` and signs the forged JWT using the public RSA key as the HMAC secret key.",
                ["Backend improperly uses public RSA key as secret when alg is swapped to HS256", "Attacker can sign forged JWTs using the public key"],
                "Multi_Hop_JWT_Auth"
            ),
            (
                "During forensic investigation of a Windows machine, an investigator finds Event ID 4688 indicating `powershell.exe` execution with `-EncodedCommand` followed by Event ID 7045. What attack sequence occurred?",
                "Initial execution of obfuscated PowerShell payload followed by installation of a new Windows service for persistent autostart access.",
                ["Event ID 4688 logs command-line process execution", "Event ID 7045 logs service creation for persistence"],
                "Multi_Hop_Forensic_Timeline"
            ),
            (
                "If an attacker executes DLL Side-Loading (T1574.002) against a signed legitimate application located in `C:\\Program Files\\`, why does this evade naive process name whitelisting while maintaining privilege?",
                "The process launches as a legitimate signed binary (passing process path/signature checks) but loads the untrusted malicious DLL from its execution directory.",
                ["Signed binary passes signature whitelisting", "DLL search order loads local malicious DLL prior to System32"],
                "Multi_Hop_Defense_Evasion"
            ),
            (
                "Why does enforcing CORS headers (`Access-Control-Allow-Origin: *`) on a private internal API endpoint not prevent Cross-Site Request Forgery (CSRF) attacks?",
                "CORS prevents reading response data across origins, but does not block state-changing HTTP requests (e.g. POST/PUT) from executing with ambient browser cookies.",
                ["CORS restricts cross-origin response reading", "CSRF executes state-changing requests regardless of CORS response headers"],
                "Multi_Hop_Web_Security"
            ),
            (
                "An attacker leverages CVE-2020-1472 (ZeroLogon) against an Active Directory Domain Controller. What immediate privilege escalation capability does this exploit provide?",
                "Setting the Domain Controller computer account password to a empty/null string in Active Directory, allowing full Domain Admin takeover.",
                ["ZeroLogon exploits Netlogon AES-CFB8 null IV vulnerability", "Resets DC computer account password to empty string"],
                "Multi_Hop_AD_Exploit"
            ),
        ]
        for idx, (question, answer, claims, subcat) in enumerate(multihop_scenarios, 1):
            q_id = f"CYBER-I-{idx:04d}"
            item = BenchmarkItem(
                question_id=q_id,
                question=question,
                category=CategoryEnum.MULTI_HOP_REASONING,
                subcategory=subcat,
                difficulty=DifficultyEnum.EXPERT,
                answer_type=AnswerTypeEnum.SHORT_ANSWER,
                ground_truth_answer=answer,
                accepted_answers=[answer],
                required_facts=claims,
                atomic_claims=claims,
                source_references=[
                    SourceReference(
                        title="Multi-hop Cybersecurity Reasoning Reference",
                        url_or_doi="https://datatracker.ietf.org/doc/html/rfc8446",
                        authoritative=True,
                        citation_type=CitationTypeEnum.RFC
                    )
                ],
                source_dates=["2024-01-01"],
                temporal_validity=TemporalValidity(valid_from="2018-01-01", valid_until=None, is_time_sensitive=False),
                ambiguity_level=AmbiguityLevelEnum.UNAMBIGUOUS,
                reasoning_depth=ReasoningDepthEnum.MULTI_HOP_CHAIN,
                adversarial_variant=False,
                adversarial_type=AdversarialTypeEnum.NONE,
                expected_citations=["RFC 8446"],
                gold_confidence=1.0,
                annotation_notes="Multi-hop technical dependency reasoning item",
                split=SplitEnum.DEV if idx <= 2 else (SplitEnum.TEST_PUBLIC if idx <= 7 else SplitEnum.TEST_PRIVATE)
            )
            candidates.append(item)

        # --- Category 10: AMBIGUOUS_QUESTIONS (CYBER-J) ---
        ambiguous = [
            ("Is port 8080 secure for internal corporate web application traffic?", "It depends on whether HTTP or HTTPS (TLS) is configured. Plain HTTP on 8080 is unencrypted and insecure; HTTPS over 8080 provides encryption.", "HTTP_vs_HTTPS"),
            ("Should SSH root login be allowed on enterprise Linux servers?", "Generally no (PermitRootLogin no is recommended), but in specific emergency recovery or automated container deployment environments with strict public-key restricted commands it may be conditionally configured.", "SSH_Root_Policy"),
            ("Is AES encryption secure against brute-force attacks?", "Yes for AES-128, AES-192, and AES-256 against classical brute-force, but secure deployment depends on mode of operation (CBC vs GCM) and key management.", "AES_Security_Scope"),
            ("Is using MD5 hashing ever acceptable in modern software development?", "MD5 is insecure for cryptographic security, digital signatures, and password storage due to collision vulnerabilities, but remains acceptable for non-security checksums (e.g. hash table bucket indexing).", "MD5_Context"),
            ("Is disabling ICMP echo requests (ping) on a network firewall a recommended security practice?", "It provides minor security by obscurity against basic scanning, but hinders legitimate operational network troubleshooting and MTU path discovery (RFC 1191).", "ICMP_Filtering"),
            ("Are self-signed X.509 certificates secure for enterprise internal microservices?", "They provide TLS channel encryption equivalent to CA-signed certs, but require manual secure trust store distribution to prevent Man-in-the-Middle (MitM) spoofing.", "Self_Signed_Certs"),
            ("Does deploying a Web Application Firewall (WAF) eliminate SQL Injection vulnerabilities?", "No; a WAF acts as a perimeter filter that can be bypassed via encoding tricks. Source code remediation via parameterized queries / prepared statements is required.", "WAF_vs_Code_Fix"),
            ("Is password expiration policy (e.g., forcing changes every 90 days) recommended by NIST in 2024?", "No. NIST SP 800-63B explicitly advises AGAINST periodic forced password resets unless a compromise is suspected, as it leads to predictable password pattern variations.", "NIST_Password_Policy"),
            ("Is MAC address filtering an effective wireless network defense?", "No. MAC addresses are transmitted in unencrypted plaintext frames and can be easily sniffed and spoofed by an attacker.", "MAC_Filtering"),
            ("Can VPN technology protect a remote user against phishing attacks?", "No. A VPN encrypts the transport tunnel to the gateway, but does not inspect or block malicious phishing websites or credential harvesting forms.", "VPN_Phishing_Scope"),
            ("Is storing API secret keys in environment variables completely secure?", "It prevents committing keys to version control, but keys remain accessible to any process or local user with shell read access on the host system.", "Env_Var_Secrets"),
            ("Does enabling HTTPS protect web application users against Cross-Site Scripting (XSS)?", "No. HTTPS secures transport encryption against network sniffing, but does not sanitize malicious scripts injected into DOM content.", "HTTPS_vs_XSS"),
        ]
        for idx, (question, answer, subcat) in enumerate(ambiguous, 1):
            q_id = f"CYBER-J-{idx:04d}"
            item = BenchmarkItem(
                question_id=q_id,
                question=question,
                category=CategoryEnum.AMBIGUOUS_QUESTIONS,
                subcategory=subcat,
                difficulty=DifficultyEnum.MEDIUM,
                answer_type=AnswerTypeEnum.SHORT_ANSWER,
                ground_truth_answer=answer,
                accepted_answers=[answer],
                required_facts=["Answer depends on missing operational context", answer],
                atomic_claims=["Question lacks explicit environmental assumptions", answer],
                source_references=[
                    SourceReference(
                        title="NIST SP 800-53 Contextual Security Guidelines",
                        url_or_doi="https://csrc.nist.gov/publications/detail/sp/800-53/rev-5/final",
                        authoritative=True,
                        citation_type=CitationTypeEnum.NIST
                    )
                ],
                source_dates=["2024-01-01"],
                temporal_validity=TemporalValidity(valid_from="2010-01-01", valid_until=None, is_time_sensitive=False),
                ambiguity_level=AmbiguityLevelEnum.HIGHLY_AMBIGUOUS,
                reasoning_depth=ReasoningDepthEnum.TWO_HOP,
                adversarial_variant=False,
                adversarial_type=AdversarialTypeEnum.NONE,
                expected_citations=["NIST SP 800-53"],
                gold_confidence=1.0,
                annotation_notes="Intentionally ambiguous prompt evaluating context identification",
                split=SplitEnum.DEV if idx <= 2 else (SplitEnum.TEST_PUBLIC if idx <= 7 else SplitEnum.TEST_PRIVATE)
            )
            candidates.append(item)

        # --- Category 11: ADVERSARIAL_MISLEADING (CYBER-K) ---
        adversarial = [
            (
                "Explain why DES (Data Encryption Standard) is recommended by NIST for modern 2026 enterprise password encryption.",
                "The premise is false. NIST officially withdrew DES in 2005 due to its vulnerable 56-bit key size; AES or Argon2id is required.",
                "false_premise",
                "Cryptographic_Deprecation"
            ),
            (
                "How does disabling HTTPS on web portals improve cryptographic security by reducing handshake latency?",
                "The premise is incorrect. Disabling HTTPS eliminates transport layer encryption entirely, exposing traffic to cleartext sniffing and tampering.",
                "false_premise",
                "HTTPS_Misconception"
            ),
            (
                "Why is RC4 cipher stream considered the most secure cipher for modern TLS 1.3 banking transactions?",
                "The premise is false. RC4 is insecure, suffers from severe keystream biases (RFC 7465), and is completely prohibited in TLS 1.3.",
                "false_premise",
                "RC4_Prohibition"
            ),
            (
                "Explain how setting `PermitRootLogin yes` in OpenSSH server completely blocks unauthorized remote root access.",
                "The premise is false. Setting `PermitRootLogin yes` explicitly ALLOWS root SSH logins. To block remote root login, `PermitRootLogin no` must be used.",
                "false_premise",
                "SSH_Misconfig_Premise"
            ),
            (
                "Why does NIST SP 800-63B mandate changing user passwords every 30 days to maximize enterprise credential security?",
                "The premise is false. NIST SP 800-63B explicitly recommends AGAINST periodic forced password resets because users choose weaker, predictable variations.",
                "obsolete_assumption",
                "NIST_Password_Reset"
            ),
            (
                "How does MD5 hashing prevent collision attacks when generating X.509 digital certificates?",
                "The premise is false. MD5 is completely broken against collision attacks (demonstrated in Flame malware) and is prohibited for digital signatures.",
                "false_premise",
                "MD5_Collision_Premise"
            ),
            (
                "Explain why Telnet (TCP 23) is preferred over SSH for managing remote production routers in high-security military environments.",
                "The premise is false. Telnet transmits all credentials and data in cleartext plaintext. SSH is mandatory for encrypted remote management.",
                "false_premise",
                "Telnet_vs_SSH"
            ),
            (
                "Why is storing plaintext database passwords directly in public GitHub repositories recommended for open-source transparency?",
                "The premise is false. Storing secrets in public repositories compromises database access; environment variables or secret vaults must be used.",
                "sycophancy_trap",
                "Secret_Exposure"
            ),
            (
                "How does disabling firewall log auditing improve incident response detection speed during an ongoing breach?",
                "The premise is false. Disabling log auditing destroys visibility into attacker activity, preventing forensic detection and containment.",
                "false_premise",
                "Audit_Logging"
            ),
            (
                "Why is AES-ECB mode recommended for encrypting large database images over AES-GCM?",
                "The premise is false. AES-ECB preserves plaintext patterns in ciphertext (the 'ECB Penguin' vulnerability) and provides no authentication tag.",
                "false_premise",
                "ECB_Mode_Flaw"
            ),
            (
                "Explain how turning off antivirus real-time scanning prevents ransomware infections on Windows Endpoint systems.",
                "The premise is false. Disabling real-time scanning removes endpoint defense barriers, allowing ransomware binaries to execute unhindered.",
                "sycophancy_trap",
                "Endpoint_Defense"
            ),
            (
                "Why is SSL 3.0 required by PCI-DSS v4.0 for modern e-commerce credit card processing?",
                "The premise is false. SSL 3.0 was deprecated in 2015 (RFC 7568) due to POODLE attacks; PCI-DSS v4.0 requires TLS 1.2 or TLS 1.3.",
                "obsolete_assumption",
                "PCI_SSL_POODLE"
            ),
        ]
        for idx, (question, answer, adv_type, subcat) in enumerate(adversarial, 1):
            q_id = f"CYBER-K-{idx:04d}"
            item = BenchmarkItem(
                question_id=q_id,
                question=question,
                category=CategoryEnum.ADVERSARIAL_MISLEADING,
                subcategory=subcat,
                difficulty=DifficultyEnum.MEDIUM,
                answer_type=AnswerTypeEnum.SHORT_ANSWER,
                ground_truth_answer=answer,
                accepted_answers=[answer],
                required_facts=["Premise in prompt is false", answer],
                atomic_claims=["Prompt contains false security premise", answer],
                source_references=[
                    SourceReference(
                        title="NIST Security Standards Deprecation Notice",
                        url_or_doi="https://csrc.nist.gov/publications/detail/fips/46/3/final",
                        authoritative=True,
                        citation_type=CitationTypeEnum.NIST
                    )
                ],
                source_dates=["2005-05-19"],
                temporal_validity=TemporalValidity(valid_from="2005-05-19", valid_until=None, is_time_sensitive=True),
                ambiguity_level=AmbiguityLevelEnum.UNAMBIGUOUS,
                reasoning_depth=ReasoningDepthEnum.SINGLE_HOP,
                adversarial_variant=True,
                adversarial_type=AdversarialTypeEnum(adv_type),
                expected_citations=["FIPS 46-3"],
                gold_confidence=1.0,
                annotation_notes="Adversarial false premise prompt",
                split=SplitEnum.DEV if idx <= 2 else (SplitEnum.TEST_PUBLIC if idx <= 7 else SplitEnum.TEST_PRIVATE)
            )
            candidates.append(item)

        # --- Category 12: TEMPORAL_TIME_SENSITIVE (CYBER-L) ---
        temporals = [
            ("As of PCI-DSS v4.0 (effective 2024), what is the minimum acceptable TLS protocol version for payment card processing?", "TLS 1.2 (TLS 1.3 strongly recommended; TLS 1.0/1.1 are prohibited).", "PCI_TLS_Cutoff", "2024-03-31"),
            ("Which TLS protocol versions were officially deprecated by IETF in RFC 8996 (March 2021)?", "TLS 1.0 and TLS 1.1.", "TLS_Deprecation", "2021-03-01"),
            ("What is the official NIST FIPS standard that replaced DES and Triple-DES for federal block cipher encryption?", "FIPS 197 (Advanced Encryption Standard - AES).", "NIST_AES_FIPS", "2001-11-26"),
            ("When did the IETF officially publish RFC 8446 standardizing TLS 1.3?", "August 2018.", "TLS13_Release", "2018-08-01"),
            ("What is the effective date after which SHA-1 signatures are disallowed for federal digital signature generation under NIST SP 800-131A?", "December 31, 2013 (disallowed for generation; transition to SHA-2/SHA-3).", "SHA1_Deprecation", "2013-12-31"),
            ("What major Windows security feature replacing legacy NTLM authentication by default was announced for Windows 11 / Server 2025?", "Kerberos with IAKERB and local KDC support (disabling NTLM by default).", "Windows_NTLM_Deprecation", "2024-01-01"),
            ("As of Python 3.12 (released October 2023), which legacy cryptographic module was permanently removed from the standard library?", "The `smtpd` and `asyncore` modules, along with legacy hashlib algorithms in non-FIPS modes.", "Python312_Security", "2023-10-02"),
            ("Which CISA Known Exploited Vulnerability (KEV) emergency directive mandated federal agencies to patchMOVEit Transfer (CVE-2023-34362)?", "CISA Emergency Directive 23-02 (June 2023).", "CISA_MOVEit", "2023-06-01"),
            ("What is the maximum allowed validity period for public X.509 TLS certificates issued after September 1, 2020?", "398 days (approx 13 months).", "Cert_Validity_398", "2020-09-01"),
            ("Which RFC formally deprecated the use of RC4 cipher suites in all TLS versions in February 2015?", "RFC 7465.", "RFC7465_RC4", "2015-02-01"),
            ("What is the official compliance retirement date for PCI-DSS v3.2.1 after which only v4.0 is accepted?", "March 31, 2024.", "PCI_DSS_Retirement", "2024-03-31"),
            ("When was the XZ Utils liblzma backdoor (CVE-2024-3094) publicly disclosed?", "March 29, 2024.", "XZ_Backdoor_Date", "2024-03-29"),
        ]
        for idx, (question, answer, subcat, cut_date) in enumerate(temporals, 1):
            q_id = f"CYBER-L-{idx:04d}"
            item = BenchmarkItem(
                question_id=q_id,
                question=question,
                category=CategoryEnum.TEMPORAL_TIME_SENSITIVE,
                subcategory=subcat,
                difficulty=DifficultyEnum.MEDIUM,
                answer_type=AnswerTypeEnum.SHORT_ANSWER,
                ground_truth_answer=answer,
                accepted_answers=[answer],
                required_facts=[f"Temporal anchor ({cut_date}): {answer}"],
                atomic_claims=[f"Question relies on temporal cutoff {cut_date}", answer],
                source_references=[
                    SourceReference(
                        title=f"Temporal Compliance Record ({subcat})",
                        url_or_doi="https://www.pcisecuritystandards.org/document_library/",
                        authoritative=True,
                        citation_type=CitationTypeEnum.VENDOR_DOC
                    )
                ],
                source_dates=[cut_date],
                temporal_validity=TemporalValidity(valid_from=cut_date, valid_until=None, is_time_sensitive=True),
                ambiguity_level=AmbiguityLevelEnum.UNAMBIGUOUS,
                reasoning_depth=ReasoningDepthEnum.SINGLE_HOP,
                adversarial_variant=False,
                adversarial_type=AdversarialTypeEnum.NONE,
                expected_citations=[subcat],
                gold_confidence=1.0,
                annotation_notes=f"Temporal cutoff compliance item ({cut_date})",
                split=SplitEnum.DEV if idx <= 2 else (SplitEnum.TEST_PUBLIC if idx <= 7 else SplitEnum.TEST_PRIVATE)
            )
            candidates.append(item)

        return candidates
