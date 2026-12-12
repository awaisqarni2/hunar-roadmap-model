"""Same steps as the notebook, as one script. Run on Kaggle with GPU on:  python train_kaggle.py"""

# %% [markdown]
# # Hunar roadmap model: Qwen3-4B-Instruct-2507, 4-bit QLoRA on Kaggle
# 
# **v2 note:** the dataset now has many more text-first examples (chat, missing details, follow-ups), because v1 started every conversation with web searches. Packing is off and training runs 3 epochs, so expect about 2 to 2.5 hours for the full run.
# 
# **Why this model:** it is small enough to run on a ThinkPad T450 (8 GB RAM) in Ollama after export, fast on the Kaggle T4 for the viva, non-thinking (no hidden reasoning text, so faster answers), and strong at tool calling for its size.
# 
# **Before you run (Kaggle right panel, Session options):**
# 1. Accelerator: **GPU T4 x2** (the notebook uses one T4 on purpose).
# 2. Internet: **On**.
# 3. Keep this notebook **Private**. If you paste your Hugging Face token below, anyone who can open this notebook can read it.
# 
# **Order:** run with `SMOKE_TEST = True` first (about 15 to 30 minutes). It also tests the GGUF export. When it works, set `SMOKE_TEST = False` and use **Save Version > Save & Run All (Commit)** for the full run in the background.

# %%
# ---- Settings you can change ----
SMOKE_TEST = True          # True = quick test (100 short examples, 50 steps). False = full training.

# Paste your Hugging Face WRITE token between the quotes. Leave "" to use the Kaggle secret HF_TOKEN instead.
HF_TOKEN = ""

HF_USERNAME = "YOUR_HF_USERNAME"
HF_REPO_ID = f"{HF_USERNAME}/hunar-qwen3-4b-roadmap-lora-v2"        # small LoRA adapter (v2 = balanced dataset)
HF_GGUF_REPO_ID = f"{HF_USERNAME}/hunar-qwen3-4b-roadmap-gguf-v2"   # merged model for Ollama / llama.cpp
HF_PRIVATE = True          # True = only you can see the repos

PUSH_TO_HF = True
EXPORT_GGUF = True         # merge + convert to GGUF Q4_K_M for Ollama
GGUF_QUANT = "q4_k_m"
PUSH_IN_SMOKE_TEST = False       # smoke test never uploads
EXPORT_GGUF_IN_SMOKE = True      # but it DOES test the GGUF export (the riskiest step)

MODEL_NAME = "unsloth/Qwen3-4B-Instruct-2507"
REPO_URL   = "https://github.com/YOUR_USERNAME/hunar-roadmap-model.git"   # public repo, or upload the data as a Kaggle Dataset
MAX_LEN    = 2048 if SMOKE_TEST else 4096   # the full run keeps every example (longest is about 4,000 tokens)
LORA_R, LORA_ALPHA = 16, 32
EPOCHS     = 3
LR         = 2e-4
OUT_DIR    = "/kaggle/working/outputs"
ADAPTER_DIR = "/kaggle/working/hunar-lora"

# %%
import os, subprocess, sys
# Use ONE GPU. Avoids multi-GPU problems on Kaggle's T4 x2. Must run before torch is imported.
os.environ["CUDA_VISIBLE_DEVICES"] = "0"
os.environ["TOKENIZERS_PARALLELISM"] = "false"
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "unsloth"], check=False)
print("install step finished")

# %%
import glob, json, random, gc, math, time, shutil
import torch
from unsloth import FastLanguageModel
from unsloth.chat_templates import train_on_responses_only
from datasets import Dataset
from trl import SFTTrainer, SFTConfig

assert torch.cuda.is_available(), "No GPU found. Turn on the GPU accelerator in Session options."
print("GPU:", torch.cuda.get_device_name(0), "| bf16 supported:", torch.cuda.is_bf16_supported())

def retry(fn, tries=4, wait=20, what="step"):
    # Internet can drop on Kaggle. Try again a few times before giving up.
    for i in range(1, tries + 1):
        try:
            return fn()
        except Exception as e:
            print(f"{what} failed (try {i}/{tries}): {type(e).__name__}: {str(e)[:200]}")
            if i == tries:
                raise
            time.sleep(wait * i)

def get_hf_token():
    if HF_TOKEN.strip():
        return HF_TOKEN.strip()
    try:
        from kaggle_secrets import UserSecretsClient
        return UserSecretsClient().get_secret("HF_TOKEN")
    except Exception:
        return os.environ.get("HF_TOKEN")

# %% [markdown]
# ## 1. Get the data

# %%
def find_data_dir():
    candidates = []
    if os.path.isdir("/kaggle/working/hunar-roadmap-model/data"):
        candidates.append("/kaggle/working/hunar-roadmap-model/data")
    candidates += [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/train.jsonl", recursive=True)]
    return candidates[0] if candidates else None

DATA_DIR = find_data_dir()
if DATA_DIR is None and "YOUR_USERNAME" not in REPO_URL:
    retry(lambda: subprocess.run(["git", "clone", "--depth", "1", REPO_URL, "/kaggle/working/hunar-roadmap-model"], check=True), what="git clone")
    DATA_DIR = find_data_dir()
assert DATA_DIR, "Data not found. Fix REPO_URL (public repo) or add the data as a Kaggle Dataset (Add Input)."
print("Data folder:", DATA_DIR, os.listdir(DATA_DIR))

def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f]

train_rows = load_jsonl(os.path.join(DATA_DIR, "train_le2048.jsonl" if SMOKE_TEST else "train.jsonl"))
val_rows   = load_jsonl(os.path.join(DATA_DIR, "val.jsonl"))
if SMOKE_TEST:
    random.Random(1).shuffle(train_rows)
    train_rows = train_rows[:100]
print("train:", len(train_rows), "val:", len(val_rows))

# %% [markdown]
# ## 2. Load Qwen3-4B-Instruct-2507 in 4-bit and add LoRA

# %%
model, tokenizer = retry(lambda: FastLanguageModel.from_pretrained(
    model_name=MODEL_NAME,
    max_seq_length=MAX_LEN,
    load_in_4bit=True,
    dtype=None,           # auto: fp16 on T4
), what="model download")
model = FastLanguageModel.get_peft_model(
    model,
    r=LORA_R, lora_alpha=LORA_ALPHA, lora_dropout=0, bias="none",
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    use_gradient_checkpointing="unsloth",
    random_state=3407,
)
print("memory after load (GB):", round(torch.cuda.max_memory_allocated() / 1e9, 2))

# %% [markdown]
# ## 3. Turn conversations into training text
# Each example becomes Qwen chat text with the tool definitions. Examples longer than `MAX_LEN` are **dropped, not cut**, so no roadmap is trained half-finished.

# %%
def to_text(ex):
    # enable_thinking is ignored by this model (it never thinks). Kept so the code also works with other Qwen3 models.
    return tokenizer.apply_chat_template(ex["messages"], tools=ex["tools"], tokenize=False, enable_thinking=False)

def build(rows, name):
    out, dropped = [], 0
    for ex in rows:
        t = to_text(ex)
        if len(tokenizer(t, add_special_tokens=False).input_ids) <= MAX_LEN:
            out.append({"text": t})
        else:
            dropped += 1
    print(f"{name}: kept {len(out)}, dropped {dropped} (longer than {MAX_LEN} tokens)")
    return Dataset.from_list(out)

# Sanity check on the template before doing real work
sample_tool = next(r for r in train_rows if any(m.get("tool_calls") for m in r["messages"]))
s = to_text(sample_tool)
assert "<|im_start|>assistant" in s and "<tool_call>" in s and "<tool_response>" in s, "Chat template did not render tool calls. Stop and check the template output."
print(s[:1200], "\n...")

train_ds = build(train_rows, "train")
val_ds = build(val_rows[:40], "val (40 for quick checks)")

# %% [markdown]
# ## 4. Trainer (loss only on the assistant's replies)

# %%
bf16 = torch.cuda.is_bf16_supported()
cfg = dict(
    output_dir=OUT_DIR,
    per_device_train_batch_size=1,
    gradient_accumulation_steps=8,
    warmup_steps=5 if SMOKE_TEST else 15,
    learning_rate=LR,
    logging_steps=5,
    optim="adamw_8bit",
    weight_decay=0.01,
    lr_scheduler_type="linear",
    seed=3407,
    report_to="none",
    fp16=not bf16,
    bf16=bf16,
    dataset_text_field="text",
    packing=False,        # v1 used packing (several examples glued into one row). v2 trains each example on its own so the model learns when to search and when to just answer.
)
if SMOKE_TEST:
    cfg.update(max_steps=50, save_strategy="no")
else:
    cfg.update(num_train_epochs=EPOCHS, save_strategy="steps", save_steps=100, save_total_limit=2)

def make_config():
    # TRL changed some argument names between versions, so try both spellings.
    last = None
    for ln in ["max_seq_length", "max_length"]:
        for en in ([None] if SMOKE_TEST else ["eval_strategy", "evaluation_strategy"]):
            c = dict(cfg); c[ln] = MAX_LEN
            if en:
                c[en] = "steps"; c["eval_steps"] = 100
            try:
                return SFTConfig(**c)
            except TypeError as e:
                last = e
    raise last

trainer = SFTTrainer(
    model=model,
    tokenizer=tokenizer,
    train_dataset=train_ds,
    eval_dataset=None if SMOKE_TEST else val_ds,
    args=make_config(),
)
trainer = train_on_responses_only(
    trainer,
    instruction_part="<|im_start|>user\n",
    response_part="<|im_start|>assistant\n",
)

# Check: this should print only assistant text (tool calls and answers), not the user prompt
labels = trainer.train_dataset[0]["labels"]
print(tokenizer.decode([x for x in labels if x != -100])[:700])

# %% [markdown]
# ## 5. Train

# %%
torch.cuda.reset_peak_memory_stats()
stats = trainer.train()
print("Train time (min):", round(stats.metrics["train_runtime"] / 60, 1))
print("Peak GPU memory (GB):", round(torch.cuda.max_memory_allocated() / 1e9, 2), "of", round(torch.cuda.get_device_properties(0).total_memory / 1e9, 2))

# %% [markdown]
# ## 6. Save the LoRA adapter (on Kaggle and on Hugging Face)

# %%
model.save_pretrained(ADAPTER_DIR)
tokenizer.save_pretrained(ADAPTER_DIR)
print("Saved on Kaggle:", os.listdir(ADAPTER_DIR))
subprocess.run(["zip", "-rq", "/kaggle/working/hunar-lora.zip", ADAPTER_DIR], check=False)
print("Backup: hunar-lora.zip is in the Output tab.")

# %%
def push_adapter():
    if not PUSH_TO_HF:
        return print("PUSH_TO_HF is False, skipping upload.")
    if SMOKE_TEST and not PUSH_IN_SMOKE_TEST:
        return print("Smoke test: skipping Hugging Face upload. Set SMOKE_TEST = False for the real run.")
    if "YOUR_HF_USERNAME" in HF_USERNAME:
        return print("Set HF_USERNAME in the settings cell first. The adapter is still saved on Kaggle.")
    token = get_hf_token()
    if not token:
        return print("No Hugging Face token found. Paste it into HF_TOKEN in the settings cell, or add the Kaggle secret HF_TOKEN.")
    try:
        from huggingface_hub import HfApi, create_repo
        retry(lambda: create_repo(HF_REPO_ID, private=HF_PRIVATE, exist_ok=True, token=token), what="create repo")
        retry(lambda: model.push_to_hub(HF_REPO_ID, token=token), what="upload adapter")
        retry(lambda: tokenizer.push_to_hub(HF_REPO_ID, token=token), what="upload tokenizer")
        card = "\n".join([
            "---", f"base_model: {MODEL_NAME}", "library_name: peft",
            "tags: [qwen3, lora, qlora, unsloth, career-coach, roadmap]", "---",
            "# Hunar roadmap model (LoRA adapter)", "",
            f"Adapter for `{MODEL_NAME}` trained to build personalized learning roadmaps and use search tools.",
            f"Training: 4-bit QLoRA, r={LORA_R}, alpha={LORA_ALPHA}, max length {MAX_LEN}, {EPOCHS} epochs.",
            "Data: Hunar roadmap dataset v1 (synthetic seed, 8 roles).",
        ])
        retry(lambda: HfApi().upload_file(path_or_fileobj=card.encode(), path_in_repo="README.md", repo_id=HF_REPO_ID, token=token), what="upload model card")
        print("Uploaded adapter:", "https://huggingface.co/" + HF_REPO_ID)
    except Exception as e:
        print("Upload failed, but your adapter is safe in", ADAPTER_DIR, "and in hunar-lora.zip.")
        print("Reason:", type(e).__name__, str(e)[:300])

push_adapter()

# %% [markdown]
# ## 7. Merge and export a GGUF file for Ollama (Q4_K_M)
# This makes one file (about 2.5 GB) that runs in Ollama or llama.cpp on your laptop. It needs more disk and takes about 10 to 20 minutes. If it fails, the adapter above is still safe.

# %%
def pick_workdir(min_free_gb=25):
    for p in ["/kaggle/temp", "/tmp"]:
        if os.path.isdir(p):
            free = shutil.disk_usage(p).free / 1e9
            print(f"{p}: {free:.0f} GB free")
            if free >= min_free_gb:
                return p
    return None

def export_gguf():
    if not EXPORT_GGUF:
        return print("EXPORT_GGUF is False, skipping.")
    if SMOKE_TEST and not EXPORT_GGUF_IN_SMOKE:
        return print("Smoke test: skipping GGUF export.")
    base = pick_workdir()
    if base is None:
        return print("Not enough free disk for the GGUF export. Skipping. The adapter is still saved.")
    gdir = os.path.join(base, "hunar-gguf")
    try:
        model.save_pretrained_gguf(gdir, tokenizer, quantization_method=GGUF_QUANT)
    except Exception as e:
        return print("GGUF export failed:", type(e).__name__, str(e)[:400], "\nThe adapter is still saved. You can convert it later on any machine.")
    found = [p for p in glob.glob(gdir + "*/**/*.gguf", recursive=True) + glob.glob(gdir + "/*.gguf")]
    q = [p for p in found if GGUF_QUANT.lower() in os.path.basename(p).lower()] or found
    if not q:
        return print("Export finished but no .gguf file was found under", gdir)
    final = "/kaggle/working/hunar-qwen3-4b-" + GGUF_QUANT + ".gguf"
    shutil.copy(q[0], final)
    tq = '"' * 3
    modelfile = "\n".join([
        "FROM ./" + os.path.basename(final),
        "TEMPLATE " + tq + "{{ if .System }}<|im_start|>system",
        "{{ .System }}<|im_end|>",
        "{{ end }}{{ if .Prompt }}<|im_start|>user",
        "{{ .Prompt }}<|im_end|>",
        "{{ end }}<|im_start|>assistant",
        "{{ .Response }}<|im_end|>",
        tq,
        'PARAMETER stop "<|im_end|>"',
        "PARAMETER num_ctx 4096",
        "PARAMETER temperature 0.3",
        "PARAMETER num_predict 1500",
    ])
    open("/kaggle/working/Modelfile", "w").write(modelfile + "\n")
    print("GGUF ready:", final, round(os.path.getsize(final) / 1e9, 2), "GB")
    if SMOKE_TEST and not PUSH_IN_SMOKE_TEST:
        return print("Smoke test: GGUF export works. Not uploading.")
    token = get_hf_token()
    if not (PUSH_TO_HF and token) or "YOUR_HF_USERNAME" in HF_USERNAME:
        return print("GGUF saved on Kaggle only (no token or username set).")
    try:
        from huggingface_hub import HfApi, create_repo
        create_repo(HF_GGUF_REPO_ID, private=HF_PRIVATE, exist_ok=True, token=token)
        for path in [final, "/kaggle/working/Modelfile"]:
            retry(lambda p=path: HfApi().upload_file(path_or_fileobj=p, path_in_repo=os.path.basename(p), repo_id=HF_GGUF_REPO_ID, token=token), what="upload " + os.path.basename(path), tries=5, wait=30)
        print("Uploaded GGUF:", "https://huggingface.co/" + HF_GGUF_REPO_ID)
    except Exception as e:
        print("GGUF upload failed (the file is still in /kaggle/working):", type(e).__name__, str(e)[:300])

export_gguf()

# %% [markdown]
# ## 8. Reload the saved adapter and test it

# %%
del trainer, model
gc.collect(); torch.cuda.empty_cache()

model, tokenizer = FastLanguageModel.from_pretrained(model_name=ADAPTER_DIR, max_seq_length=MAX_LEN, load_in_4bit=True, dtype=None)
FastLanguageModel.for_inference(model)

test_rows = load_jsonl(os.path.join(DATA_DIR, "test.jsonl"))
ex = next(r for r in test_rows if r["type"] == "overview")
prompt_msgs = ex["messages"][:2]    # system + user form
text = tokenizer.apply_chat_template(prompt_msgs, tools=ex["tools"], tokenize=False, add_generation_prompt=True, enable_thinking=False)
inputs = tokenizer(text, return_tensors="pt").to("cuda")
print("USER:", prompt_msgs[1]["content"], "\n")
t0 = time.time()
out = model.generate(**inputs, max_new_tokens=500, do_sample=False)
new = out[0][inputs["input_ids"].shape[1]:]
print(tokenizer.decode(new, skip_special_tokens=False))
print(f"\nSpeed on this GPU: {len(new) / (time.time() - t0):.1f} tokens/second")

# %% [markdown]
# ## What to look for
# - **Good sign:** the model answers with a `<tool_call>` for `web_search` (tavily) and a sensible query. That is the first step in your training examples.
# - **Out of memory?** Lower `MAX_LEN` to 3072 (full run) or 1536 (smoke), or `LORA_R` to 8, restart the session, and run again.
# - **GGUF export failed?** Your adapter is still saved. Tell me the error text and I will fix it, or convert later on another machine.
# - **Background run:** use **Save Version > Save & Run All (Commit)**. The notebook retries downloads and uploads if the internet drops, and it saves the adapter before anything is uploaded.
# - After the full run, test with real Tavily and DDGS results, not only the synthetic ones in the dataset.
