import runpod
import requests
import subprocess
import tempfile
import base64
import os

def handler(job):
    input_data = job["input"]
    segments = input_data.get("segments", [])
    
    if not segments:
        return {"error": "No segments provided"}
    
    with tempfile.TemporaryDirectory() as tmpdir:
        # Download all segments
        local_files = []
        for i, url in enumerate(segments):
            local_path = os.path.join(tmpdir, f"seg_{i:03d}.webm")
            resp = requests.get(url)
            with open(local_path, "wb") as f:
                f.write(resp.content)
            local_files.append(local_path)
        
        # Create concat list
        list_path = os.path.join(tmpdir, "list.txt")
        with open(list_path, "w") as f:
            for lf in local_files:
                f.write(f"file '{lf}'\n")
        
        # FFmpeg concat
        output = os.path.join(tmpdir, "final.webm")
        cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_path, "-c", "copy", output]
        subprocess.run(cmd, capture_output=True)
        
        # Return base64
        with open(output, "rb") as f:
            video_b64 = base64.b64encode(f.read()).decode()
        
        return {"video_base64": video_b64}

runpod.serverless.start({"handler": handler})
