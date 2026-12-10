import json
import requests
import uuid
from pathlib import Path

COMFY_SERVER = "http://127.0.0.1:8188"
PROJECT_ROOT = Path(__file__).resolve().parents[2]
WORKFLOW_PATH = PROJECT_ROOT / "workflows" / "workflow_vton_template.json"

class VTONPipeline:
    def __init__(self):
        self.client_id = f"vton_{uuid.uuid4().hex[:8]}"

    def load_workflow(self, path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def set_image(self, workflow, node_id, image_path):
        workflow[node_id]["inputs"]["image"] = image_path

    def set_prompt(self, workflow, node_id, text):
        workflow[node_id]["inputs"]["text"] = text

    def submit(self, workflow):
        payload = {
            "prompt": workflow,
            "client_id": self.client_id
        }
        resp = requests.post(f"{COMFY_SERVER}/prompt", json=payload, timeout=30)
        resp.raise_for_status()
        return resp.json()

if __name__ == "__main__":
    pipeline = VTONPipeline()

    workflow = pipeline.load_workflow(WORKFLOW_PATH)

    result = pipeline.submit(workflow)
    print("✅ VTON task submitted:", result["prompt_id"])
