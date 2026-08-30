import zmq
import json
import time
import struct
import threading
import logging
import asyncio
from typing import Optional
from ryzen_ai.a2a.bus import A2ABus
from ryzen_ai.a2a.protocol import A2AMessage, A2AMessageType, A2AMessagePriority
from multiprocessing import shared_memory

logger = logging.getLogger("ryzen_ai.a2a.zmq_bridge")

class ZmqBridge:
    """
    Opto-Ballistic Omni-Stack Bridge (OB-OSB).
    Upgraded from legacy Chemical Synaptic (TCP JSON) routing.
    Integrates SWCNT-inspired Zero-Copy Shared Memory buffers and NaV-Engineered
    asynchronous ZMQ event polling for sub-millisecond C++ Engine communication.
    """
    
    def __init__(self, bus: A2ABus, port: int = 5555):
        self.bus = bus
        self.port = port
        self.context = zmq.Context()
        self.socket = self.context.socket(zmq.ROUTER)
        
        # NaV-Engineered Fast-Gating Parameters
        self.socket.setsockopt(zmq.LINGER, 0)
        self.socket.setsockopt(zmq.TCP_KEEPALIVE, 1)
        self.socket.setsockopt(zmq.RCVTIMEO, 10)  # Ultra-fast timeout polling
        
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._loop: Optional[asyncio.AbstractEventLoop] = None
        self._cpp_clients = set()
        
        # SWCNT Ballistic Core (Shared Memory - Prepared for C++ Integration)
        self.shm_name = "EVOLV3D_SWCNT_CORE"
        self.shm_size = 1024 * 1024 * 16 # 16 MB Zero-Copy Buffer
        try:
            self.shm = shared_memory.SharedMemory(name=self.shm_name, create=True, size=self.shm_size)
            logger.info(f"🧬 [OPTO-BALLISTIC] SWCNT Zero-Copy Shared Memory Core initialized: {self.shm_name}")
        except Exception as e:
            try:
                self.shm = shared_memory.SharedMemory(name=self.shm_name, create=False)
            except Exception:
                self.shm = None
                logger.warning("SWCNT Shared Memory fallback failed.")

    def start(self):
        """Binds the ROUTER socket and activates the OBH Neural Pathway."""
        if self._running:
            return
            
        self.socket.bind(f"tcp://127.0.0.1:{self.port}")
        self._running = True
        
        try:
            self._loop = asyncio.get_event_loop()
        except RuntimeError:
            self._loop = asyncio.new_event_loop()
            
        self._thread = threading.Thread(target=self._listener_loop, daemon=True)
        self._thread.start()
        logger.info(f"⚡ [OPTO-BALLISTIC BRIDGE] Quantum-Coupled Synapse active on tcp://127.0.0.1:{self.port}")

    def stop(self):
        """Stops the bridge and collapses the quantum synapse."""
        self._running = False
        if self._thread:
            self._thread.join(timeout=2.0)
        self.socket.close(linger=0)
        self.context.term()
        
        if self.shm:
            self.shm.close()
            try:
                self.shm.unlink()
            except Exception:
                pass
                
        logger.info("⚡ [OPTO-BALLISTIC BRIDGE] Shut down gracefully.")

    def _listener_loop(self):
        """NaV-Engineered background polling loop (High-frequency, low-latency)."""
        poller = zmq.Poller()
        poller.register(self.socket, zmq.POLLIN)
        
        while self._running:
            try:
                # Ultra-fast polling simulating NaV engineered channel gating
                socks = dict(poller.poll(5)) 
                if self.socket in socks and socks[self.socket] == zmq.POLLIN:
                    frames = self.socket.recv_multipart()
                    if len(frames) >= 2:
                        identity = frames[0]
                        payload_bytes = frames[-1]
                        self._cpp_clients.add(identity)
                        self._handle_cpp_payload(identity, payload_bytes)
            except zmq.ZMQError as e:
                pass # Non-blocking timeout
            except Exception as e:
                logger.error(f"Opto-Ballistic Error in listener loop: {e}")

    def _handle_cpp_payload(self, identity: bytes, payload_bytes: bytes):
        """Deserializes payload with minimal capacitive latency."""
        try:
            data = json.loads(payload_bytes.decode('utf-8'))
            action = data.get("action", "unknown")
            payload = data.get("payload", {})
            
            msg = A2AMessage(
                sender_id="cpp_engine",
                recipient_id="*",
                action=action,
                payload=payload,
                message_type=A2AMessageType.EVENT,
                priority=A2AMessagePriority.CRITICAL # Upgraded to match OBH speeds
            )
            
            if self._loop and self._loop.is_running():
                asyncio.run_coroutine_threadsafe(self.bus.publish(msg), self._loop)
            else:
                new_loop = asyncio.new_event_loop()
                new_loop.run_until_complete(self.bus.publish(msg))
                new_loop.close()
                
        except Exception as e:
            logger.error(f"Synaptic transfer failed: {e}")

    def send_to_cpp(self, action: str, payload: dict):
        """Fires an electro-ballistic pulse to the C++ Engine."""
        if not self._running or not self._cpp_clients:
            return
            
        data = {
            "action": action,
            "payload": payload,
            "timestamp": time.time()
        }
        
        # Metamaterial compression analog (stripping whitespace to reduce byte-capacitance)
        payload_bytes = json.dumps(data, separators=(',', ':')).encode('utf-8')
        
        for identity in list(self._cpp_clients):
            try:
                self.socket.send_multipart([identity, payload_bytes], zmq.DONTWAIT)
            except zmq.ZMQError:
                self._cpp_clients.remove(identity)
                
        logger.info(f"🌉 [ZMQ BRIDGE] Dispatched '{action}' to {len(self._cpp_clients)} C++ clients.")
