"""Quality checks for the Hunar dataset. Run: python validate.py  (writes validation_report.md)"""
import json, re, os, collections, hashlib, statistics, sys
from kb_a import ROLES_A
from kb_b import ROLES_B
from kb_core import all_modules

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
ROLES = {r.id: r for r in ROLES_A + ROLES_B}
ALLOWED = set()
for r in ROLES.values():
    for m in all_modules(r):
        for _, u in m.docs: ALLOWED.add(u)
YT = "https://www.youtube.com/results?search_query="
URL = re.compile(r"https?://[^\s)\]\"']+")
errors, warns = [], []


def err(i, msg): errors.append(f"{i}: {msg}")


def syll(w):
    w = w.lower(); n = len(re.findall(r"[aeiouy]+", w))
    if w.endswith("e") and n > 1: n -= 1
    return max(n, 1)


def fk(text):
    text = re.sub(r"https?://\S+", "", text); text = re.sub(r"[#*`|\[\]()_]", "", text)
    sents = [s for s in re.split(r"[.!?\n]+", text) if len(s.split()) >= 3]
    words = re.findall(r"[A-Za-z']+", text)
    if not sents or not words: return None
    return 0.39 * len(words) / len(sents) + 11.8 * sum(map(syll, words)) / len(words) - 15.59


def check(ex):
    i = ex["id"]; ms = ex["messages"]
    if ms[0]["role"] != "system": err(i, "first message not system")
    if ms[-1]["role"] != "assistant" or not ms[-1].get("content") or ms[-1].get("tool_calls"): err(i, "bad final message")
    pending, tool_text = set(), ""
    for m in ms[1:]:
        if m["role"] == "assistant" and m.get("tool_calls"):
            if pending: err(i, "new tool call before previous results")
            pending = {c["id"] for c in m["tool_calls"]}
        elif m["role"] == "tool":
            if m["tool_call_id"] not in pending: err(i, "tool result without call")
            pending.discard(m["tool_call_id"]); tool_text += m["content"]
            for u in URL.findall(m["content"]):
                if not (u in ALLOWED or u.startswith(YT)): err(i, f"URL not allowed in tool result: {u}")
        elif m["role"] == "assistant":
            if pending: err(i, "assistant answered before all tool results")
            for u in URL.findall(m["content"]):
                if u not in tool_text: err(i, f"URL in answer not found in tool results: {u}")
    if pending: err(i, "unanswered tool calls")
    meta = ex["meta"]
    if "budget_hours" in meta and ex["type"] != "infeasible_timeline":
        b, t = meta["budget_hours"], meta["total_hours"]
        if abs(t - b) / b > 0.05: err(i, f"hours {t} vs budget {b}")
        r = ROLES[meta["role"]]; pos = {m.id: k for k, m in enumerate(all_modules(r))}
        order = meta["module_order"]; seen = set()
        for k, mid in enumerate(order):
            if mid == "extra": continue
            for q in next(m for m in all_modules(r) if m.id == mid).requires:
                if q in order and order.index(q) > k: err(i, f"prerequisite order broken: {q} after {mid}")
        if order != sorted(order, key=lambda x: (pos.get(x, 999))) and "extra" not in order: err(i, "module order differs from knowledge base")
    final = ms[-1]["content"]
    if ex["type"] == "overview" and "Which module do you want to open first?" not in final: err(i, "overview missing module question")
    if ex["type"] == "module_detail":
        for h in ["What to learn, in order", "Free resources", "Practice task", "What comes next"]:
            if h not in final: err(i, f"detail missing section {h}")
        n = meta["selected_number"]
        if f"## Module {n}:" not in final: err(i, "detail is for a different module than selected")
    if ex["type"] == "full_roadmap" and final.count("#### Module") != len(meta["module_order"]): err(i, "full roadmap module count mismatch")
    if meta["est_tokens"] > 4096: err(i, f"too long {meta['est_tokens']}")
    if ex["type"] == "general_chat" and URL.search(final): err(i, "chat answer has a link")


def main():
    data = {}
    for sp in ["train", "val", "test"]:
        data[sp] = [json.loads(l) for l in open(os.path.join(D, f"{sp}.jsonl"), encoding="utf-8")]
        for ex in data[sp]:
            if ex["split"] != sp: err(ex["id"], "split label mismatch")
            check(ex)
    # leakage
    def h(ex): return hashlib.md5(json.dumps(ex["messages"][1:], sort_keys=True).encode()).hexdigest()
    hs = {sp: {h(e) for e in v} for sp, v in data.items()}
    for a, b in [("train", "val"), ("train", "test"), ("val", "test")]:
        if hs[a] & hs[b]: err("leak", f"{len(hs[a]&hs[b])} identical conversations in {a} and {b}")
    def ck(e):
        m = e["meta"]; return (m["role"], m["level"], m["daily"], m["weeks"], tuple(m["known"])) if "level" in m and "weeks" in m else None
    cs = {sp: {ck(e) for e in v if ck(e) and e["type"] in ("overview", "full_roadmap")} for sp, v in data.items()}
    for a, b in [("train", "val"), ("train", "test"), ("val", "test")]:
        if cs[a] & cs[b]: err("leak", f"plan settings shared between {a} and {b}: {len(cs[a]&cs[b])}")
    trole = {e["meta"]["role"] for e in data["train"] if "level" in e["meta"]}
    held = {e["meta"]["role"] for e in data["test"] if e["meta"].get("heldout_role")}
    if trole & held: err("leak", "held-out role appears in train")
    # held-out roles must not be mentioned anywhere in train or val
    pat = re.compile(r"cybersecurity|ui/ux|ux designer|ux_designer|soc analyst|security analyst", re.I)
    for sp in ("train", "val"):
        n = sum(1 for e in data[sp] if any(pat.search(m.get("content") or "") for m in e["messages"][1:]))
        if n: err("leak", f"{n} {sp} examples mention a held-out role")
    # report
    L = ["# Validation report", "", f"Result: **{'PASS' if not errors else 'FAIL'}** ({len(errors)} errors)", ""]
    if errors: L += ["## Errors (first 40)"] + [f"- {e}" for e in errors[:40]] + [""]
    L += ["## Size", "", "| Split | Examples | Mean tokens | Max tokens |", "|---|---|---|---|"]
    for sp, v in data.items():
        t = [e["meta"]["est_tokens"] for e in v]
        L.append(f"| {sp} | {len(v)} | {int(statistics.mean(t))} | {max(t)} |")
    L += ["", "## Examples by type", "", "| Type | Train | Val | Test |", "|---|---|---|---|"]
    types = sorted({e["type"] for v in data.values() for e in v})
    for t in types: L.append(f"| {t} | " + " | ".join(str(sum(e['type'] == t for e in data[sp])) for sp in data) + " |")
    L += ["", "## Examples by role", "", "| Role | Train | Val | Test |", "|---|---|---|---|"]
    for r in sorted({e['meta'].get('role') for v in data.values() for e in v if e['meta'].get('role')}):
        L.append(f"| {r} | " + " | ".join(str(sum(e['meta'].get('role') == r for e in data[sp])) for sp in data) + " |")
    lv = collections.Counter(e["meta"]["level"] for e in data["train"] if "level" in e["meta"] and e["type"] in ("overview", "full_roadmap"))
    L += ["", f"Training plans by level: {dict(lv)}", ""]
    scores = [s for e in data["train"] for s in [fk(e["messages"][-1]["content"])] if s is not None and e["type"] != "general_chat"]
    L += [f"Reading level of assistant answers (Flesch-Kincaid, lower is easier): mean {statistics.mean(scores):.1f}, median {statistics.median(scores):.1f}. Technical module names raise this number, so judge simplicity by reading samples too.", ""]
    def fa(e):
        ms = e["messages"]; lu = max(i for i, m in enumerate(ms) if m["role"] == "user")
        a = [m for m in ms[lu + 1:] if m["role"] == "assistant"][0]
        return "tool" if a.get("tool_calls") else "text"
    for sp in data:
        c = collections.Counter(fa(e) for e in data[sp])
        L.append(f"First reply after the last user message in {sp}: tool call {c['tool']}, text {c['text']} ({round(100*c['text']/len(data[sp]))}% text)")
    L.append("")
    lt = sum(1 for e in data["train"] if e["meta"]["est_tokens"] <= 2048)
    L += [f"Train examples that fit 2,048 tokens: {lt}", ""]
    open(os.path.join(os.path.dirname(D), "validation_report.md"), "w", encoding="utf-8").write("\n".join(L))
    print("\n".join(L[:30]))
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
