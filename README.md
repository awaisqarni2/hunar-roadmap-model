# Hunar Roadmap Model: dataset + Kaggle training (v1 seed)

Chat-format training data for the Hunar roadmap model (Qwen3-4B-Instruct-2507, 4-bit QLoRA).
Everything is built from 8 hand-written role files, so the content is controlled and checkable.

## Files
| File | What it is |
|---|---|
| data/train.jsonl | 1,121 training examples (6 roles) |
| data/val.jsonl | 147 validation examples (same 6 roles, settings never seen in train) |
| data/test.jsonl | 250 test examples (same 6 roles with unseen settings + 2 roles never seen: Cybersecurity Analyst, UI/UX Designer) |
| data/train_le2048.jsonl | 618 train examples that fit 2,048 tokens (use for the Kaggle smoke test) |
| validation_report.md | Automatic quality checks and counts |
| notebooks/hunar_qwen3_4b_qlora_kaggle.ipynb | Kaggle notebook: Qwen3-4B-Instruct-2507 4-bit QLoRA training (smoke test first) |
| train_kaggle.py | The same training steps as one script (also uploads the adapter and a GGUF file to Hugging Face) |
| notebooks/hunar_serve_and_test_kaggle.ipynb | Kaggle notebook: load model from Hugging Face, speed + quality test, API with key, tunnel link |
| HOW_TO_RUN.md | Step-by-step: save, push to GitHub, run on Kaggle |
| kb_a.py, kb_b.py, chat_pairs.py | The hand-written knowledge (roles, modules, topics, chat answers) |
| generate.py, validate.py, check_links.py | Generator, checker, link checker |

## What is inside (example types)
roadmap with tool research (overview first or full), module detail after the user picks a module (messy messages like "sql details", "the third one", typos), ambiguous module (asks which one), module not in roadmap, missing inputs (asks only what is missing), vague goal, unrealistic timeline (honest check with options), roadmap edit (new daily time or deadline), search failure (retry with ddgs, and both-fail note), and general coaching chat.

## Line format
Each line: `id, split, type, messages, tools, meta`. `messages` uses roles system/user/assistant/tool, with `tool_calls` on assistant turns. Train on all assistant turns (`meta.train_on`). `meta.est_tokens` is an estimate that includes about 350 tokens for the tool block and chat template.

Qwen text (untested here because this environment has no internet; check one example by eye):
```python
text = tokenizer.apply_chat_template(ex["messages"], tools=ex["tools"], tokenize=False, enable_thinking=False)
```
With Unsloth you can then use `train_on_responses_only` with `<|im_start|>user\n` and `<|im_start|>assistant\n`.

## Rules the data follows (checked by validate.py)
1. Every link in an answer comes from a tool result in the same example. No invented links.
2. Study hours add up to the user's time budget (daily hours x 6 days x weeks) within 5%.
3. A module always comes after the modules it needs.
4. Overviews always end by asking which module to open; module details always have topics, resources, practice and next step.
5. No conversation appears in two splits, no plan setting is shared between splits, and the two held-out roles never appear in train.

## What changed in v2
The first model (v1) started almost every conversation with three web searches, even for chat. Only 16% of v1 training examples began with a text answer, and only 14 chat prompts existed. v2 has 42% text-first examples (47% among first-turn conversations): 84 distinct coaching answers, 84 follow-up chats after a roadmap, 60 vague-goal prompts, 96 missing-info prompts and more refusal-style cases (unrealistic timeline, topic not in the plan). Names of the two held-out roles (Cybersecurity Analyst, UI/UX Designer) now appear nowhere in train or val (checked by validate.py).

## Honest limits (read before training)
- **Tool results are synthetic.** The search snippets are written from the knowledge base. They teach the model how to use tools, not what the real web says. Your real Tavily/DDGS output will look different, so test with real results.
- **Video links are YouTube search links**, not picked videos. In the real app, `find_resources` should return real videos.
- **Only 8 roles.** Roadmap wording is templated, so the model will learn structure well but needs more roles for wide coverage. Add a role in kb_*.py (copy a module block) and run `python generate.py`. Aim for 25+ roles before relying on it.
- **Documentation links were chosen from well-known official pages but not opened from here.** Run `python check_links.py` once with internet. Codes 403 or 429 usually mean the site blocks scripts.
- English only. Training level mix is beginner 114, intermediate 138, expert 78 plans.
- 6 study days per week is assumed in every plan.

## Use it
1. Smoke test on Kaggle: train 50 steps on 100 lines of train_le2048.jsonl, save the adapter, reload, generate one roadmap.
2. Full run: train.jsonl at sequence length 2,048, then 4,096 only if memory allows (longest example is about 4,000 tokens).
3. Evaluate on val.jsonl while training, and on test.jsonl once at the end. The held-out roles show whether the model uses research results instead of memorizing.
