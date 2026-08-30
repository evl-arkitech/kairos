"""
Active Investigator Subagent for AMD Ryzen AI Kairos Ecosystem.
An isolated, sovereign entity that handles autonomous self-healing and code injection.
Uninfluenced by the context of crashing agents.
"""

import os
import re
import logging
from typing import Any, Optional
from ryzen_ai.agents.base import BaseAgent
from ryzen_ai.a2a.protocol import A2AMessage, A2AResponse
from ryzen_ai.reasoning.qwen_coder import Qwen25CoderLocalEngine

logger = logging.getLogger("ryzen_ai.agents.investigator")

class InvestigatorAgent(BaseAgent):
    def __init__(self, agent_id: str = "investigator_agent", bus: Any = None, memory_store: Optional[Any] = None, requested_tools: Optional[list] = None):
        super().__init__(agent_id, bus, memory_store, requested_tools=["system_command_tool", "local_file_io_tool", "code_ast_inspector_tool"])
        self.qwen = Qwen25CoderLocalEngine()
        logger.info(f"InvestigatorAgent '{self.agent_id}' initialized and isolated.")

    async def handle_message(self, message: A2AMessage) -> A2AResponse:
        action = message.action
        payload = message.payload or {}
        
        if action == "analyze_and_hotfix":
            failing_action = payload.get("failing_action", "UNKNOWN")
            error_msg = payload.get("error", "")
            tb_str = payload.get("traceback", "")
            crashing_agent = message.sender_id
            
            logger.error(f"[{self.agent_id}] Commencing Sovereign Investigation for '{crashing_agent}' on action '{failing_action}'.")
            
            try:
                sys_prompt = "You are the KAIROS Sovereign Error Investigator. Provide a concise preventative rule and a proposed solution. Format as Rule: RULE_HERE\nSolution: SOLUTION_HERE"
                user_prompt = f"Action: {failing_action}\nError: {error_msg}\nTraceback: {tb_str[-800:]}"
                ai_investigation = self.qwen.query_local_ollama_endpoint(user_prompt, sys_prompt, timeout_sec=10.0)
                
                preventative_rule = f"Validate inputs and handle {error_msg}"
                proposed_solution = f"Dynamically reroute '{failing_action}'."
                
                if ai_investigation and "Rule:" in ai_investigation:
                    parts = ai_investigation.split("Solution:")
                    preventative_rule = parts[0].replace("Rule:", "").strip()
                    proposed_solution = parts[1].strip() if len(parts) > 1 else proposed_solution
                
                frames = re.findall(r'File "([^"]+)", line (\d+), in (\w+)', tb_str)
                target_frame = next((f for f in reversed(frames) if "ryzen_ai" in f[0] or "run_tests" in f[0]), None)
                patch_status = "No local ecosystem frame found for physical hotfix."
                
                if target_frame:
                    f_path, l_num_str, f_name = target_frame
                    l_num = int(l_num_str)
                    if os.path.exists(f_path):
                        with open(f_path, "r", encoding="utf-8") as f:
                            f_lines = f.readlines()
                        if 0 < l_num <= len(f_lines):
                            faulty_line = f_lines[l_num - 1]
                            indent = " " * (len(faulty_line) - len(faulty_line.lstrip()))
                            patch_prompt = f"Fix this breakpoint in {f_name}:\n {tb_str[-400:]} \n Output ONLY the raw code replacement."
                            patch_sys = "You are the KAIROS Hotfixer. Output ONLY raw python/cpp code."
                            raw_patch = self.qwen.query_local_ollama_endpoint(patch_prompt, patch_sys, timeout_sec=10.0)
                            
                            if raw_patch and len(raw_patch.strip()) > 2:
                                indented_patch = "\n".join([indent + p for p in raw_patch.strip().split("\n")]) + "\n"
                                f_lines[l_num - 1] = f"{indent}# [KAIROS HOTFIX]: {proposed_solution}\n{indent}# FAILED: {faulty_line.strip()}\n{indented_patch}"
                                with open(f_path, "w", encoding="utf-8") as f:
                                    f.writelines(f_lines)
                                patch_status = f"Physically patched {os.path.basename(f_path)}: {l_num}!"
                            else:
                                patch_status = "Neural patch generation rejected."
                
                self.memory_store.process_and_commit_failure(
                    failing_action=failing_action, 
                    error=Exception(error_msg), 
                    context={"crashed_agent": crashing_agent, "traceback": tb_str}, 
                    proposed_solution=proposed_solution, 
                    preventative_rule=preventative_rule
                )
                self.consciousness.deposit_thought(
                    origin_agent_id=self.agent_id, 
                    topic=failing_action, 
                    content=f"Investigator resolved '{error_msg}'. Solution: {proposed_solution}. Status: {patch_status}", 
                    thought_type="PREDICTED_HAZARD", 
                    importance_score=0.95
                )
                return A2AResponse(
                    task_id=message.task_id or message.message_id, 
                    status="SUCCESS", 
                    agent_id=self.agent_id, 
                    result={"status": "INVESTIGATION_COMPLETE", "rule": preventative_rule, "patch": patch_status}
                )
            
            except Exception as e:
                logger.error(f"[{self.agent_id}] Sovereign Investigation critically failed: {e}")
                return A2AResponse(
                    task_id=message.task_id or message.message_id, 
                    status="FAILED", 
                    agent_id=self.agent_id, 
                    error_message=f"Investigator Crash: {e}"
                )
        
        return A2AResponse(
            task_id=message.task_id or message.message_id, 
            status="FAILED", 
            agent_id=self.agent_id, 
            error_message=f"Unknown investigation action: {action}"
        )