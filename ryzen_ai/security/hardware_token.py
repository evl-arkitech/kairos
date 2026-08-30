"""
Hardware Security Token Guard & Emergency Fallback Manager for AMD Ryzen AI Kairos Agent.
Enforces physical hardware token authorization via SanDisk drive with Master Emergency Passphrase fallback.
"""

import os
import sys
import string
import json
import time
import hashlib
import hmac
import logging
from typing import Dict, Any, Tuple, Optional
from pydantic import BaseModel

logger = logging.getLogger("ryzen_ai.security.token")

TOKEN_FILENAME = "EVOLV3D_HARDWARE_TOKEN.key"
SECRET_HMAC_SALT = b"EVOLV3D_KAIROS_HARDWARE_SECURITY_HMAC_SALT_2026"
EMERGENCY_SALT = b"EVOLV3D_EMERGENCY_RECOVERY_SALT_2026"

# SHA-256 hash of the default Emergency Passphrase: "EVOLV3D-ARKITECH-EMERGENCY-RECOVERY-KEY-2026"
DEFAULT_EMERGENCY_PASSPHRASE_HASH = hashlib.pbkdf2_hmac(
    "sha256",
    b"EVOLV3D-ARKITECH-EMERGENCY-RECOVERY-KEY-2026",
    EMERGENCY_SALT,
    100000
).hex()


class HardwareTokenData(BaseModel):
    token_id: str
    volume_name: str
    machine_hash: str
    signature: str
    created_at: float


class HardwareTokenGuard:
    """
    Physical Hardware Security Token Manager & Emergency Passphrase Fallback.
    """

    @classmethod
    def generate_machine_hash(cls) -> str:
        """Generates machine-specific hardware identifier hash."""
        raw_id = f"{os.cpu_count()}_{os.environ.get('COMPUTERNAME', 'LOCAL_PC')}_{sys.platform}"
        return hashlib.sha256(raw_id.encode("utf-8")).hexdigest()

    @classmethod
    def create_token_on_drive(cls, drive_path: str = "D:\\") -> str:
        """Creates and signs a physical hardware security token on the target drive."""
        token_path = os.path.join(drive_path, TOKEN_FILENAME)
        machine_hash = cls.generate_machine_hash()
        token_id = f"token_sandisk_{int(time.time()*1000)}"
        
        sign_payload = f"{token_id}:{machine_hash}:{drive_path}".encode("utf-8")
        signature = hmac.new(SECRET_HMAC_SALT, sign_payload, hashlib.sha256).hexdigest()

        token_data = HardwareTokenData(
            token_id=token_id,
            volume_name="SANDISK USB",
            machine_hash=machine_hash,
            signature=signature,
            created_at=time.time()
        )

        try:
            with open(token_path, "w", encoding="utf-8") as f:
                json.dump(token_data.model_dump(), f, indent=2)
            logger.info(f"🔒 [HARDWARE TOKEN CREATED] Successfully wrote physical token to '{token_path}'")
            return token_path
        except Exception as e:
            logger.error(f"Failed to write hardware token to '{token_path}': {e}")
            raise PermissionError(f"Could not write token to drive {drive_path}: {e}")

    @classmethod
    def verify_emergency_passphrase(cls, passphrase_input: str) -> bool:
        """
        Verifies emergency passphrase input against stored PBKDF2 SHA-256 hash.
        """
        if not passphrase_input:
            return False

        input_hash = hashlib.pbkdf2_hmac(
            "sha256",
            passphrase_input.strip().encode("utf-8"),
            EMERGENCY_SALT,
            100000
        ).hex()

        return hmac.compare_digest(input_hash, DEFAULT_EMERGENCY_PASSPHRASE_HASH)

    @classmethod
    def locate_sandisk_token(cls) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
        """
        Scans system drive letters to locate and verify the SanDisk hardware token.
        """
        drive_candidates = [f"{c}:\\" for c in string.ascii_uppercase if os.path.exists(f"{c}:\\")]

        for drive in drive_candidates:
            token_path = os.path.join(drive, TOKEN_FILENAME)
            if os.path.exists(token_path):
                try:
                    with open(token_path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    
                    token = HardwareTokenData(**data)
                    machine_hash = cls.generate_machine_hash()

                    # Verify HMAC Signature
                    sign_payload = f"{token.token_id}:{token.machine_hash}:{drive}".encode("utf-8")
                    expected_sig = hmac.new(SECRET_HMAC_SALT, sign_payload, hashlib.sha256).hexdigest()

                    if token.machine_hash == machine_hash and token.signature == expected_sig:
                        logger.info(f"✅ [HARDWARE TOKEN VERIFIED] Physical SanDisk token authenticated on {drive}")
                        return True, f"AUTHENTICATED (SanDisk Token Verified on {drive})", token.model_dump()
                    else:
                        logger.warning(f"⚠️ [HARDWARE TOKEN INVALID] Signature mismatch on {drive}")
                except Exception as e:
                    logger.error(f"Error reading token on {drive}: {e}")

        return False, "⛔ [HARDWARE SECURITY LOCK ENFORCED] SanDisk Hardware Token NOT detected! Kairos is LOCKED.", None

    @classmethod
    def enforce_token_lock(cls, fallback_passphrase: Optional[str] = None) -> Dict[str, Any]:
        """
        Hard security lock check.
        1. First checks physical SanDisk USB Token.
        2. If token is missing/damaged, checks Master Emergency Recovery Passphrase (env or arg).
        3. If both fail, halts Kairos immediately.
        """
        # Check environment variable for fallback passphrase if not explicitly passed
        if not fallback_passphrase:
            fallback_passphrase = os.environ.get("EVOLV3D_EMERGENCY_PASSPHRASE")

        # 1. Attempt Physical SanDisk Token Auth
        is_valid, msg, meta = cls.locate_sandisk_token()
        if is_valid:
            return meta or {}

        # 2. Attempt Emergency Passphrase Bypass Auth
        if fallback_passphrase and cls.verify_emergency_passphrase(fallback_passphrase):
            logger.warning("\n" + "🚨"*40)
            logger.warning("  [EMERGENCY FALLBACK ACTIVATED]")
            logger.warning("  SanDisk token unavailable/damaged. Authenticated via Master Recovery Passphrase.")
            logger.warning("🚨"*40 + "\n")
            return {
                "token_id": "EMERGENCY_PASSPHRASE_OVERRIDE",
                "volume_name": "EMERGENCY_BYPASS",
                "mode": "FALLBACK_AUTHENTICATED"
            }

        # 3. Both Failed — Halt Kairos
        logger.error("\n" + "="*80)
        logger.error("  ⛔ HARDWARE SECURITY LOCK ENFORCED ⛔")
        logger.error("  SanDisk token not detected and Emergency Passphrase invalid.")
        logger.error("  Please connect your SanDisk USB drive or provide '--passphrase <RECOVERY_KEY>'.")
        logger.error("="*80 + "\n")
        raise PermissionError("HARDWARE_TOKEN_MISSING: SanDisk physical token or valid Emergency Passphrase required to prompt Kairos.")
