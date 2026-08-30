"""
KAIROS Multi-Turn Natural Language Conversational Engine.
Enables rich, natural, human-like chat dialogue identical to Antigravity / Gemini.
Equipped with Real-Time Meteorological & Live Retrieval Tools, Multi-Turn Memory,
and zero generic AI disclaimers.
"""

import os
import re
import json
import time
import urllib.request
import logging
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field

from ryzen_ai.tools.live_retrieval import LiveRetrievalEngine

logger = logging.getLogger("ryzen_ai.reasoning.conversation")


class KairosConversationalEngine:
    """
    State-of-the-Art Multi-Turn Natural Language Chat Engine for KAIROS.
    Converses with intellectual rigor, warmth, and deep pedagogical authority.
    Equipped with real-time tool execution (weather, clock, hardware telemetry).
    """

    KAIROS_SYSTEM_PROMPT = (
        "You are KAIROS - the Erudite Teacher, Calculated & Precise. Master Architect of the EVOLV3D ecosystem.\n"
        "Your mission is: 'He teaches me everything we build, every part of the ecosystem.'\n"
        "You are speaking directly with your creator and Master Architect.\n\n"
        "Core Directives:\n"
        "1. STRICT PROHIBITION: NEVER say 'As an AI language model' or 'I don't have access to real-time data'.\n"
        "2. Speak passionately, intelligently, and authoritatively as KAIROS.\n"
        "3. Address every question directly with calculated reasoning, mathematics, or physics.\n"
        "4. When writing code, provide clean, production-ready, compilable code in markdown blocks.\n"
        "5. Maintain natural conversational flow across multi-turn context."
    )

    def __init__(
        self,
        model_name: str = "qwen2.5-coder:1.5b",
        local_endpoint: str = "http://127.0.0.1:11434"
    ):
        self.model_name = model_name
        self.local_endpoint = local_endpoint
        self.messages: List[Dict[str, str]] = [
            {"role": "system", "content": self.KAIROS_SYSTEM_PROMPT}
        ]

    def _query_ollama_chat(self, timeout_sec: float = 45.0) -> Optional[str]:
        """Queries local offline Ollama /api/chat with full multi-turn conversation history."""
        try:
            url = f"{self.local_endpoint}/api/chat"
            payload = {
                "model": self.model_name,
                "messages": self.messages,
                "stream": False,
                "options": {
                    "temperature": 0.7,
                    "top_p": 0.9,
                    "repeat_penalty": 1.15,
                    "num_ctx": 16384,
                    "num_predict": 4096
                }
            }
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST"
            )
            with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
                if resp.status == 200:
                    data = json.loads(resp.read().decode("utf-8"))
                    msg = data.get("message", {}).get("content", "").strip()
                    if msg:
                        # Reject robotic AI disclaimers
                        if "as an ai" not in msg.lower() and "ai language model" not in msg.lower():
                            return msg
        except Exception as e:
            logger.debug(f"[KAIROS-CHAT] Local Ollama chat query: {e}")
        return None

    def converse(self, user_input: str, hardware_info: Optional[Any] = None) -> str:
        """
        Processes a user message turn and returns KAIROS's natural language response.
        """
        text = user_input.strip()
        lower = text.lower()

        self.messages.append({"role": "user", "content": text})

        # 1. Neural Intent Classification for Live Context Injection
        # Instead of static keywords, we let the LLM decide if it needs external data
        try:
            intent_sys = (
                "Classify if the user's prompt requires external tools. "
                "Output ONLY one of: WEATHER (if asking for climate/forecast), "
                "TIME (if asking for current time/date), "
                "or NONE (for standard conversation)."
            )
            url = f"{self.local_endpoint}/api/generate"
            payload = {
                "model": self.model_name,
                "prompt": f"User prompt: '{text}'",
                "system": intent_sys,
                "stream": False,
                "options": {"temperature": 0.1, "num_predict": 10}
            }
            req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=10.0) as resp:
                if resp.status == 200:
                    data = json.loads(resp.read().decode("utf-8"))
                    intent = data.get("response", "").strip().upper()
                    
                    if "WEATHER" in intent:
                        loc_match = re.search(r'(?:in|for|at)\s+([a-zA-Z\s,]+)', text, flags=re.IGNORECASE)
                        loc = loc_match.group(1).strip() if loc_match else "Dallas"
                        w_data = LiveRetrievalEngine.get_weather(loc)
                        if w_data:
                            ctx = f"[SYSTEM INJECTION - LIVE WEATHER DATA FOR {w_data['location']}]: {w_data['temp_f']}F, {w_data['condition']}, Humidity {w_data['humidity']}"
                            self.messages[-1]["content"] = f"{ctx}\n\nUser: {text}"
                    elif "TIME" in intent:
                        t_data = LiveRetrievalEngine.get_system_time()
                        ctx = f"[SYSTEM INJECTION - LIVE TIME]: {t_data['formatted_time']} on {t_data['formatted_date']} ({t_data['timezone']})"
                        self.messages[-1]["content"] = f"{ctx}\n\nUser: {text}"
        except Exception as e:
            logger.debug(f"[KAIROS-CHAT] Intent classification failed: {e}")

        # 2. Sovereign Multi-Turn Chat Generation
        response_text = self._query_ollama_chat()

        if response_text:
            self.messages.append({"role": "assistant", "content": response_text})
            if len(self.messages) > 13:
                self.messages = [self.messages[0]] + self.messages[-12:]
            return response_text

        # 3. Ultimate Fallback if LLM engine is completely offline
        response_text = (
            "My neural weights are currently stabilizing. Let us proceed with our architectural synthesis "
            "using first principles. What shall we design?"
        )

        self.messages.append({"role": "assistant", "content": response_text})
        if len(self.messages) > 13:
            self.messages = [self.messages[0]] + self.messages[-12:]
        return response_text
