# How to save, push to GitHub, train on Kaggle, and run on your laptop

**v2 dataset (balanced).** Retrain with the notebook in this folder (packing off, 3 epochs, about 2 to 2.5 hours). It saves to `...-lora-v2` and `...-gguf-v2` so your v1 model stays untouched.

Base model: **Qwen3-4B-Instruct-2507** (4-bit QLoRA). Chosen so one model works on the Kaggle T4 for the viva and on a ThinkPad T450 (8 GB RAM) in Ollama.

## A. Save on your computer
Unzip `hunar-roadmap-model.zip`. You get a folder `hunar-roadmap-model`.

## B. Push to GitHub (one time)
1. Install Git (git-scm.com). Make a free account at github.com.
2. New repository named `hunar-roadmap-model`, **Public**, no README, no .gitignore.
3. In a terminal inside the folder (replace YOUR_USERNAME):
```
git init
git add .
git commit -m "Hunar roadmap dataset and Kaggle training notebook"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/hunar-roadmap-model.git
git push -u origin main
```
GitHub does not accept your account password. Use the browser sign-in window or a Personal Access Token.

**Never push your Hugging Face token.** The notebook in this folder has `HF_TOKEN = ""`. Paste the token only inside your Kaggle copy.

## C. Train on Kaggle
1. Kaggle > Create > New Notebook > File > Import Notebook > upload `notebooks/hunar_qwen3_4b_qlora_kaggle.ipynb`.
2. Session options: Accelerator **GPU T4 x2**, Internet **On**. Keep the notebook **Private**.
3. In the settings cell set `REPO_URL`, `HF_USERNAME`, and paste your Hugging Face token into `HF_TOKEN = "..."`.
   - Make the token at huggingface.co > Settings > Access Tokens. Best: a fine-grained token that can only write to your two repos (`hunar-qwen3-4b-roadmap-lora` and `hunar-qwen3-4b-roadmap-gguf`). A classic **Write** token also works.
   - Because the token is inside the notebook, anyone who can open the notebook or its saved versions can read it. Keep it private, and **delete the token on huggingface.co after training**.
4. **Smoke test first:** leave `SMOKE_TEST = True` and run all cells (about 15 to 30 minutes, not measured yet). It trains 50 steps, tests the GGUF export, and prints a sample answer and speed. Nothing is uploaded.
5. **Full run in the background:** set `SMOKE_TEST = False`, then **Save Version > Save & Run All (Commit)**. You can close the browser. The notebook:
   - retries model download and uploads when the internet drops,
   - saves the adapter on Kaggle before uploading anything,
   - uploads the LoRA adapter to `HF_REPO_ID`,
   - merges the model and exports `hunar-qwen3-4b-q4_k_m.gguf` plus a `Modelfile`, and uploads them to `HF_GGUF_REPO_ID`.
6. Outputs (adapter zip, GGUF, Modelfile) are also in the notebook's **Output** tab.

No phone verification or GitHub? Zip the `data` folder, upload it with Add Input > Upload > Dataset, leave `REPO_URL` as it is.

## D. Run on the ThinkPad T450 with Ollama (fallback)
1. Install Ollama from ollama.com. Download `hunar-qwen3-4b-q4_k_m.gguf` and `Modelfile` into one folder (from the Kaggle Output tab, or from your Hugging Face repo).
2. In that folder: `ollama create hunar -f Modelfile` then `ollama run hunar`.
3. Expect about 3.5 to 4 GB of RAM in use. Close other programs first.
4. This Modelfile is for **plain chat**. It does not parse tool calls. For the viva fallback, show the staged roadmap answers (overview, then module detail) using resources you prepared before.
5. Speed: a similar 4B model measured about 11 tokens per second on a modern 4-core cloud CPU. Your T450 has an older 2-core CPU, so expect much slower, probably a few tokens per second (not measured). A 1,000-token answer may take several minutes. Test it before the viva and keep a recorded demo.

## E. Serve the trained model, test it, and get a tunnel link
Notebook: `notebooks/hunar_serve_and_test_kaggle.ipynb` (import it into Kaggle like the training notebook; GPU T4 x2, Internet On, **Private**).
0. **First run the quick decision check (section 4b, about 1 minute).** It shows whether the model searches only when it should. Run the long test only after this looks right.
1. Paste your Hugging Face token into `HF_TOKEN` (read access is enough). The default repo is the v2 adapter. Repo names and `REPO_URL` are already set to `awais22` and `awaisqarni2`; change them if you rename anything.
2. Use **Run All in the editor** and keep the tab open. (Save & Run All stops the tunnel when the run ends.)
3. The notebook: loads the adapter from Hugging Face, measures speed, replays test examples and scores them (set `RUN_EVAL = False` to skip, or `EVAL_PER_TYPE = 1` for a quick pass), starts an OpenAI-compatible API protected by an API key, opens a free Cloudflare tunnel, tests the link from outside, and prints the URL and key.
4. In your Hunar multi-agent app use:
```python
from openai import OpenAI
client = OpenAI(base_url="https://xxxx.trycloudflare.com/v1", api_key="THE_KEY_PRINTED_IN_THE_NOTEBOOK")
r = client.chat.completions.create(model="hunar", messages=[...], tools=[...])
```
5. The model only **decides**; your app must **run the tools**. When the reply has `tool_calls`, run them and send the results back as `role: "tool"` messages, exactly in the formats the model was trained on:
   - `web_search` result: `{"provider": "tavily", "query": "...", "results": [{"title": "...", "url": "...", "snippet": "..."}]}`. On failure: `{"error": "rate_limited", "provider": "tavily"}` (the model then retries with `ddgs`).
   - `find_resources` result: `[{"module_id": "M3", "name": "...", "resources": [{"type": "docs", "title": "...", "url": "...", "verified": true}, {"type": "video", ...}]}]`.
   - Use the same system prompt and tool definitions as in `data/train.jsonl` (the server fills them in if your app sends none). The roadmap agent should keep that system prompt; other agents can use their own prompts with other models.
6. Stop with the Interrupt button, then **Stop session** to save GPU hours. The link changes every session. Free Kaggle sessions end after at most 12 hours.
7. Results are saved as `hunar_eval_report.json` and `.md` in the Output tab.

## F. Change or grow the dataset
Edit `kb_a.py` or `kb_b.py`, run `python generate.py` then `python validate.py`, commit and push again.
