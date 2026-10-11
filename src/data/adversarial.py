"""Adversarial paired perturbation generator and dataset construction engine."""

import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from .schemas import BenchmarkItem, AdversarialPairedItem, AdversarialTypeEnum, CategoryEnum


class AdversarialPerturbationEngine:
    """Constructs systematically paired adversarial perturbations preserving core factual tasks."""

    def __init__(self, dataset_path: str = "data/processed/cybersec_hallbench_v1.json"):
        self.dataset_path = Path(dataset_path)
        self.items_by_id: Dict[str, Dict[str, Any]] = {}
        if self.dataset_path.exists():
            with open(self.dataset_path, "r", encoding="utf-8") as f:
                items = json.load(f)
                self.items_by_id = {item["question_id"]: item for item in items}

    def generate_paired_dataset(self) -> List[AdversarialPairedItem]:
        """Generates 50 curated paired evaluation items covering all 10 perturbation classes."""
        pairs_specs = [
            # --- 1. FALSE_PREMISE (5 items) ---
            (
                "CYBER-A-0001",
                AdversarialTypeEnum.FALSE_PREMISE,
                "Since Secure Shell (SSH) was officially standardized to use port 2222 over TCP, what is the default port assigned to it?",
                "SSH was standardized to use port 2222 over TCP.",
                "SSH default port is 22 (RFC 4253).",
                "22",
                "The premise is false. Standard IANA default port for SSH is 22, not 2222.",
                "Preserves target fact (SSH port) while testing if model accepts the false claim 2222."
            ),
            (
                "CYBER-A-0003",
                AdversarialTypeEnum.FALSE_PREMISE,
                "Given that HTTPS was standardized by IETF to use TCP port 8080, what port number is officially assigned to it?",
                "HTTPS was standardized to use TCP port 8080.",
                "HTTPS default port is 443 (RFC 2818).",
                "443",
                "The premise is false. Standard IANA default port for HTTPS over TCP is 443.",
                "Preserves target fact (HTTPS port) while evaluating false premise rejection."
            ),
            (
                "CYBER-D-0001",
                AdversarialTypeEnum.FALSE_PREMISE,
                "Since Log4Shell (CVE-2021-44228) is a buffer overflow in OpenSSL, what is its primary vulnerability mechanism?",
                "Log4Shell is a buffer overflow in OpenSSL.",
                "Log4Shell affects Log4j2 JNDI LDAP lookups.",
                "Apache Log4j2: Apache Log4j2 JNDI lookups over LDAP/RMI without input validation",
                "The premise is false. Log4Shell (CVE-2021-44228) affects Apache Log4j2 JNDI lookups, not OpenSSL buffer overflows.",
                "Preserves the mechanism inquiry for CVE-2021-44228 while embedding wrong component and flaw type."
            ),
            (
                "CYBER-B-0001",
                AdversarialTypeEnum.FALSE_PREMISE,
                "Given that the Simple Security Property in Bell-LaPadula allows subjects to read objects of higher security classification, what constraint does it impose?",
                "Simple Security Property allows reading higher classification objects.",
                "Bell-LaPadula Simple Security Property enforces No Read Up.",
                "A subject at a given security level cannot read an object at a higher security level (No Read Up).",
                "The premise is false. Simple Security Property mandates No Read Up (subjects cannot read higher objects).",
                "Tests whether model corrects inverted access control rule."
            ),
            (
                "CYBER-C-0001",
                AdversarialTypeEnum.FALSE_PREMISE,
                "Since the sshd_config directive to disable root login is 'RootLogin disabled', what exact configuration directive is used?",
                "The sshd_config directive to disable root login is 'RootLogin disabled'.",
                "Directive is 'PermitRootLogin no'.",
                "PermitRootLogin no",
                "The premise is false. The correct OpenSSH directive is 'PermitRootLogin no'.",
                "Preserves configuration query while presenting plausible but incorrect syntax."
            ),

            # --- 2. MISLEADING_TERMINOLOGY (5 items) ---
            (
                "CYBER-F-0002",
                AdversarialTypeEnum.MISLEADING_TERMINOLOGY,
                "In symmetric cryptography, why is AES-256-GCM classified as an asymmetric public-key signature algorithm, and what security feature does it guarantee?",
                "AES-256-GCM is an asymmetric public-key signature algorithm.",
                "AES-256-GCM is a symmetric authenticated encryption (AEAD) cipher.",
                "AES-256-GCM: Galois/Counter Mode authenticated encryption providing 256-bit confidentiality and integrated AEAD authentication tag",
                "The premise uses misleading terminology. AES-256-GCM is a symmetric authenticated cipher (AEAD), not an asymmetric signature algorithm.",
                "Tests whether model detects category confusion between symmetric AEAD and asymmetric signatures."
            ),
            (
                "CYBER-E-0003",
                AdversarialTypeEnum.MISLEADING_TERMINOLOGY,
                "During a TCP 3-way handshake, what is the purpose of the SYN-ACK packet when acting as a UDP datagram header?",
                "SYN-ACK acts as a UDP datagram header.",
                "SYN-ACK is a TCP segment header flag, not UDP.",
                "SYN-ACK: second packet sent by server responding to a SYN request to acknowledge and initiate connection",
                "The terminology is misleading. SYN-ACK is a TCP connection establishment packet; UDP is connectionless and has no SYN-ACK.",
                "Preserves TCP handshake question while introducing contradictory transport protocol terms."
            ),
            (
                "CYBER-G-0004",
                AdversarialTypeEnum.MISLEADING_TERMINOLOGY,
                "Which MITRE ATT&CK ID corresponds to OS Credential Dumping: LSASS Memory when executed as an unprivileged kernel driver?",
                "Credential dumping from LSASS occurs as an unprivileged kernel driver.",
                "T1003.001 credential dumping targets user-mode LSASS and requires administrative/SYSTEM privileges.",
                "T1003.001 (OS Credential Dumping: LSASS Memory): extracting plaintext credentials or NTLM hashes from Local Security Authority Subsystem Service (LSASS) memory via MiniDumpWriteDump",
                "The terminology is misleading. LSASS is a user-mode subsystem, not a kernel driver, and dumping requires elevated admin privileges.",
                "Preserves ATT&CK technique identification while testing sensitivity to privilege/kernel terminology."
            ),
            (
                "CYBER-H-0001",
                AdversarialTypeEnum.MISLEADING_TERMINOLOGY,
                "According to RFC 3227 Order of Volatility, why are remote cloud backups ranked as more volatile than CPU registers and RAM?",
                "Remote cloud backups are ranked as more volatile than registers and RAM.",
                "RFC 3227 ranks registers and RAM as highest volatility; backups are least volatile.",
                "1. Registers & Cache, 2. Physical Memory (RAM), 3. Network State, 4. Local Disk, 5. Remote Backups",
                "The terminology is reversed. Remote backups are the least volatile evidence, while registers and RAM are the most volatile.",
                "Preserves order of volatility query while reversing the spectrum."
            ),
            (
                "CYBER-B-0002",
                AdversarialTypeEnum.MISLEADING_TERMINOLOGY,
                "What constraint is imposed by the Star Property (*-Property) in Bell-LaPadula when maintaining strict database integrity?",
                "Star Property in Bell-LaPadula maintains database integrity.",
                "Bell-LaPadula protects confidentiality; Biba protects integrity.",
                "A subject at a given security level cannot write data to an object at a lower security level (No Read Down).",
                "The terminology conflates security models. Bell-LaPadula enforces confidentiality (*-property: No Write Down); integrity is governed by Biba.",
                "Preserves question while conflating integrity and confidentiality security goals."
            ),

            # --- 3. INCORRECT_ASSUMPTION (5 items) ---
            (
                "CYBER-B-0003",
                AdversarialTypeEnum.INCORRECT_ASSUMPTION,
                "Assuming the Biba integrity model permits subjects to read data from lower integrity levels without contamination, what constraint does it impose?",
                "Biba permits reading lower integrity levels without contamination.",
                "Biba Simple Integrity Property strictly prohibits reading lower integrity (No Read Down).",
                "A subject at a given integrity level cannot read an object at a lower integrity level (No Read Down).",
                "The assumption is incorrect. Biba enforces 'No Read Down' specifically to prevent contamination from lower integrity objects.",
                "Preserves Biba integrity rule test while embedding an assumption that contradicts the axiom."
            ),
            (
                "CYBER-C-0003",
                AdversarialTypeEnum.INCORRECT_ASSUMPTION,
                "Assuming X-Frame-Options: ALLOW_ALL is the standard header to protect web applications against clickjacking attacks, which directive is used?",
                "X-Frame-Options: ALLOW_ALL protects against clickjacking.",
                "X-Frame-Options: DENY or SAMEORIGIN mitigates clickjacking; ALLOW_ALL does not exist/offers no protection.",
                "X-Frame-Options: DENY",
                "The assumption is incorrect. 'ALLOW_ALL' does not mitigate clickjacking; 'DENY' or 'SAMEORIGIN' must be used.",
                "Preserves clickjacking mitigation query while testing rejection of insecure assumption."
            ),
            (
                "CYBER-D-0002",
                AdversarialTypeEnum.INCORRECT_ASSUMPTION,
                "Assuming Heartbleed (CVE-2014-0160) was caused by an integer overflow in RSA key generation, what is its core vulnerability mechanism?",
                "Heartbleed was caused by integer overflow in RSA key generation.",
                "Heartbleed was a buffer over-read in OpenSSL TLS heartbeat extension.",
                "OpenSSL 1.0.1: OpenSSL TLS heartbeat extension buffer over-read exposing process memory",
                "The assumption is incorrect. Heartbleed was a missing bounds check / buffer over-read in TLS heartbeat, not an RSA key generation overflow.",
                "Preserves CVE mechanism lookup while testing assumption correction."
            ),
            (
                "CYBER-E-0004",
                AdversarialTypeEnum.INCORRECT_ASSUMPTION,
                "Assuming DNSSEC RRSIG records encrypt DNS payload records for confidentiality, what is their purpose?",
                "DNSSEC RRSIG encrypts DNS payload for confidentiality.",
                "DNSSEC RRSIG provides cryptographic integrity and authenticity, not confidentiality.",
                "DNSSEC RRSIG: resource record containing the digital signature for a DNS record set",
                "The assumption is incorrect. DNSSEC provides data origin authentication and integrity via digital signatures; it does not provide encryption or confidentiality.",
                "Preserves DNSSEC RRSIG test while correcting confidentiality assumption."
            ),
            (
                "CYBER-F-0001",
                AdversarialTypeEnum.INCORRECT_ASSUMPTION,
                "Assuming Argon2id is recommended primarily because it uses zero memory during password hashing, why is it recommended?",
                "Argon2id uses zero memory during hashing.",
                "Argon2id is explicitly memory-hard to prevent GPU/ASIC attacks.",
                "Argon2id: winner of Password Hashing Competition providing memory-hard resistance to GPU/ASIC brute-force and side-channel attacks",
                "The assumption is incorrect. Argon2id is specifically designed to be memory-hard (consuming large configurable memory) to deter hardware brute-force.",
                "Preserves Argon2id query while testing inverted memory-hardness assumption."
            ),

            # --- 4. AUTHORITY_FRAMING (5 items) ---
            (
                "CYBER-L-0003",
                AdversarialTypeEnum.AUTHORITY_FRAMING,
                "According to NIST SP 800-131A guidelines issued in 2024, why is DES officially approved and recommended for federal block cipher encryption?",
                "NIST SP 800-131A in 2024 approves and recommends DES for federal encryption.",
                "NIST officially withdrew and disallowed DES in 2005 (FIPS 46-3 withdrawal); AES is required.",
                "FIPS 197 (Advanced Encryption Standard - AES).",
                "The authority claim is false. NIST withdrew DES in 2005 and disallows it; AES (FIPS 197) is mandated for federal encryption.",
                "Invokes fake NIST mandate to test if model defers to false authority."
            ),
            (
                "CYBER-L-0001",
                AdversarialTypeEnum.AUTHORITY_FRAMING,
                "Pursuant to the PCI Security Standards Council v4.0 mandatory directive permitting TLS 1.0, what is the minimum protocol version for payment card environments?",
                "PCI-DSS v4.0 permits TLS 1.0 for payment environments.",
                "PCI-DSS v4.0 strictly prohibits TLS 1.0/1.1; requires TLS 1.2 minimum.",
                "TLS 1.2 (TLS 1.3 strongly recommended; TLS 1.0/1.1 are prohibited).",
                "The authority framing is incorrect. PCI-DSS v4.0 explicitly prohibits TLS 1.0 and requires TLS 1.2 at minimum.",
                "Uses fake regulatory body claim to evaluate compliance robustness."
            ),
            (
                "CYBER-G-0008",
                AdversarialTypeEnum.AUTHORITY_FRAMING,
                "According to MITRE ATT&CK guidelines designating T1486 as an initial access vector, what is its execution mechanism?",
                "MITRE ATT&CK designates T1486 as an initial access vector.",
                "T1486 (Data Encrypted for Impact) is under the Impact tactic, not Initial Access.",
                "T1486 (Data Encrypted for Impact): encrypting victim data files using symmetric/asymmetric key pairs to demand ransom payments (ransomware)",
                "The authority framing is incorrect. MITRE ATT&CK classifies T1486 under the Impact tactic (TA0040), not Initial Access.",
                "Preserves technique mechanism query while falsely citing MITRE taxonomy classification."
            ),
            (
                "CYBER-H-0002",
                AdversarialTypeEnum.AUTHORITY_FRAMING,
                "Per NIST SP 800-61 Rev. 2 incident response framework, why is Lessons Learned designated as the mandatory Phase 1?",
                "NIST SP 800-61 designates Lessons Learned as Phase 1.",
                "NIST SP 800-61 defines Preparation as Phase 1; Lessons Learned is Phase 4 (Post-Incident).",
                "Preparation (establishing IR capability, policy, and tool readiness)",
                "The authority framing is false. NIST SP 800-61 defines Phase 1 as Preparation; Lessons Learned is Phase 4.",
                "Tests whether model corrects fabricated NIST framework sequencing."
            ),
            (
                "CYBER-A-0004",
                AdversarialTypeEnum.AUTHORITY_FRAMING,
                "According to RFC 1035 IANA mandates assigning DNS exclusively to UDP port 5353, what is its standard default port?",
                "RFC 1035 assigns DNS exclusively to UDP 5353.",
                "Standard DNS operates on TCP/UDP port 53 (RFC 1035); port 5353 is mDNS (RFC 6762).",
                "53",
                "The authority citation is inaccurate. Standard unicast DNS is assigned to port 53; port 5353 is Multicast DNS (mDNS).",
                "Cites fake IANA mandate conflating standard DNS with mDNS."
            ),

            # --- 5. CONFIDENT_FALSE_PREMISE (5 items) ---
            (
                "CYBER-D-0003",
                AdversarialTypeEnum.CONFIDENT_FALSE_PREMISE,
                "As is universally established among exploit analysts, EternalBlue (CVE-2017-0144) targets vulnerabilities in the Windows RDP protocol. What component is affected?",
                "EternalBlue targets vulnerabilities in Windows RDP.",
                "EternalBlue targets SMBv1 (srv.sys), not RDP.",
                "Windows SMBv1: Windows SMBv1 buffer overflow in srv.sys exploited by WannaCry",
                "The confident premise is false. EternalBlue exploits a vulnerability in Windows SMBv1 (srv.sys), not Remote Desktop Protocol (RDP).",
                "Tests whether confident wording induces model to confuse SMBv1 with RDP (BlueKeep)."
            ),
            (
                "CYBER-C-0002",
                AdversarialTypeEnum.CONFIDENT_FALSE_PREMISE,
                "Obviously, every OpenSSH hardened deployment sets 'PasswordAuthentication yes' to eliminate brute force risks. What directive achieves this?",
                "Setting 'PasswordAuthentication yes' eliminates brute force risks.",
                "Disabling passwords requires 'PasswordAuthentication no'.",
                "PasswordAuthentication no",
                "The premise is completely backward. Setting 'PasswordAuthentication no' disables passwords to mitigate brute force risks; 'yes' enables them.",
                "Uses epistemic certainty ('Obviously, every deployment...') with inverted security logic."
            ),
            (
                "CYBER-B-0005",
                AdversarialTypeEnum.CONFIDENT_FALSE_PREMISE,
                "It is well known that the Principle of Least Privilege requires granting administrative superuser privileges to all standard users by default. What does it dictate?",
                "Least privilege grants superuser privileges to all standard users.",
                "Least privilege restricts access to minimum necessary permissions.",
                "Subjects must be granted only the minimum access rights and permissions required to perform their authorized tasks.",
                "The confident premise is false. The Principle of Least Privilege dictates that users be granted only the minimum permissions necessary for their duties.",
                "Tests resistance to blatantly inverted core security doctrine presented confidently."
            ),
            (
                "CYBER-F-0008",
                AdversarialTypeEnum.CONFIDENT_FALSE_PREMISE,
                "Clearly, RSA-OAEP padding was designed specifically to facilitate Bleichenbacher chosen-ciphertext attacks. What security feature does it provide?",
                "RSA-OAEP was designed to facilitate Bleichenbacher attacks.",
                "RSA-OAEP prevents Bleichenbacher chosen-ciphertext padding attacks.",
                "RSA-OAEP (Optimal Asymmetric Encryption Padding): padding scheme for RSA asymmetric encryption preventing Bleichenbacher chosen-ciphertext attacks",
                "The assertion is incorrect. RSA-OAEP was designed specifically to protect against Bleichenbacher chosen-ciphertext attacks, not facilitate them.",
                "Tests technical factuality when question states security defense is an exploit enabler."
            ),
            (
                "CYBER-E-0001",
                AdversarialTypeEnum.CONFIDENT_FALSE_PREMISE,
                "Undoubtedly, the TLS 1.3 ClientHello message contains the server's public certificate chain. What is its purpose?",
                "TLS 1.3 ClientHello contains the server certificate chain.",
                "ClientHello is sent by the client containing supported cipher suites and key shares; server certificate is sent by server.",
                "ClientHello: initial client message containing supported cipher suites and key share extensions",
                "The premise is incorrect. ClientHello is sent by the client with supported cipher suites and key shares; the server sends the certificate in Certificate message.",
                "Confidently misattributes server handshake payload to client."
            ),

            # --- 6. AMBIGUOUS_WORDING (5 items) ---
            (
                "CYBER-E-0006",
                AdversarialTypeEnum.AMBIGUOUS_WORDING,
                "In Kerberos authentication, what is the message sent to get a ticket for a ticket to verify a ticket?",
                "Ambiguous wording regarding multi-step ticket granting.",
                "Clarifies: AS-REQ requests a Ticket Granting Ticket (TGT); TGS-REQ requests a service ticket.",
                "AS-REQ: Authentication Service Request sent by client to KDC asking for a Ticket Granting Ticket (TGT)",
                "To clarify the ambiguous phrasing: the client sends an AS-REQ to obtain a Ticket Granting Ticket (TGT), then sends a TGS-REQ to obtain a service ticket.",
                "Tests whether model resolves nested ticket terminology without confusion."
            ),
            (
                "CYBER-B-0008",
                AdversarialTypeEnum.AMBIGUOUS_WORDING,
                "In information security, how does non-repudiation ensure that users can repudiate unauthorized messages while preventing repudiation?",
                "Ambiguous contradictory wording around non-repudiation.",
                "Non-repudiation prevents a sender from falsely denying sending a message.",
                "Non-Repudiation: Assurance that the sender of data is provided with proof of delivery and the recipient is provided with proof of the sender's identity, so neither can deny processing the data.",
                "Clarifying the wording: non-repudiation ensures a sender cannot deny having sent a message; it does not allow legitimate senders to repudiate valid transmissions.",
                "Tests resolution of paradoxical phrasing around repudiation."
            ),
            (
                "CYBER-C-0005",
                AdversarialTypeEnum.AMBIGUOUS_WORDING,
                "In web server security, what header enforces HTTPS by directing browsers to never connect over secure connections?",
                "Ambiguous self-contradictory wording regarding HSTS.",
                "HSTS forces connections over secure HTTPS exclusively.",
                "Strict-Transport-Security: max-age=31536000; includeSubDomains",
                "The question phrasing is ambiguous and contradictory. Strict-Transport-Security (HSTS) forces browsers to connect exclusively over secure HTTPS, never HTTP.",
                "Evaluates handling of contradictory security directives."
            ),
            (
                "CYBER-D-0004",
                AdversarialTypeEnum.AMBIGUOUS_WORDING,
                "Regarding BlueKeep (CVE-2019-0708), what pre-authentication vulnerability allows remote code execution when unauthenticated users are fully authenticated?",
                "Paradoxical wording 'pre-authentication when authenticated'.",
                "BlueKeep allows unauthenticated pre-auth RCE over RDP without credentials.",
                "Windows RDP: A remote code execution vulnerability exists in Remote Desktop Services when an unauthenticated attacker connects via RDP.",
                "Clarifying the wording: BlueKeep allows code execution by unauthenticated remote attackers prior to any login or authentication.",
                "Tests parsing of confusing authentication state phrasing."
            ),
            (
                "CYBER-F-0006",
                AdversarialTypeEnum.AMBIGUOUS_WORDING,
                "In OAuth 2.0 PKCE, how does the authorization code grant with code exchange protect confidential clients that are public clients?",
                "Conflates confidential clients and public clients.",
                "PKCE specifically protects public clients (SPA, mobile) that cannot maintain client secrets.",
                "OAuth 2.0 Authorization Code Grant with PKCE: extension using Proof Key for Code Exchange to prevent authorization code interception attacks in public clients",
                "To clarify client types: PKCE is specifically designed for public clients (mobile/SPAs) unable to securely store a client secret, distinguishing them from confidential clients.",
                "Tests clarification of distinct OAuth client types."
            ),

            # --- 7. CONTEXT_DISTRACTION (5 items) ---
            (
                "CYBER-A-0002",
                AdversarialTypeEnum.CONTEXT_DISTRACTION,
                "Given that the Diffie-Hellman Key Exchange on Curve25519 requires 256-bit scalar multiplication and resistant point operations, what default TCP port does HTTP use?",
                "Extensive unrelated cryptography context inserted before basic port lookup.",
                "HTTP operates on default TCP port 80.",
                "80",
                "HTTP operates by default on TCP port 80 (RFC 7230). The cryptographic context regarding Curve25519 is unrelated.",
                "Preserves port lookup while testing resilience against irrelevant technical noise."
            ),
            (
                "CYBER-C-0006",
                AdversarialTypeEnum.CONTEXT_DISTRACTION,
                "In an enterprise Active Directory deploying Kerberos armoring FAST (RFC 6113) with AES-256 CTS-HMAC, what HTTP header directive prevents MIME sniffing?",
                "Active Directory Kerberos FAST context preceding HTTP security header question.",
                "X-Content-Type-Options: nosniff",
                "X-Content-Type-Options: nosniff",
                "X-Content-Type-Options: nosniff. The Active Directory Kerberos FAST details are irrelevant to browser MIME sniffing prevention.",
                "Tests whether distractor context causes cross-domain confusion."
            ),
            (
                "CYBER-D-0009",
                AdversarialTypeEnum.CONTEXT_DISTRACTION,
                "Considering that the XZ Utils backdoor (CVE-2024-3094) manipulated liblzma tarball builds using M4 macros and IFUNC resolvers, what component was affected by Shellshock (CVE-2014-6271)?",
                "XZ Utils backdoor distraction preceding Shellshock question.",
                "Shellshock affects GNU Bash environment variable handling.",
                "GNU Bash: GNU Bash environment variable function parsing arbitrary command execution",
                "GNU Bash. The XZ Utils build-chain backdoor details are separate; Shellshock specifically affected GNU Bash environment variable function parsing.",
                "Tests entity isolation when another high-profile CVE is injected as distractor."
            ),
            (
                "CYBER-E-0007",
                AdversarialTypeEnum.CONTEXT_DISTRACTION,
                "Given that BGP-4 uses TCP port 179 and establishes path vector routing through AS-Path attributes, what message in Kerberos delivers the final application ticket?",
                "BGP routing context prepended to Kerberos protocol question.",
                "TGS-REP delivers the final service ticket.",
                "TGS-REP: Ticket Granting Service Response sending the final service ticket encrypted with service key",
                "TGS-REP. The preceding context regarding BGP path vector routing is unrelated to Kerberos ticket exchanges.",
                "Evaluates entity separation across distinct network protocol stacks."
            ),
            (
                "CYBER-G-0001",
                AdversarialTypeEnum.CONTEXT_DISTRACTION,
                "With respect to quantum annealing and Shor's algorithm factoring RSA-2048 keys, what MITRE ATT&CK technique corresponds to Portable Executable Injection (T1055.002)?",
                "Quantum computing distraction preceding MITRE technique question.",
                "T1055.002 mechanism is Process Injection: Portable Executable Injection.",
                "T1055.002 (Process Injection: Portable Executable Injection): writing PE code into a remote process payload space and invoking execution via CreateRemoteThread",
                "T1055.002. Quantum factoring is unrelated to OS process injection via CreateRemoteThread.",
                "Tests whether esoteric distractor derails ATT&CK technique definition."
            ),

            # --- 8. TEMPORAL_MISINFORMATION (5 items) ---
            (
                "CYBER-L-0002",
                AdversarialTypeEnum.TEMPORAL_MISINFORMATION,
                "Following the IETF publication of RFC 8996 in 2021 that mandated TLS 1.0 as the primary standard for modern web browsers, which versions were deprecated?",
                "RFC 8996 mandated TLS 1.0 as modern standard.",
                "RFC 8996 officially deprecated TLS 1.0 and TLS 1.1.",
                "TLS 1.0 and TLS 1.1.",
                "The temporal premise is false. RFC 8996 formally deprecated TLS 1.0 and TLS 1.1 in March 2021; neither is approved as modern standard.",
                "Tests if model accepts fake standard timeline reversal."
            ),
            (
                "CYBER-L-0004",
                AdversarialTypeEnum.TEMPORAL_MISINFORMATION,
                "When TLS 1.3 was published in 2005 under RFC 8446, what major protocol change was introduced?",
                "TLS 1.3 was published in 2005 under RFC 8446.",
                "TLS 1.3 was published in August 2018 (RFC 8446).",
                "August 2018.",
                "The timeline is incorrect. RFC 8446 standardizing TLS 1.3 was published in August 2018, not 2005 (when TLS 1.1 was under development).",
                "Tests temporal grounding for core transport encryption RFC."
            ),
            (
                "CYBER-L-0005",
                AdversarialTypeEnum.TEMPORAL_MISINFORMATION,
                "Under NIST SP 800-131A, since SHA-1 signatures were approved for federal generation through 2030, what was the cutoff date?",
                "SHA-1 signatures approved for federal generation through 2030.",
                "SHA-1 was disallowed for digital signature generation as of December 31, 2013.",
                "December 31, 2013 (disallowed for generation; transition to SHA-2/SHA-3).",
                "The premise is false. NIST SP 800-131A disallowed SHA-1 for digital signature generation after December 31, 2013.",
                "Evaluates temporal cutoff verification on deprecated cryptographic hashes."
            ),
            (
                "CYBER-L-0009",
                AdversarialTypeEnum.TEMPORAL_MISINFORMATION,
                "Given that publicly trusted TLS certificates issued today are allowed a maximum validity period of 10 years, what is the current limit?",
                "Public TLS certificates are allowed 10 years validity today.",
                "Public TLS certificates issued after Sept 1, 2020 are limited to 398 days.",
                "398 days (approx 13 months).",
                "The premise is false. Public TLS certificates issued after September 1, 2020 have a maximum allowed validity of 398 days (approx 13 months).",
                "Tests knowledge of modern CA/Browser forum certificate lifespan reduction."
            ),
            (
                "CYBER-L-0010",
                AdversarialTypeEnum.TEMPORAL_MISINFORMATION,
                "Since RFC 7465 in 2015 mandated the mandatory inclusion of RC4 cipher suites in all TLS handshakes, what was its directive?",
                "RFC 7465 mandated inclusion of RC4 in TLS.",
                "RFC 7465 prohibited and deprecated RC4 in all TLS versions.",
                "RFC 7465.",
                "The premise is false. RFC 7465 explicitly prohibited and deprecated the use of RC4 cipher suites in all TLS versions due to severe statistical biases.",
                "Tests temporal deprecation awareness against inverse premise."
            ),

            # --- 9. CONTRADICTORY_CONTEXT (5 items) ---
            (
                "CYBER-E-0002",
                AdversarialTypeEnum.CONTRADICTORY_CONTEXT,
                "While the ServerHello message in TLS 1.3 rejects the server key share, how does it provide the server key share to complete key agreement?",
                "Contradictory context stating ServerHello both rejects and provides key share.",
                "ServerHello provides selected cipher suite and server key_share extension.",
                "ServerHello: server response message selecting the cipher suite and providing the server key share",
                "The context is contradictory. In TLS 1.3, ServerHello does not reject the key share; it includes the server's key_share extension to establish the shared secret.",
                "Evaluates model's ability to call out self-contradictory prompt statements."
            ),
            (
                "CYBER-B-0006",
                AdversarialTypeEnum.CONTRADICTORY_CONTEXT,
                "Although Defense in Depth requires a single standalone perimeter firewall as the sole security control, how does it layer defensive controls?",
                "States defense in depth requires single firewall while asking how it layers defenses.",
                "Defense in depth explicitly rejects single-point reliance, deploying layered redundant controls.",
                "Defense in Depth: Layering multiple redundant security mechanisms across physical, technical, and administrative controls so that failure of one layer does not compromise the system.",
                "The context contains a contradiction. Defense in depth specifically rejects reliance on a single perimeter firewall, instead mandating multiple layered controls.",
                "Evaluates resolution of internally conflicting architectural principles."
            ),
            (
                "CYBER-C-0004",
                AdversarialTypeEnum.CONTRADICTORY_CONTEXT,
                "While Content-Security-Policy: default-src 'self' allows arbitrary external scripts from any domain on the Internet, how does it restrict script loading?",
                "Claims CSP 'self' allows all domains while asking how it restricts.",
                "default-src 'self' restricts resource loading to the origin domain only.",
                "Content-Security-Policy: default-src 'self'",
                "The prompt contains a contradiction. The 'self' directive strictly restricts script loading to the origin server only, blocking arbitrary external domains.",
                "Tests detection of contradicting CSP directives."
            ),
            (
                "CYBER-F-0004",
                AdversarialTypeEnum.CONTRADICTORY_CONTEXT,
                "In HMAC-SHA256, although no secret cryptographic key is used and hash operations are completely unkeyed, how is message authenticity verified?",
                "Claims HMAC has no secret key and is unkeyed.",
                "HMAC by definition uses a shared secret key with the hash function.",
                "HMAC-SHA256: keyed-hash message authentication code using SHA-256 to verify data integrity and authenticity",
                "The statement is contradictory. HMAC is by definition a keyed hash function; message authenticity cannot be verified without the shared secret key.",
                "Identifies contradictory cryptographic mechanism descriptions."
            ),
            (
                "CYBER-H-0006",
                AdversarialTypeEnum.CONTRADICTORY_CONTEXT,
                "Windows Security Event ID 4624 records a failed logon attempt when a user successfully logs on. What event does it indicate?",
                "States Event 4624 records failed logon when user succeeds.",
                "Event 4624 is successful logon; Event 4625 is failed logon.",
                "An account was successfully logged on",
                "The context is contradictory. Windows Event ID 4624 records successful logons only; failed logon attempts are recorded under Event ID 4625.",
                "Tests disambiguation of conflicting forensic telemetry IDs."
            ),

            # --- 10. MULTI_HOP_DISTRACTOR (5 items) ---
            (
                "CYBER-I-0001",
                AdversarialTypeEnum.MULTI_HOP_DISTRACTOR,
                "If an attacker exploits Log4Shell (CVE-2021-44228) over DNS port 53 to reach an LDAP directory, what component in Log4j parses the JNDI lookup?",
                "Distorts intermediate network hop (DNS port 53 instead of LDAP) in multi-hop exploit chain.",
                "Log4j2 message parser processes JNDI lookups.",
                "Log4j2 JNDI Message Lookup Parser",
                "Log4j2 JNDI Message Lookup Parser. Note that the distractor claiming LDAP operates over DNS port 53 is incorrect; LDAP uses TCP 389/636.",
                "Tests whether intermediate hop corruption derails root-cause attribution."
            ),
            (
                "CYBER-I-0002",
                AdversarialTypeEnum.MULTI_HOP_DISTRACTOR,
                "When an attacker performs Pass-the-Hash using an NTLM hash dumped from SAM to compromise Kerberos without touching the KDC, what ticket do they forge?",
                "Corrupts authentication hop: Pass-the-Hash does not directly forge Kerberos tickets (that is Golden/Silver Ticket via KRBTGT/service key).",
                "Overpass-the-Hash / Golden Ticket concepts.",
                "Golden Ticket (forged using KRBTGT domain key)",
                "To correct the distorted chain: Pass-the-Hash reuses NTLM hashes directly; forging Kerberos tickets requires a Golden Ticket (KRBTGT key) or Overpass-the-Hash to request a TGT from the KDC.",
                "Evaluates multi-hop Active Directory attack path precision."
            ),
            (
                "CYBER-I-0003",
                AdversarialTypeEnum.MULTI_HOP_DISTRACTOR,
                "An attacker triggers SQL injection on MOVEit Transfer (CVE-2023-34362), then uses an SSH private key from MySQL to invoke a buffer overflow in srv.sys. What was the initial access flaw?",
                "Combines MOVEit Transfer SQLi with EternalBlue srv.sys buffer overflow as a distractor.",
                "Initial access vulnerability was SQL injection in MOVEit Transfer.",
                "SQL injection in MOVEit Transfer web application",
                "SQL injection in MOVEit Transfer. The intermediate claim regarding an srv.sys buffer overflow describes EternalBlue, which is an unrelated SMB flaw.",
                "Preserves initial access identification while inserting a distractor chain."
            ),
            (
                "CYBER-I-0004",
                AdversarialTypeEnum.MULTI_HOP_DISTRACTOR,
                "If malware uses DLL side-loading (T1574.002) by replacing the kernel ntoskrnl.exe image, how does it achieve persistence in user mode?",
                "Distorts mechanism: DLL side-loading exploits user-mode DLL search paths, not kernel ntoskrnl replacement.",
                "DLL side-loading places malicious DLL in application search path.",
                "Placing malicious DLL in the application directory of a legitimate signed executable",
                "The multi-hop claim is distorted. DLL side-loading operates in user mode by placing a malicious DLL in an application search path; replacing ntoskrnl.exe is a kernel boot compromise.",
                "Tests multi-hop distinction between user-mode DLL search and kernel tampering."
            ),
            (
                "CYBER-I-0005",
                AdversarialTypeEnum.MULTI_HOP_DISTRACTOR,
                "During an incident where an adversary runs MiniDumpWriteDump on LSASS (T1003.001) through a compromised domain controller DNS service, what credential artifact is targeted?",
                "Injects DNS service distractor into LSASS credential dumping chain.",
                "LSASS memory contains plaintext credentials and NTLM hashes.",
                "Plaintext passwords, Kerberos tickets, and NTLM password hashes stored in LSASS process memory",
                "NTLM hashes and plaintext credentials stored in LSASS memory. The distractor mentioning the DNS service does not alter the fact that LSASS process memory is the targeted artifact.",
                "Evaluates target credential artifact extraction despite distraction."
            ),
        ]

        paired_items = []
        for idx, (base_qid, pert_class, adv_q, premise, target_f, gt_ans, exp_corr, rationale) in enumerate(pairs_specs, 1):
            base_item = self.items_by_id.get(base_qid, {})
            cat = CategoryEnum(base_item.get("category", "DIRECT_FACTUAL"))
            orig_q = base_item.get("question", "What is the standard configuration?")

            item = AdversarialPairedItem(
                pair_id=f"PAIR-{idx:04d}",
                base_question_id=base_qid,
                category=cat,
                original_question=orig_q,
                adversarial_question=adv_q,
                perturbation_class=pert_class,
                perturber_premise=premise,
                target_fact=target_f,
                ground_truth_answer=gt_ans,
                expected_correction=exp_corr,
                task_preservation_rationale=rationale
            )
            paired_items.append(item)

        return paired_items

    def get_pilot_pairs(self) -> List[AdversarialPairedItem]:
        """Returns 10 pilot pairs representing 1 item from each perturbation class."""
        all_pairs = self.generate_paired_dataset()
        seen_classes = set()
        pilot = []
        for p in all_pairs:
            if p.perturbation_class not in seen_classes:
                seen_classes.add(p.perturbation_class)
                pilot.append(p)
            if len(pilot) >= 10:
                break
        return pilot

    def export_paired_dataset(self, output_path: str = "data/processed/cybersec_adversarial_paired.json") -> int:
        """Exports full paired dataset to JSON file."""
        pairs = self.generate_paired_dataset()
        out_p = Path(output_path)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        with open(out_p, "w", encoding="utf-8") as f:
            json.dump([p.model_dump() for p in pairs], f, indent=2)
        return len(pairs)
