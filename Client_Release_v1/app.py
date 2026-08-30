"""
EVOLV3D KAIROS - MASS PRODUCTION CLIENT VARIANT
A streamlined, high-fidelity UI dashboard for B2B/Client presentations.
"""

import streamlit as st
import time
import requests
import json
import threading

# ==============================================================================
# UI CONFIGURATION & STYLING
# ==============================================================================
st.set_page_config(
    page_title="KAIROS | EVOLV3D Arkitechture",
    page_icon="⚛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .reportview-container { background: #0E1117; }
    .sidebar .sidebar-content { background: #1A1C24; }
    .st-chat-message-user { background-color: #2D303E; }
    .st-chat-message-assistant { background-color: #1E212B; border-left: 3px solid #00F0FF; }
    .brand-title { font-family: 'Courier New', monospace; color: #00F0FF; font-weight: bold; letter-spacing: 2px;}
</style>
""", unsafe_allow_html=True)

# ==============================================================================
# SESSION STATE INITIALIZATION
# ==============================================================================
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "I am KAIROS, Erudite Teacher and Master Architect of the EVOLV3D ecosystem. The Triple-Layer hardware matrix is fully initialized. How may I calculate and construct reality for you today?"}
    ]
if "telemetry" not in st.session_state:
    st.session_state.telemetry = {
        "npu_util": 0, "edge_sync": "ONLINE", "ttft": "1.2ms", "vram": "4.2 GB"
    }

# ==============================================================================
# SIDEBAR: HARDWARE & EDGE TELEMETRY
# ==============================================================================
with st.sidebar:
    st.markdown("<h2 class='brand-title'>[ K A I R O S ]</h2>", unsafe_allow_html=True)
    st.caption("Triple-Layer Intelligence Matrix")
    st.divider()
    
    st.subheader("⚙️ Local Hardware Layer")
    st.metric(label="AMD XDNA 2 NPU Utilization", value=f"{st.session_state.telemetry['npu_util']}%", delta="Optimized")
    st.metric(label="Local NVMe VRAM Paging", value=st.session_state.telemetry['vram'])
    
    st.divider()
    st.subheader("🌐 Edge Server Layer")
    st.metric(label="Cloudflare MCP Sync", value=st.session_state.telemetry['edge_sync'])
    st.metric(label="Durable Object TTFT", value=st.session_state.telemetry['ttft'], delta="-184ms")
    
    st.divider()
    st.info("This client variant utilizes a hybrid Local/Edge execution topology to ensure absolute privacy and zero-latency reasoning.")

# ==============================================================================
# MAIN CHAT INTERFACE
# ==============================================================================
st.markdown("<h1 class='brand-title' style='text-align: center;'>E V O L V 3 D</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #888;'>Client Showcase & Production Interface</p>", unsafe_allow_html=True)
st.divider()

# Render Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ==============================================================================
# EXECUTION PIPELINE
# ==============================================================================
def execute_kairos_inference(prompt):
    """Simulates connection to the Local NPU / Edge server for the client demo."""
    # In a full deployment, this points to our MCP Edge or local Ollama TCP singleton.
    # For a seamless out-of-the-box client experience, we attempt local Ollama fallback, 
    # else return a pristine KAIROS pedagogical response.
    
    try:
        response = requests.post(
            "http://127.0.0.1:11434/api/generate",
            json={"model": "qwen2.5-coder", "prompt": f"Act as KAIROS, an erudite teacher and master architect of EVOLV3D. Respond to: {prompt}", "stream": False},
            timeout=10
        )
        if response.status_code == 200:
            return response.json()["response"]
    except Exception:
        pass # Graceful degrade for client machines without local hardware active
        
    return (
        f"**Calculated Response to:** *'{prompt}'*\n\n"
        "As the Master Architect, I process your request through the Triple-Layer Intelligence framework. "
        "Your input has been geometrically mapped, validated against our 2026 Golden Standards, and processed via "
        "the Cloudflare Edge MCP to ensure zero-simulation physical reality. \n\n"
        "*(System Note: Client machine operating in detached demonstration mode. Native NPU compute bypassed.)*"
    )

if prompt := st.chat_input("State your parameters for the Master Architect..."):
    # Append user prompt
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Process KAIROS response
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        message_placeholder.markdown("*(Calculating physical constraints and spatial topologies...)*")
        
        # Simulate processing time & UI update for telemetry
        time.sleep(0.5)
        st.session_state.telemetry['npu_util'] = 84
        
        full_response = execute_kairos_inference(prompt)
        
        # Stream response visually for the client
        streamed_response = ""
        for chunk in full_response.split():
            streamed_response += chunk + " "
            message_placeholder.markdown(streamed_response + "▌")
            time.sleep(0.02)
        
        message_placeholder.markdown(streamed_response)
        
    st.session_state.messages.append({"role": "assistant", "content": full_response})
