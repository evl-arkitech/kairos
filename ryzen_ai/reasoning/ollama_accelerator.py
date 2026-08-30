"""
E V O L V 3 D  A R K I T E C H T U R E
Ollama Edge Accelerator & Semantic Cache Router
Bypasses local Ollama generation if a mathematical collision is found in the Cloudflare edge cache.
"""

import aiohttp
import hashlib
import json
import logging
import time
from typing import Dict, Any

import sys
import os
# Inject the root Kairos directory into the Python path to locate the MCP client
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from kairos_mcp_client import KairosMCPClient

logger = logging.getLogger("kairos.ollama_accelerator")

class OllamaEdgeAccelerator:
    _shared_session: aiohttp.ClientSession = None

    def __init__(self, ollama_url: str = "http://127.0.0.1:11434/api/generate", mcp_client: KairosMCPClient = None):
        self.ollama_url = ollama_url
        self.mcp = mcp_client or KairosMCPClient()
        self.model = "qwen2.5-coder:7b" # Default model

    @classmethod
    def get_session(cls) -> aiohttp.ClientSession:
        """KAIROS OPTIMIZATION: Singleton TCP Connection Pooling.
        Eliminates the SYN/ACK handshake penalty (seconds of latency saved over thousands of agent calls)."""
        if cls._shared_session is None or cls._shared_session.closed:
            connector = aiohttp.TCPConnector(limit=100, keepalive_timeout=3600)
            cls._shared_session = aiohttp.ClientSession(connector=connector)
        return cls._shared_session

    async def close(self):
        if self._shared_session and not self._shared_session.closed:
            await self._shared_session.close()

    def _hash_prompt(self, prompt: str) -> str:
        """Calculates a deterministic SHA-256 hash of the prompt for O(1) edge lookup."""
        return hashlib.sha256(prompt.encode('utf-8')).hexdigest()

    async def _query_local_ollama(self, prompt: str) -> str:
        """Executes the standard local Ollama generation using high-velocity persistent sockets."""
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "keep_alive": "24h" # Secondary hardware enforcement preventing model unloads
        }
        
        session = self.get_session()
        try:
            async with session.post(self.ollama_url, json=payload) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get("response", "")
                else:
                    logger.error(f"Local Ollama Error: {response.status}")
                    return ""
        except Exception as e:
            logger.error(f"Failed to connect to local Ollama at {self.ollama_url}: {e}")
            return ""

    async def generate(self, prompt: str) -> Dict[str, Any]:
        """
        KAIROS DYNAMIC ROUTING:
        1. Hash prompt.
        2. Query Cloudflare Edge D1.
        3. If HIT, return edge response (milliseconds).
        4. If MISS, execute local Ollama (seconds).
        5. Write result back to Edge D1.
        """
        start_time = time.time()
        prompt_hash = self._hash_prompt(prompt)
        
        # 1. Edge Lookup
        logger.info(f"Querying Edge Cache for Prompt Hash: {prompt_hash[:8]}...")
        cache_res = await self.mcp.call_tool("check_ollama_cache", {"prompt_hash": prompt_hash})
        
        edge_text = ""
        if cache_res and "content" in cache_res and len(cache_res["content"]) > 0:
            edge_text = cache_res["content"][0].get("text", "")

        if edge_text and edge_text != "__CACHE_MISS__":
            elapsed = (time.time() - start_time) * 1000
            logger.info(f"EDGE CACHE HIT! Bypassed local NPU. Latency: {elapsed:.2f}ms")
            return {
                "response": edge_text,
                "source": "cloudflare_edge",
                "latency_ms": elapsed
            }

        # 2. Local Ollama Fallback
        logger.info("EDGE CACHE MISS. Executing Heavy Local NPU Pipeline...")
        ollama_start = time.time()
        local_response = await self._query_local_ollama(prompt)
        ollama_elapsed = (time.time() - ollama_start) * 1000
        
        if local_response:
            # 3. Asynchronously Store in Edge Cache
            logger.info("Local generation complete. Hardwiring result into Cloudflare D1 Edge...")
            await self.mcp.call_tool("write_ollama_cache", {
                "prompt_hash": prompt_hash,
                "response": local_response
            })
            
        total_elapsed = (time.time() - start_time) * 1000
        return {
            "response": local_response,
            "source": "local_ollama",
            "latency_ms": total_elapsed
        }

async def demo_accelerator():
    accelerator = OllamaEdgeAccelerator()
    test_prompt = "Explain the mathematics of the Cook-Torrance BRDF."
    
    print("\n--- FIRST RUN (EXPECT LOCAL OLLAMA) ---")
    res1 = await accelerator.generate(test_prompt)
    print(f"Source: {res1['source']} | Latency: {res1['latency_ms']:.2f}ms")
    
    print("\n--- SECOND RUN (EXPECT EDGE CACHE HIT) ---")
    res2 = await accelerator.generate(test_prompt)
    print(f"Source: {res2['source']} | Latency: {res2['latency_ms']:.2f}ms")

if __name__ == "__main__":
    import asyncio
    logging.basicConfig(level=logging.INFO)
    asyncio.run(demo_accelerator())
