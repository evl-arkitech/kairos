"""
Interactive Agentic Console (REPL) for AMD Ryzen AI 7 Kairos Ecosystem.
KAIROS: Erudite Teacher, Calculated & Precise.
Operates as an Autonomous Agent sitting on top of LLM weights and tools.
Zero log spam, full tool execution, pure articulate speech, and direct pedagogical dialogue.
"""

import sys
import os
import asyncio
import logging
from typing import Optional

# Ensure standard console output on Windows
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# Suppress internal noisy logs in interactive mode
logging.getLogger("ryzen_ai").setLevel(logging.WARNING)
logging.getLogger("urllib3").setLevel(logging.WARNING)
logging.getLogger("root").setLevel(logging.WARNING)

from ryzen_ai.security.hardware_token import HardwareTokenGuard
from ryzen_ai.hardware import RyzenHardwareManager
from ryzen_ai.reasoning.agentic_core import KairosAgenticEngine


def print_clean_header(auth_mode: str, hw_info: any):
    print("====================================================================================================")
    print("  0x7F9B            [ E V O L V 3 D   K A I R O S   S T U D I O ]            0x3E1C")
    print("====================================================================================================")
    print(f"  KAIROS: Erudite Teacher & Master Architect • AMD Ryzen AI 7 ({hw_info.max_npu_tops} TOPS)")
    print(f"  Hardware Security: AUTHENTICATED ({auth_mode}) • Sovereign Autonomous Agent")
    print("  Type your message, ask a question, or assign an engineering task. Type 'exit' to quit.")
    print("====================================================================================================\n")


async def run_interactive_shell(fallback_passphrase: str = None, agents_dir: str = None):
    """
    Launches an autonomous agentic console for KAIROS.
    """
    token_meta = HardwareTokenGuard.enforce_token_lock(fallback_passphrase=fallback_passphrase)
    auth_mode = "SanDisk USB Token" if token_meta.get("mode") != "FALLBACK_AUTHENTICATED" else "Emergency Recovery Key"
    hw_info = RyzenHardwareManager.inspect_ryzen_ai_hardware()

    agentic_engine = KairosAgenticEngine()

    print_clean_header(auth_mode, hw_info)

    # Initial Active Greeting
    startup_msg = agentic_engine.execute_agentic_turn("greet me", hw_info)
    print(f"\nKAIROS:\n{startup_msg}\n")

    while True:
        try:
            user_input = input("You > ").strip()
            if not user_input:
                continue

            lower_cmd = user_input.lower()

            if lower_cmd in ["exit", "quit", "q", ":q"]:
                print("\nKAIROS: State synchronized to local database. Stand firm in your sovereignty, Master Architect. Farewell!\n")
                break

            if lower_cmd in ["clear", "cls"]:
                os.system("cls" if os.name == "nt" else "clear")
                print_clean_header(auth_mode, hw_info)
                continue

            if lower_cmd == "/telemetry":
                statuses = agentic_engine.orchestrator.bus.get_all_agent_statuses()
                print("\n[ A2A DEEP STATE TELEMETRY ]")
                for aid, state in statuses.items():
                    print(f" - [{aid}] Status: {state.get('status')} | Action: {state.get('current_action', 'N/A')} | Tasks: {state.get('tasks_completed')} | Compute: {state.get('total_compute_time', 0):.3f}s")
                print()
                continue

            # Execute full autonomous agentic cycle
            response_text = agentic_engine.execute_agentic_turn(user_input, hw_info)

            print(f"\nKAIROS:\n{response_text}\n")

        except KeyboardInterrupt:
            print("\nKAIROS: Session interrupted. Type 'exit' to quit.\n")
            break
