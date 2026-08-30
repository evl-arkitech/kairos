import subprocess
import json

def inject_music_standards_to_edge():
    # 2026 Golden Standards for Music Production & DSP
    standards = [
        (
            "MACK_ATTACK_DSP_001",
            "2026 Golden Standards: Mastering & LUFS",
            "Enforce strict integrated LUFS targets: -14 LUFS (True Peak -1dBTP) for streaming platforms (Spotify/Apple Music), and -9 LUFS for club/EDM environments. Utilize 32-bit float / 96kHz processing chains to eliminate internal DSP clipping."
        ),
        (
            "MACK_ATTACK_DSP_002",
            "2026 Golden Standards: Spectral & Phase Alignment",
            "Mandate dynamic multi-band sidechain compression to dynamically carve out conflicting frequencies between 808 kicks and sub-basses. Ensure absolute phase-alignment across all layered synthesizers to prevent destructive comb filtering."
        ),
        (
            "MACK_ATTACK_DSP_003",
            "2026 Golden Standards: AI Sound Generation",
            "For neural synthesis, reject low-res spectograms. Enforce high-fidelity spectral morphing, transient preservation during AI stem separation, and formants-preserving pitch correction on vocal chains."
        )
    ]
    
    print("Preparing to inject Mack Attack Music Production Standards into Cloudflare Edge Server (D1)...")
    
    for sector, label, text in standards:
        query = f"INSERT OR REPLACE INTO agent_memories (memory_id, context, agent_id, importance_score) VALUES ('{sector}', '{text}', 'mack_attack_dsp', 1.0);"
        
        cmd = [
            "npx", "wrangler", "d1", "execute", "evolv3d_db",
            "--command", query,
            "--remote"
        ]
        
        print(f"Executing injection for: {label}")
        try:
            # We run this from the cloudflare_mcp directory to ensure wrangler bindings work
            result = subprocess.run(cmd, cwd=r"C:\\Users\\evlga\\Desktop\\Kairos\\cloudflare_mcp", capture_output=True, text=True, check=True, shell=True)
            print(f" -> SUCCESS: Edge D1 Accepted.")
        except subprocess.CalledProcessError as e:
            print(f" -> FAILED. Error: {e.stderr}")

if __name__ == "__main__":
    inject_music_standards_to_edge()
