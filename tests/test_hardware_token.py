"""
Unit Tests for SanDisk Hardware Token Guard & Master Emergency Recovery Passphrase Fallback.
"""

from ryzen_ai.security.hardware_token import HardwareTokenGuard


def test_hardware_token_auth():
    # Test active token authentication on system
    is_valid, msg, meta = HardwareTokenGuard.locate_sandisk_token()
    assert is_valid is True
    assert "AUTHENTICATED" in msg
    assert meta["volume_name"] == "SANDISK USB"


def test_emergency_passphrase_verification():
    valid_key = "EVOLV3D-ARKITECH-EMERGENCY-RECOVERY-KEY-2026"
    invalid_key = "WRONG-PASSWORD-123"

    assert HardwareTokenGuard.verify_emergency_passphrase(valid_key) is True
    assert HardwareTokenGuard.verify_emergency_passphrase(invalid_key) is False


def test_emergency_passphrase_fallback_bypass():
    valid_key = "EVOLV3D-ARKITECH-EMERGENCY-RECOVERY-KEY-2026"
    meta = HardwareTokenGuard.enforce_token_lock(fallback_passphrase=valid_key)
    assert meta is not None
