#!/usr/bin/env python3
"""
tian_train.py
Fine-Tuning Pipeline for tian-rw1 AI Mental Wellness Agent.

LOCAL DEV  (no torch) → validates dataset format + prints a dry-run summary.
COLAB/GPU  (torch ok)  → 4-bit QLoRA fine-tuning of Qwen 2.5 3B Instruct.
CPU-only   (torch ok)  → falls back to Qwen 2.5 0.5B with float32.

Run:
  python3 tian_train.py             # dry-run or full train depending on environment
  python3 tian_train.py --dry-run   # force dry-run even with GPU present
"""

import os
import sys
import json
import re
import time

# ── paths ────────────────────────────────────────────────────────────────────
DATASET_PATH   = "./tian-data/tian_rw1_dataset.json"
OUTPUT_DIR     = "./tian-rw1-checkpoints"
FINAL_MODEL_DIR = "./tian-rw1-final-model"

# ── optional ML imports ───────────────────────────────────────────────────────
ML_AVAILABLE = False
try:
    # pyrefly: ignore [missing-import]
    import torch
    # pyrefly: ignore [missing-import]
    from datasets import Dataset
    # pyrefly: ignore [missing-import]
    from transformers import (
        AutoTokenizer,
        AutoModelForCausalLM,
        TrainingArguments,
        BitsAndBytesConfig,
    )
    # pyrefly: ignore [missing-import]
    from trl import SFTTrainer
    # pyrefly: ignore [missing-import]
    from peft import LoraConfig, get_peft_model, TaskType
    ML_AVAILABLE = True
    print("✅ ML libraries loaded (torch, transformers, trl, peft).")
except ImportError:
    print("⚠️  ML libraries not installed — dry-run / validation mode active.")


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

def load_dataset():
    """Load and validate the JSON dataset. Returns a list of formatted text strings."""
    if not os.path.exists(DATASET_PATH):
        raise FileNotFoundError(
            f"Dataset not found at {DATASET_PATH}.\n"
            "Run  python3 prepare_dataset.py  first."
        )
    with open(DATASET_PATH, 'r', encoding='utf-8') as f:
        raw = json.load(f)

    print(f"📊  Loaded {len(raw):,} training conversations.")

    formatted = []
    skipped   = 0
    for item in raw:
        msgs   = item.get('messages', [])
        system = next((m['content'] for m in msgs if m['role'] == 'system'), "")
        user   = next((m['content'] for m in msgs if m['role'] == 'user'),   "")
        asst   = next((m['content'] for m in msgs if m['role'] == 'assistant'), "")

        if not user or not asst:
            skipped += 1
            continue

        # ChatML format — used by Qwen family
        chat_text = (
            f"<|im_start|>system\n{system}<|im_end|>\n"
            f"<|im_start|>user\n{user}<|im_end|>\n"
            f"<|im_start|>assistant\n{asst}<|im_end|>"
        )
        formatted.append({"text": chat_text})

    print(f"✅  Formatted {len(formatted):,} examples  ({skipped} skipped — missing fields).")
    return formatted


def validate_samples(formatted, n=5):
    """Print a few sample entries so we can visually confirm data quality."""
    print(f"\n{'─'*60}")
    print(f"  SAMPLE CHECK — first {n} entries")
    print(f"{'─'*60}")
    for i, entry in enumerate(formatted[:n]):
        preview = entry['text'].replace('\n', ' ')[:200]
        print(f"\n  [{i+1}] {preview}…")
    print(f"{'─'*60}\n")


def dry_run(formatted):
    """
    Validate the dataset without running a real model.
    - Checks all entries parse correctly as JSON.
    - Reports average / max token-count estimate (chars / 4 approximation).
    - Prints sample entries.
    - Exits cleanly.
    """
    print("\n🔍  DRY-RUN: Validating dataset structure & statistics…\n")

    lengths    = [len(e['text']) for e in formatted]
    avg_chars  = sum(lengths) / len(lengths)
    max_chars  = max(lengths)
    est_avg_tk = avg_chars / 4        # rough chars-per-token estimate
    est_max_tk = max_chars / 4

    print(f"  Total examples   : {len(formatted):,}")
    print(f"  Avg length       : {avg_chars:,.0f} chars  (~{est_avg_tk:,.0f} tokens)")
    print(f"  Max length       : {max_chars:,} chars  (~{est_max_tk:,.0f} tokens)")

    # Check greetings are present
    greeting_count = sum(
        1 for e in formatted
        if len(e['text']) < 400   # greetings are short
    )
    print(f"  Short entries    : {greeting_count}  (greetings + brief turns)")

    validate_samples(formatted)

    print("✅  Dry-run complete — dataset is valid and ready for training on Colab / GPU.\n")
    print("▶  To train for real, run this script on a machine with CUDA + the following:")
    print("   pip install torch transformers trl peft bitsandbytes datasets accelerate\n")


# ─────────────────────────────────────────────────────────────────────────────
# Real Training  (GPU / CPU with torch)
# ─────────────────────────────────────────────────────────────────────────────

def run_training(formatted):
    gpu_available = torch.cuda.is_available()
    device_label  = "CUDA GPU" if gpu_available else "CPU"
    print(f"🖥️   Hardware: {device_label}")

    if gpu_available:
        model_name   = "Qwen/Qwen2.5-3B-Instruct"
        dtype        = torch.float16
        device_map   = "auto"
        max_seq_len  = 512
        batch_size   = 4
        grad_accum   = 4
        max_steps    = 300
        log_steps    = 10
        quantize     = True
    else:
        model_name   = "Qwen/Qwen2.5-0.5B-Instruct"
        dtype        = torch.float32
        device_map   = "cpu"
        max_seq_len  = 256
        batch_size   = 2
        grad_accum   = 8
        max_steps    = 20
        log_steps    = 5
        quantize     = False

    print(f"🧠   Base model  : {model_name}")
    print(f"⚙️   Max steps   : {max_steps}  |  batch={batch_size}  |  grad_acc={grad_accum}")

    # ── tokeniser ────────────────────────────────────────────────────────────
    print("\n📥  Loading tokeniser…")
    tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
    tokenizer.pad_token    = tokenizer.eos_token
    tokenizer.padding_side = "right"

    # ── model ─────────────────────────────────────────────────────────────────
    print("📥  Loading base model…")
    if quantize:
        bnb_cfg = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.float16,
            bnb_4bit_use_double_quant=True,
        )
        model = AutoModelForCausalLM.from_pretrained(
            model_name,
            quantization_config=bnb_cfg,
            device_map=device_map,
            trust_remote_code=True,
        )
    else:
        model = AutoModelForCausalLM.from_pretrained(
            model_name,
            torch_dtype=dtype,
            device_map=device_map,
            trust_remote_code=True,
        )

    # ── LoRA adapters ─────────────────────────────────────────────────────────
    print("⚡  Injecting LoRA adapters  (r=16, α=32)…")
    lora_cfg = LoraConfig(
        r=16,
        lora_alpha=32,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj",
                        "gate_proj", "up_proj", "down_proj"],
        lora_dropout=0.05,
        bias="none",
        task_type=TaskType.CAUSAL_LM,
    )
    model = get_peft_model(model, lora_cfg)
    model.print_trainable_parameters()

    # ── dataset → HF Dataset ──────────────────────────────────────────────────
    hf_dataset = Dataset.from_list(formatted)

    # ── training args ─────────────────────────────────────────────────────────
    training_args = TrainingArguments(
        output_dir=OUTPUT_DIR,
        per_device_train_batch_size=batch_size,
        gradient_accumulation_steps=grad_accum,
        learning_rate=2e-4,
        lr_scheduler_type="cosine",
        max_steps=max_steps,
        logging_steps=log_steps,
        save_steps=max(50, max_steps // 4),
        save_total_limit=2,
        fp16=gpu_available,
        optim="adamw_torch",
        report_to="none",
    )

    # ── trainer ───────────────────────────────────────────────────────────────
    trainer = SFTTrainer(
        model=model,
        train_dataset=hf_dataset,
        dataset_text_field="text",
        max_seq_length=max_seq_len,
        tokenizer=tokenizer,
        args=training_args,
    )

    print("\n🏋️   Training…\n")
    t0 = time.time()
    trainer.train()
    elapsed = time.time() - t0
    print(f"\n⏱️   Training finished in {elapsed/60:.1f} min")

    # ── save ──────────────────────────────────────────────────────────────────
    os.makedirs(FINAL_MODEL_DIR, exist_ok=True)
    print(f"💾  Saving LoRA weights → {FINAL_MODEL_DIR}")
    trainer.model.save_pretrained(FINAL_MODEL_DIR)
    tokenizer.save_pretrained(FINAL_MODEL_DIR)
    print("✅  Fine-tuning complete!")


# ─────────────────────────────────────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────────────────────────────────────

def main():
    force_dry = "--dry-run" in sys.argv
    print("═" * 60)
    print("  tian-rw1  ·  Fine-Tuning Pipeline")
    print("═" * 60)

    formatted = load_dataset()

    if force_dry or not ML_AVAILABLE:
        dry_run(formatted)
    else:
        validate_samples(formatted, n=3)
        run_training(formatted)


if __name__ == "__main__":
    main()
