"""
Dynamic Agent Discovery and Loader Engine for AMD Ryzen AI A2A Ecosystem.
Discovers, imports, validates, and binds BaseAgent subclasses from any specified directory onto the A2ABus.
"""

import sys
import inspect
import logging
import importlib.util
from pathlib import Path
from typing import Dict, List, Optional, Type, Union

from ryzen_ai.agents.base import BaseAgent
from ryzen_ai.a2a.bus import A2ABus
from ryzen_ai.memory.memory_store import AgentMemoryStore

logger = logging.getLogger("ryzen_ai.agents.loader")


class AgentLoader:
    """
    Dynamic Loader for EVOLV3D Ecosystem Agents.
    Scans directories or files, dynamically extracts BaseAgent implementations,
    instantiates them with bus connections, and registers them on the A2A bus.
    """

    @staticmethod
    def load_from_file(
        file_path: Union[str, Path],
        bus: A2ABus,
        memory_store: Optional[AgentMemoryStore] = None
    ) -> List[BaseAgent]:
        """
        Dynamically loads all BaseAgent classes from a single Python file.

        Args:
            file_path: Path to the .py agent file.
            bus: Central A2A Event Bus instance.
            memory_store: Optional shared or isolated memory store.

        Returns:
            List of instantiated BaseAgent objects.
        """
        target_path = Path(file_path).resolve()
        if not target_path.exists() or not target_path.is_file():
            raise FileNotFoundError(f"Agent file not found: {target_path}")

        if target_path.suffix != ".py":
            logger.warning(f"Skipping non-Python file: {target_path}")
            return []

        module_name = f"dynamic_agent_module_{target_path.stem}_{abs(hash(str(target_path)))}"
        spec = importlib.util.spec_from_file_location(module_name, target_path)
        if not spec or not spec.loader:
            logger.error(f"Failed to create module spec for {target_path}")
            return []

        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module

        try:
            spec.loader.exec_module(module)
        except Exception as e:
            logger.error(f"Error executing agent module '{target_path.name}': {e}", exc_info=True)
            return []

        loaded_instances: List[BaseAgent] = []
        for name, cls in inspect.getmembers(module, inspect.isclass):
            if issubclass(cls, BaseAgent) and cls is not BaseAgent:
                try:
                    # Resolve agent_id: class attribute > filename stem > class name
                    agent_id = getattr(cls, "AGENT_ID", None) or getattr(cls, "agent_id", None) or target_path.stem
                    instance = cls(agent_id=str(agent_id), bus=bus, memory_store=memory_store)
                    loaded_instances.append(instance)
                    logger.info(f"✨ Successfully dynamically loaded agent '{instance.agent_id}' ({cls.__name__}) from '{target_path.name}'")
                except Exception as ex:
                    logger.error(f"Failed to instantiate agent class '{name}' from '{target_path.name}': {ex}", exc_info=True)

        return loaded_instances

    @staticmethod
    def load_from_directory(
        directory_path: Union[str, Path],
        bus: A2ABus,
        recursive: bool = False,
        memory_store: Optional[AgentMemoryStore] = None
    ) -> Dict[str, BaseAgent]:
        """
        Scans a directory for Python files and instantiates all discovered BaseAgent classes.

        Args:
            directory_path: Path to the directory containing agent files.
            bus: Central A2A Event Bus instance.
            recursive: If True, search nested subdirectories.
            memory_store: Optional shared or isolated memory store.

        Returns:
            Dictionary mapping agent_id to instantiated BaseAgent.
        """
        dir_path = Path(directory_path).resolve()
        if not dir_path.exists() or not dir_path.is_dir():
            raise NotADirectoryError(f"Agent directory not found or is not a directory: {dir_path}")

        loaded_agents: Dict[str, BaseAgent] = {}
        pattern = "**/*.py" if recursive else "*.py"

        # Exclude internal / abstract files
        ignored_filenames = {"__init__.py", "base.py", "loader.py", "orchestrator.py"}

        for file_path in dir_path.glob(pattern):
            if file_path.name in ignored_filenames or file_path.name.startswith("__"):
                continue

            instances = AgentLoader.load_from_file(file_path, bus=bus, memory_store=memory_store)
            for inst in instances:
                loaded_agents[inst.agent_id] = inst

        logger.info(f"🚀 Loaded {len(loaded_agents)} dynamic agents from directory: '{dir_path}'")
        return loaded_agents


def load_agents_from_directory(
    directory_path: Union[str, Path],
    bus: A2ABus,
    recursive: bool = False,
    memory_store: Optional[AgentMemoryStore] = None
) -> Dict[str, BaseAgent]:
    """Convenience functional wrapper around AgentLoader.load_from_directory."""
    return AgentLoader.load_from_directory(
        directory_path=directory_path,
        bus=bus,
        recursive=recursive,
        memory_store=memory_store
    )


def load_agent_from_file(
    file_path: Union[str, Path],
    bus: A2ABus,
    memory_store: Optional[AgentMemoryStore] = None
) -> List[BaseAgent]:
    """Convenience functional wrapper around AgentLoader.load_from_file."""
    return AgentLoader.load_from_file(
        file_path=file_path,
        bus=bus,
        memory_store=memory_store
    )
