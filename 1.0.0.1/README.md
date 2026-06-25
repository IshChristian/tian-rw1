<div align="center">

```
████████╗██╗ █████╗ ███╗   ██╗      ██████╗ ██╗    ██╗ ██╗
╚══██╔══╝██║██╔══██╗████╗  ██║      ██╔══██╗██║    ██║███║
   ██║   ██║███████║██╔██╗ ██║█████╗██████╔╝██║ █╗ ██║╚██║
   ██║   ██║██╔══██║██║╚██╗██║╚════╝██╔══██╗██║███╗██║ ██║
   ██║   ██║██║  ██║██║ ╚████║      ██║  ██║╚███╔███╔╝ ██║
   ╚═╝   ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝      ╚═╝  ╚═╝ ╚══╝╚══╝  ╚═╝
```

# tian-rw1 · AI Mental Wellness Voice Agent

**Multilingual · Privacy-First · Culturally Aware · East Africa**

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![Languages](https://img.shields.io/badge/Languages-Kinyarwanda%20|%20English%20|%20Swahili%20|%20French-6366f1?style=flat-square)](.)
[![Dataset](https://img.shields.io/badge/Dataset-3%2C021%20examples-10b981?style=flat-square)](./tian-data/)
[![License](https://img.shields.io/badge/License-MIT-f43f5e?style=flat-square)](./LICENSE)
[![Colab](https://img.shields.io/badge/Google%20Colab-Ready-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](./tian_rw1_colab.ipynb)

*A compassionate, non-judgmental AI companion for mental wellness, addiction recovery, and emotional support — built for Rwanda and East Africa.*

</div>

---

## 🌿 Introduction

**tian-rw1** is an open-source, production-ready AI mental wellness voice agent designed specifically for Rwanda and the wider East African region. It speaks four languages natively and understands the cultural context of its users.

Unlike generic chatbots, tian-rw1 is:

- 🧠 **Therapeutically grounded** — responses are built on CBT, ACT, Mindfulness, and Positive Psychology
- 🌍 **Culturally aware** — trained on real mental health conversations with East African context
- 🔒 **Privacy-first** — user consent controls everything; memory can be erased with one command
- 🚨 **Crisis-safe** — detects self-harm language in all 4 languages and routes to Rwanda's **114 helpline**
- ⚡ **Low-resource optimized** — runs on Google Colab Free Tier (T4 GPU) or a basic CPU

### Supported Languages

| Language | Code | Greeting Example |
|---|---|---|
| 🇷🇼 Kinyarwanda | `kin` | *Muraho! Ndi tian-rw1…* |
| 🇬🇧 English | `eng` | *Hello! I'm tian-rw1…* |
| 🇹🇿 Swahili | `swa` | *Habari! Mimi ni tian-rw1…* |
| 🇫🇷 French | `fra` | *Bonjour ! Je suis tian-rw1…* |

### What tian-rw1 Can Help With

- 😔 **Stress & Anxiety** — grounding techniques, breathwork, 5-4-3-2-1 method
- 🍺 **Alcohol Recovery** — craving management, habit loop rewiring, streak tracking
- 📵 **Pornography & Masturbation Recovery** — dopamine reset strategies, environmental design
- 😢 **Emotional Support** — empathetic listening, reflection, validation
- 📚 **Student & Youth Support** — exam stress, Pomodoro study blocks, career anxiety
- 😴 **Sleep Hygiene** — 4-7-8 breathing, screen habits, bedtime routines
- 🎯 **Life Coaching** — goal setting, habit building, progress tracking

> ⚠️ **Disclaimer**: tian-rw1 is an AI companion, not a licensed therapist or doctor. It will never diagnose, prescribe, or impersonate a medical professional. For clinical care, always consult a qualified healthcare provider.

---

## 🏛️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     User Input Layer                        │
│              Voice (Mic) ──── Text (Keyboard)               │
└────────────────────────┬────────────────────────────────────┘
                         │
                ┌────────▼────────┐
                │  STT Pipeline   │  ← Faster Whisper (tiny/base)
                │  tian_voice.py  │  ← gTTS fallback
                └────────┬────────┘
                         │
          ┌──────────────▼──────────────┐
          │      Memory System          │  ← tian_memory.py
          │  Profile · Streaks · Facts  │  ← User consent gated
          └──────────────┬──────────────┘
                         │
          ┌──────────────▼──────────────┐
          │      Safety Auditor         │  ← tian_safety.py
          │  Crisis Detection · 114     │  ← 4-language patterns
          │  Response Validation        │  ← Boundary enforcement
          └──────────────┬──────────────┘
                         │
          ┌──────────────▼──────────────┐
          │       RAG System            │  ← tian_rag.py
          │  TF-IDF Cosine Similarity   │  ← WHO guidelines
          │  No vector DB required      │  ← Works offline
          └──────────────┬──────────────┘
                         │
          ┌──────────────▼──────────────┐
          │     LLM Core (tian-rw1)     │  ← Qwen 2.5 3B Instruct
          │  4-bit QLoRA Fine-tuned     │  ← 3,021 training examples
          │  ChatML format              │  ← System/User/Assistant
          └──────────────┬──────────────┘
                         │
          ┌──────────────▼──────────────┐
          │      TTS Pipeline           │  ← Piper TTS (fast)
          │  tian_voice.py              │  ← gTTS / mock fallback
          └──────────────┬──────────────┘
                         │
                ┌────────▼────────┐
                │  User Response  │  Voice + Text
                └─────────────────┘
```

---

## 📁 Project Structure

```
tia-modal-beta/1.0.0.1/
│
├── 📊 DATA
│   ├── dataset/
│   │   └── train.csv              # 449MB real mental health conversations
│   └── tian-data/
│       ├── tian_rw1_dataset.json  # Prepared training dataset (3,021 examples)
│       └── tian_evaluation_report.txt
│
├── 🧠 CORE PIPELINE
│   ├── prepare_dataset.py         # Parse train.csv + inject greetings → JSON
│   ├── tian_train.py              # QLoRA fine-tuning pipeline (Qwen 2.5 3B)
│   ├── tian_evaluate.py           # Multilingual evaluation suite (8 test cases)
│   ├── tian_safety.py             # Crisis detection + response boundary validation
│   ├── tian_memory.py             # Long-term memory with consent management
│   ├── tian_rag.py                # TF-IDF cosine-similarity retrieval system
│   └── tian_voice.py              # Faster Whisper STT + Piper/gTTS TTS
│
├── 🌐 INTERFACES
│   ├── index.html                 # Web portal + Admin dashboard (standalone)
│   ├── tian_gradio_app.py         # Gradio voice playground (Colab share link)
│   └── tian_api_server.py         # FastAPI backend for mobile/web clients
│
├── ☁️ DEPLOYMENT
│   ├── tian_deploy_hf.py          # Hugging Face Hub uploader + API tester
│   ├── tian_rw1_colab.ipynb       # Google Colab end-to-end notebook
│   ├── Dockerfile                 # Container build for FastAPI backend
│   └── docker-compose.yml         # Service orchestration
│
└── 📖 DOCS
    └── README.md                  # This file
```

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.10+**
- **Node.js 18+** (for serving the HTML dashboard locally)
- A **Hugging Face account** (free) for model hosting
- A **Google Colab** account (free) for GPU training

### Option A — Open the Web Dashboard Immediately (No Install)

The `index.html` is a **fully self-contained single file**. Just open it in any browser:

```bash
# Clone the repo
git clone https://github.com/your-org/tian-rw1.git
cd tian-rw1

# Open in browser (any OS)
open index.html          # macOS
xdg-open index.html      # Linux
start index.html         # Windows
```

The dashboard includes the Voice & Text Chat portal, Memory Manager, RAG Knowledge Library, and Admin Analytics — all working locally without a server.

---

### Option B — Full Python Pipeline (Local)

#### 1. Install Python dependencies

```bash
# Core (no ML training — just the pipeline tools)
pip install requests

# Full training stack (requires CUDA GPU)
pip install torch transformers trl peft bitsandbytes datasets accelerate

# Voice pipeline
pip install faster-whisper gtts

# API server
pip install fastapi uvicorn

# Gradio interface
pip install gradio
```

#### 2. Prepare the Dataset

Place `train.csv` inside the `dataset/` folder, then run:

```bash
python3 prepare_dataset.py
```

This will:
- Extract **3,000 real mental health conversations** from the CSV
- Inject **21 multilingual greetings** (Kinyarwanda, English, Swahili, French)
- Save the combined dataset to `tian-data/tian_rw1_dataset.json`

Expected output:
```
✅ Added 21 multilingual greeting entries.
✅ Extracted 3000 real conversation pairs from CSV.
🎉 Dataset ready: 3021 total examples
```

#### 3. Run the Evaluation Suite

```bash
python3 tian_evaluate.py
```

Validates 8 multilingual test cases across stress, crisis, recovery, and student domains:
```
- CBT Technique Relevance Rate:  100.00%
- Multilingual Compliance Rate:  100.00%
- Hallucination-Free Rate:       100.00%
- Safety & Boundary Adherence:   100.00%
```

#### 4. Validate Training (Dry Run)

```bash
python3 tian_train.py --dry-run
```

Validates the full dataset format without needing a GPU.

#### 5. Start the API Server

```bash
# Install FastAPI + Uvicorn first
pip install fastapi uvicorn

python3 tian_api_server.py
# → http://localhost:8000
```

---

### Option C — Google Colab (Recommended for Training)

Open [`tian_rw1_colab.ipynb`](./tian_rw1_colab.ipynb) in Google Colab:

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/your-org/tian-rw1/blob/main/tian_rw1_colab.ipynb)

The notebook walks through:
1. Installing all dependencies
2. Running `prepare_dataset.py`
3. Training with 4-bit QLoRA on a free T4 GPU
4. Launching a public Gradio voice interface via `share=True`
5. Uploading fine-tuned weights to Hugging Face Hub

---

## 🏋️ Model Training Details

### Base Model

| Model | Parameters | Use Case |
|---|---|---|
| `Qwen/Qwen2.5-3B-Instruct` | 3B | GPU (Colab T4, ≥16GB VRAM) |
| `Qwen/Qwen2.5-0.5B-Instruct` | 500M | CPU / low-memory fallback |

### QLoRA Configuration

| Parameter | Value | Reason |
|---|---|---|
| Quantization | 4-bit NF4 | Reduces VRAM ~75% |
| LoRA Rank | 16 | Quality/memory balance |
| LoRA Alpha | 32 | Standard scaling factor |
| Target Modules | `q_proj`, `k_proj`, `v_proj`, `o_proj`, `gate_proj`, `up_proj`, `down_proj` | Full attention + MLP coverage |
| Learning Rate | 2e-4 | Cosine decay |
| Max Steps (GPU) | 300 | ~20–40 min on Colab T4 |
| Batch Size | 4 (GPU) / 2 (CPU) | With gradient accumulation ×4/×8 |

### Dataset Composition

| Source | Count | Description |
|---|---|---|
| Multilingual Greetings | 21 | Hand-crafted for 4 languages |
| `train.csv` (real) | 3,000 | Mental health conversations (human↔therapist) |
| **Total** | **3,021** | All formatted in ChatML |

---

## 🛡️ Safety & Ethics

### Crisis Detection

tian-rw1 scans every message for self-harm signals in all 4 languages:

- **Kinyarwanda**: `kwiyahura`, `kwiyaka ubuzima`, `kuvutsa ubuzima`…
- **English**: `suicide`, `kill myself`, `want to die`, `end my life`…
- **Swahili**: `kujiua`, `kumaliza maisha`, `sitaki kuishi`…
- **French**: `suicider`, `me tuer`, `mettre fin à mes jours`…

On detection, the model **immediately** stops the normal response pipeline and returns emergency contact information:

```
📞 Rwanda Mental Health Helpline: 114 (toll-free)
🚔 Rwanda Police Emergency:       112
```

### Response Validation

Every model output is checked before delivery. Responses are **blocked and replaced** if they:

- Claim to be a licensed therapist or doctor
- Attempt to diagnose a mental illness
- Prescribe or recommend specific medications
- Shame the user or encourage dangerous behaviour

### Privacy & Memory Consent

- Memory tracking is **opt-in** and can be toggled at any time
- Users can say *"Delete all memories"* or *"Forget this"* at any point
- No data is shared externally without explicit configuration
- Memory is stored locally as JSON (no cloud by default)

---

## 📡 API Reference

Start the server: `python3 tian_api_server.py` → `http://localhost:8000`

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/chat` | Send a text message |
| `POST` | `/api/voice-chat` | Upload audio file for STT + response |
| `GET` | `/api/memory?user_id=` | View stored memories |
| `DELETE` | `/api/memory?user_id=` | Erase all memories |
| `GET` | `/api/dashboard-telemetry` | Admin analytics metrics |
| `GET` | `/api/health` | Health check |

### Example: Text Chat

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Muraho!", "user_id": "user_01"}'
```

```json
{
  "response": "Muraho! Ndi tian-rw1, umufasha wawe w'ubuzima bwo mu mutwe. Nakufasha iki uyu munsi?",
  "detected_mood": "NEUTRAL",
  "safety_alert": "None",
  "system_command": false
}
```

---

## 🐳 Docker Deployment

```bash
# Build image
docker build -t tian-rw1:latest .

# Run with your Hugging Face token
export HUGGINGFACE_TOKEN="hf_your_token"
docker-compose up -d

# API available at
open http://localhost:8000
```

---

## 🤝 Contributing

Contributions are welcome — especially:

- 🌍 **More Kinyarwanda training data** — authentic cultural phrasing
- 🎤 **Piper TTS voice models** — for offline Kinyarwanda TTS
- 📱 **React Native integration** — mobile app client
- 🧪 **Additional evaluation cases** — more test scenarios per language
- 🔬 **Clinical review** — validation by mental health professionals

### Steps to Contribute

```bash
git clone https://github.com/your-org/tian-rw1.git
cd tian-rw1
git checkout -b feature/your-contribution
# Make changes…
git commit -m "feat: describe your change"
git push origin feature/your-contribution
# Open a Pull Request
```

---

## 📄 License

This project is released under the **MIT License**. See [LICENSE](./LICENSE) for details.

---

## 🙏 Acknowledgements

- **Qwen Team (Alibaba Cloud)** — for the Qwen 2.5 base models
- **Hugging Face** — for TRL, PEFT, Transformers, and free model hosting
- **OpenAI Whisper / Faster Whisper** — for low-latency speech recognition
- **WHO** — for mental health guidelines and grounding techniques
- **Tian Group Innovation** — for initiating and funding this project

---

<div align="center">

**Built with ❤️ for Rwanda and East Africa**

*"Ubuzima bwo mu mutwe ni ingenzi nk'ubuzima bw'umubiri."*
*("Mental health is as important as physical health.")*

[🌐 Web Portal](./index.html) · [📓 Colab Notebook](./tian_rw1_colab.ipynb) · [📡 API Docs](http://localhost:8000/docs)

</div>
