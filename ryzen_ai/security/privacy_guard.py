"""
Privacy & Security Safeguard Engine for AMD Ryzen AI A2A Ecosystem.
Detects, redacts, and protects Secrets, API Keys, Passwords, PII, and Proprietary Code.
"""

import re
import logging
from typing import Dict, Any, List, Tuple

logger = logging.getLogger("ryzen_ai.security.privacy")


class PrivacyGuardEngine:
    """
    Scans, detects, and redacts secrets, API keys, passwords, and sensitive proprietary data.
    """

    SECRET_PATTERNS = [
        (r"AIzaSy[A-Za-z0-9_-]{30,35}", "GOOGLE_GEMINI_API_KEY"),
        (r"sk-[A-Za-z0-9_-]{30,}", "OPENAI_API_KEY"),
        (r"ghp_[A-Za-z0-9]{30,40}", "GITHUB_PERSONAL_ACCESS_TOKEN"),
        (r"AKIA[0-9A-Z]{16}", "AWS_ACCESS_KEY_ID"),
        (r"-----BEGIN (RSA|EC|OPENSSH|PRIVATE) KEY-----", "PRIVATE_KEY_BLOCK"),
        (r"(?i)(api_key|secret_key|password|bearer_token|private_key)\s*[:=]\s*[\"']?([A-Za-z0-9+/=_-]{12,})[\"']?", "GENERIC_SECRET_CREDENTIAL"),
    ]

    PROPRIETARY_PATTERNS = [
        (r"(?i)(internal_ip_hash|confidential_cipher_key)\s*[:=]\s*[\"']?([A-Za-z0-9_-]{8,})[\"']?", "PROPRIETARY_IP_TAG")
    ]

    @classmethod
    def scan_and_redact(cls, text: str) -> Tuple[str, List[str]]:
        """
        Scans input text for sensitive secrets/proprietary tokens and returns redacted text + list of detected hazard types.
        """
        if not text:
            return text, []

        detected_secrets = []
        redacted_text = text

        # 1. Scan for Cryptographic Secrets & API Keys
        for pattern, secret_type in cls.SECRET_PATTERNS:
            matches = re.findall(pattern, redacted_text)
            if matches:
                detected_secrets.append(secret_type)
                logger.warning(f"🔒 [PRIVACY GUARD INTERCEPT] Detected sensitive secret type: '{secret_type}'!")
                
                # Redact match string
                if isinstance(matches[0], tuple):
                    for m in matches:
                        match_str = m[1] if len(m) > 1 else m[0]
                        redacted_text = redacted_text.replace(match_str, f"[REDACTED_SECRET:{secret_type}]")
                else:
                    for match_str in set(matches):
                        redacted_text = redacted_text.replace(match_str, f"[REDACTED_SECRET:{secret_type}]")

        # 2. Scan for Proprietary IP Tags
        for pattern, ip_type in cls.PROPRIETARY_PATTERNS:
            matches = re.findall(pattern, redacted_text)
            if matches:
                detected_secrets.append(ip_type)
                logger.warning(f"🔒 [PRIVACY GUARD INTERCEPT] Detected proprietary code tag: '{ip_type}'!")
                if isinstance(matches[0], tuple):
                    for m in matches:
                        match_str = m[1] if len(m) > 1 else m[0]
                        redacted_text = redacted_text.replace(match_str, f"[REDACTED_PROPRIETARY:{ip_type}]")

        return redacted_text, detected_secrets

    @classmethod
    def sanitize_dict_payload(cls, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Recursively scans and redacts dictionary payload structures."""
        sanitized = {}
        for key, val in payload.items():
            # Check key name for secret indicators
            if any(s in key.lower() for s in ["api_key", "secret", "password", "token", "private_key"]):
                sanitized[key] = f"[REDACTED_SECRET:{key.upper()}]"
            elif isinstance(val, str):
                redacted, _ = cls.scan_and_redact(val)
                sanitized[key] = redacted
            elif isinstance(val, dict):
                sanitized[key] = cls.sanitize_dict_payload(val)
            else:
                sanitized[key] = val
        return sanitized
