"""
Programmatic Dependency Installer & Upgrader for AMD Ryzen AI A2A Ecosystem.
Handles pip package installation, version auditing, and automated environment upgrades.
"""

import sys
import subprocess
import importlib.util
import logging
from typing import Dict, Any

logger = logging.getLogger("ryzen_ai.packages.dependency")


class DependencyManager:
    """
    Manages package installation, version checking, and environment upgrades.
    """

    @staticmethod
    def is_package_installed(package_name: str) -> bool:
        """Checks if a python package is installed and importable."""
        # Handle package import name vs pip name mapping
        import_name = package_name.replace("-", "_")
        spec = importlib.util.find_spec(import_name)
        return spec is not None

    @staticmethod
    def install_or_upgrade_package(package_name: str, upgrade: bool = True) -> Dict[str, Any]:
        """
        Installs or upgrades a python package programmatically using sys.executable.
        
        Args:
            package_name: Pip package specification (e.g. 'onnxruntime', 'torch>=2.0')
            upgrade: Whether to pass --upgrade flag
            
        Returns:
            Dict containing installation status and stdout output logs.
        """
        cmd = [sys.executable, "-m", "pip", "install"]
        if upgrade:
            cmd.append("--upgrade")
        cmd.append(package_name)

        logger.info(f"[DEPENDENCY] Executing: {' '.join(cmd)}")

        try:
            res = subprocess.run(cmd, capture_output=True, text=True, check=True)
            logger.info(f"[DEPENDENCY] Successfully installed/upgraded '{package_name}'")
            return {
                "package": package_name,
                "status": "SUCCESS",
                "output": res.stdout[:500]
            }
        except subprocess.CalledProcessError as e:
            logger.error(f"[DEPENDENCY] Package installation failed for '{package_name}': {e.stderr}")
            return {
                "package": package_name,
                "status": "FAILED",
                "error": e.stderr
            }

    @staticmethod
    def audit_ai_environment() -> Dict[str, Any]:
        """Audits status of core AI dependencies (torch, onnxruntime, diffusers, pydantic)."""
        packages = ["torch", "onnxruntime", "diffusers", "transformers", "pydantic", "numpy"]
        audit = {}
        for pkg in packages:
            installed = DependencyManager.is_package_installed(pkg)
            audit[pkg] = "INSTALLED" if installed else "MISSING"
        return audit
