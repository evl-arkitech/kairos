"""
Dynamic Modulation Manager for AMD Ryzen AI A2A Ecosystem.
Handles runtime module registration, feature modulation, and dynamic reloading.
"""

import importlib
import logging
from typing import Dict, Any, Optional, List

logger = logging.getLogger("ryzen_ai.packages.modulation")


class ModulationManager:
    """
    Manages runtime modulation, dynamic module loading, and capability registration.
    """

    def __init__(self):
        self.registry: Dict[str, Any] = {}
        self.active_modules: Dict[str, Any] = {}

    def register_capability(self, name: str, capability_obj: Any) -> None:
        """Registers a modulated capability into the ecosystem."""
        self.registry[name] = capability_obj
        logger.info(f"[MODULATION] Registered capability: '{name}'")

    def load_dynamic_module(self, module_path: str) -> Optional[Any]:
        """Dynamically imports a Python module by name or file path."""
        try:
            logger.info(f"[MODULATION] Dynamic importing module: '{module_path}'...")
            mod = importlib.import_module(module_path)
            self.active_modules[module_path] = mod
            return mod
        except Exception as e:
            logger.error(f"[MODULATION] Failed to import module '{module_path}': {e}")
            return None

    def reload_module(self, module_path: str) -> Optional[Any]:
        """Hot-reloads an active module in memory."""
        if module_path in self.active_modules:
            try:
                logger.info(f"[MODULATION] Hot-reloading module: '{module_path}'...")
                mod = importlib.reload(self.active_modules[module_path])
                self.active_modules[module_path] = mod
                return mod
            except Exception as e:
                logger.error(f"[MODULATION] Failed to reload module '{module_path}': {e}")
                return None
        return self.load_dynamic_module(module_path)

    def list_active_capabilities(self) -> List[str]:
        """Returns list of all active registered capabilities."""
        return list(self.registry.keys())
