#!/usr/bin/env python3
"""
tian_deploy_hf.py
Hugging Face Deployment & Inference API Testing script for tian-rw1.
Automates model checkpoint uploads and runs verification checks.
"""

import os
import sys
import requests
import json

def get_credentials():
    token = os.getenv("HUGGINGFACE_TOKEN")
    repo_id = os.getenv("HUGGINGFACE_REPO", "muraho-ai/tian-rw1-model")
    
    if not token:
        print("⚠️ HUGGINGFACE_TOKEN environment variable not set.")
        token = input("Please enter your Hugging Face API Token (Write permission required): ").strip()
    return token, repo_id

def upload_to_huggingface(token, repo_id):
    local_dir = "./tian-rw1-final-model"
    if not os.path.exists(local_dir):
        print(f"❌ Local model directory '{local_dir}' not found.")
        print("💡 Please make sure you trained the model first using tian_train.py.")
        sys.exit(1)
        
    print(f"☁️ Uploading '{local_dir}' to Hugging Face repo '{repo_id}'...")
    try:
        from huggingface_hub import HfApi, login
        login(token=token)
        api = HfApi()
        
        api.create_repo(repo_id=repo_id, exist_ok=True, repo_type="model")
        api.upload_folder(
            folder_path=local_dir,
            repo_id=repo_id,
            repo_type="model"
        )
        print(f"✅ Model successfully deployed to: https://huggingface.co/{repo_id}")
    except ImportError:
        print("❌ 'huggingface_hub' library not found. Install via: pip install huggingface_hub")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Hugging Face Upload failed: {e}")
        sys.exit(1)

def test_deployed_inference(token, repo_id):
    api_url = f"https://api-inference.huggingface.co/models/{repo_id}"
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    
    payload = {
        "inputs": "<|im_start|>system\nYou are tian-rw1, a mental wellness agent.<|im_end|>\n<|im_start|>user\nNdumva mfite umuhangayiko uyu munsi.<|im_end|>\n<|im_start|>assistant\n",
        "parameters": {
            "max_new_tokens": 100,
            "temperature": 0.7
        }
    }
    
    print(f"⚡ Testing live inference endpoint: {api_url}")
    try:
        response = requests.post(api_url, json=payload, headers=headers)
        if response.status_code == 200:
            print("✅ Live response received:")
            print(json.dumps(response.json(), indent=2, ensure_ascii=False))
        elif response.status_code == 503:
            print("⏳ Model is loading on Hugging Face Server. Try again shortly.")
            print("API response:", response.json())
        else:
            print(f"❌ API returned status code {response.status_code}")
            print("Error details:", response.text)
    except Exception as e:
        print(f"❌ Connection error: {e}")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--test-only":
        token, repo_id = get_credentials()
        test_deployed_inference(token, repo_id)
    else:
        token, repo_id = get_credentials()
        upload_to_huggingface(token, repo_id)
        test_deployed_inference(token, repo_id)
