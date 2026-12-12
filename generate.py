"""Hunar roadmap dataset generator.

Builds train / val / test JSONL files in chat format with tool-calling traces.
Run: python generate.py
"""
import json, math, random, re, urllib.parse, itertools, os
from kb_core import all_modules, Module
from kb_a import ROLES_A
from kb_b import ROLES_B
from chat_pairs import CHAT
from chat_pairs_2 import CHAT2
import hashlib
CHAT_ALL = CHAT + CHAT2

ROLES = {r.id: r for r in ROLES_A + ROLES_B}
TRAIN_ROLES = ["data_analyst", "frontend_web", "backend_python", "ml_engineer", "devops", "digital_marketing"]
HELDOUT_ROLES = ["cybersecurity", "ux_designer"]
ASOF = "December 2026"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
TOKEN_OVERHEAD = 350  # tools block + chat template

SYSTEM = ("You are Hunar, a friendly career coach for students and professionals. "
          "Use simple, clear English that a beginner can understand. "
          "For a roadmap you need five things: the goal role, what the person already knows, daily time, time frame, and level. "
          "Ask only for what is missing. Research with web_search (tavily first, ddgs as backup), then build an ordered roadmap: "
          "prerequisites, phases, modules, topics. Get video and docs links only from find_resources and never invent links. "
          "If the full roadmap is too long, show phases and modules first and ask which module to open. "
          "Never promise a job.")

TOOLS = [
    {"type": "function", "function": {
        "name": "web_search",
        "description": "Search the web for current information. Use provider tavily first and ddgs as backup.",
        "parameters": {"type": "object", "properties": {
            "query": {"type": "string"},
            "provider": {"type": "string", "enum": ["tavily", "ddgs"]},
            "max_results": {"type": "integer"}}, "required": ["query", "provider"]}}},
    {"type": "function", "function": {
        "name": "find_resources",
        "description": "Find verified free docs and video resources for learning modules.",
        "parameters": {"type": "object", "properties": {
            "role": {"type": "string"},
            "modules": {"type": "array", "items": {"type": "object", "properties": {
                "id": {"type": "string"}, "name": {"type": "string"},
                "topics": {"type": "array", "items": {"type": "string"}}}, "required": ["id", "name"]}},
            "types": {"type": "array", "items": {"type": "string", "enum": ["docs", "video"]}}},
            "required": ["role", "modules"]}}},
]

KNOWN_LABEL = {
    "excel": "basic Excel", "statistics": "basic statistics", "sql": "some SQL", "python": "some Python",
    "pandas": "pandas", "visualization": "charts and graphs", "powerbi": "Power BI", "html": "basic HTML",
    "css": "basic CSS", "javascript": "some JavaScript", "git": "Git and GitHub", "react": "a little React",
    "typescript": "TypeScript", "linux": "Linux basics", "docker": "Docker basics", "networking": "networking basics",
    "cloud": "AWS basics", "math": "school-level math and some linear algebra", "numpy": "NumPy",
    "seo": "basic SEO", "social": "social media posting", "email": "email marketing basics",
    "analytics": "Google Analytics", "canva": "Canva", "figma": "Figma", "design": "visual design basics",
    "research": "user research basics", "writing": "good writing skills", "testing": "writing tests",
    "api": "building APIs", "security": "security basics", "scripting": "Bash scripting",
    "ml": "basic machine learning", "deep": "deep learning basics", "incident": "incident response basics",
}
TF = {8: "2 months", 12: "3 months", 16: "4 months", 24: "6 months", 36: "9 months", 52: "1 year"}
ORD = ["first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth", "eleventh", "twelfth"]
STOP = {"and", "with", "for", "the", "to", "in", "of", "a", "basics", "skills", "data", "work", "job", "preparation",
        "portfolio", "projects", "fundamentals", "basic", "web", "building", "developer", "design"}


def dt(d):
    return "1 hour" if d == 1 else f"{d} hours"


def g(x):
    return f"{x:g}"


def yt(q):
    return "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(q)


def known_text(known, rng):
    if not known:
        return rng.choice(["nothing yet", "no experience", "nothing, I am starting from zero"])
    labels = [KNOWN_LABEL[k] for k in known]
    return labels[0] if len(labels) == 1 else ", ".join(labels[:-1]) + " and " + labels[-1]


# ---------------------------------------------------------------- planning
def make_plan(role, level, known, daily, weeks):
    B = daily * 6 * weeks
    mult = {"beginner": 1.0, "intermediate": 0.85, "expert": 0.8}[level]
    items, sk_known, sk_level, dropped = [], [], [], []
    for pi, (pn, pw, pm) in enumerate(role.phases):
        for m in pm:
            if m.project:
                items.append([pi, m, m.hours * (1.0 if level == "beginner" else 0.9), False])
                continue
            if level == "intermediate" and m.tier == 0:
                sk_level.append(m); continue
            if level == "expert" and m.tier <= 1:
                sk_level.append(m); continue
            if set(m.tags) & set(known):
                if level == "beginner":
                    items.append([pi, m, m.hours * 0.35, True])
                else:
                    sk_known.append(m)
                continue
            items.append([pi, m, m.hours * mult, False])
    if len([i for i in items if not i[1].project]) < 2:
        return None
    base = sum(i[2] for i in items)
    if B < base:
        for i in sorted([i for i in items if i[1].optional], key=lambda x: -x[2]):
            if B >= base:
                break
            items.remove(i); dropped.append(i[1]); base -= i[2]
    ratio = B / base
    info = dict(B=B, base=base, ratio=ratio)
    if ratio < 0.6:
        return dict(infeasible=True, items=items, **info)
    if ratio > 2.0:
        return None
    scale = min(ratio, 1.7)
    mods = []
    for pi, m, h, rev in items:
        mods.append(dict(m=m, pi=pi, hours=max(3.0, round(h * scale * 2) / 2), review=rev))
    total = sum(x["hours"] for x in mods)
    leftover = B - total
    if leftover >= 12:
        extra = Module("extra", "Extra Practice and Portfolio Projects",
                       "You have extra time, so use it to build projects. Projects are the best proof of skill.",
                       0, 2,
                       [("Pick a real problem", "choose a project you care about"),
                        ("Build it step by step", "start small and add features"),
                        ("Ask for feedback", "show it to a friend or a mentor"),
                        ("Fix and improve", "use the feedback to make it better"),
                        ("Share it publicly", "put it online with a clear description")],
                       [], f"{role.title} project ideas for beginners",
                       "Finish one extra project and write a short summary of what you learned.")
        extra.docs = [role.phases[-1][2][-1].docs[0]]
        cap = [k for k, x in enumerate(mods) if x["m"].project]
        pos = cap[0] if cap else len(mods)
        mods.insert(pos, dict(m=extra, pi=mods[pos - 1]["pi"] if pos > 0 else 0,
                              hours=round(leftover * 2) / 2, review=False))
        total += mods[pos]["hours"]
    if abs(total - B) / B > 0.05:
        return None
    # numbering, phases
    for n, x in enumerate(mods, 1):
        x["n"] = n
        x["days"] = math.ceil(x["hours"] / daily)
    ids = {x["m"].id: x["n"] for x in mods}
    for x in mods:
        for r in x["m"].requires:
            if r in ids:
                assert ids[r] < x["n"], (role.id, x["m"].id, r)
    phases = []
    for pi in sorted({x["pi"] for x in mods}):
        ms = [x for x in mods if x["pi"] == pi]
        hrs = sum(x["hours"] for x in ms)
        phases.append(dict(name=role.phases[pi][0], why=role.phases[pi][1], mods=ms, hours=hrs,
                           weeks=hrs / (daily * 6)))
    return dict(infeasible=False, role=role, level=level, known=list(known), daily=daily, weeks=weeks,
                B=B, total=total, mods=mods, phases=phases, ids=ids,
                sk_known=sk_known, sk_level=sk_level, dropped=dropped, mode="A" if len(mods) <= 6 else "B")


def fmt_weeks(w):
    return "about 1 week" if w < 1.5 else f"about {round(w)} weeks"


# ---------------------------------------------------------------- research + resources (tool results)
def search_trace(plan, rng, failure=None):
    role = plan["role"]
    names = [x["m"].name for x in plan["mods"] if x["m"].id != "extra"]
    topics = [t[0] for x in plan["mods"] for t in x["m"].topics]
    allmods = [x["m"] for x in plan["mods"] if x["m"].docs]
    queries = [f"{role.title} skills required 2026", f"{role.title} learning roadmap for beginners",
               f"{role.title} tools and technologies in demand"]
    provs = ["tavily", "tavily", "ddgs"]
    rng2 = random.Random(f"{role.id}-{plan['level']}-{plan['daily']}-{plan['weeks']}-{','.join(plan['known'])}")

    core_names = [x["m"].name for x in plan["mods"] if not x["m"].project and x["m"].id != "extra"] or names
    core_topics = [t[0] for x in plan["mods"] if not x["m"].project and x["m"].id != "extra" for t in x["m"].topics] or topics

    def result(k, prov):
        a = rng2.sample(core_topics, min(4, len(core_topics))); b = rng2.sample(core_topics, min(3, len(core_topics)))
        c = rng2.sample(core_names, min(3, len(core_names)))
        m1 = allmods[(k * 2) % len(allmods)]; m2 = allmods[(k * 2 + 1) % len(allmods)]
        if k == 0:
            sn = [f"Employers often look for skills such as {', '.join(c)}.", f"Typical job tasks involve {b[0].lower()} and {b[-1].lower()}."]
        elif k == 1:
            sn = [f"A common learning order starts with {core_names[0]} and moves on to {core_names[min(1, len(core_names)-1)]}.",
                  f"Learners do best when they build small projects alongside {core_names[-1]}."]
        else:
            sn = [f"Popular topics include {a[0].lower()}, {a[-1].lower()} and {c[0]}.", f"Learners also practice {b[0].lower()} in projects."]
        res = [dict(title=m1.docs[0][0], url=m1.docs[0][1], snippet=sn[0]),
               dict(title=m2.docs[0][0], url=m2.docs[0][1], snippet=sn[1])]
        return json.dumps(dict(provider=prov, query=queries[k], results=res), ensure_ascii=False), res

    def call(cid, k, prov):
        return dict(id=cid, type="function", function=dict(name="web_search",
                    arguments=dict(query=queries[k], provider=prov, max_results=2)))

    def tool(cid, content):
        return dict(role="tool", tool_call_id=cid, name="web_search", content=content)

    msgs, sources = [], []
    err = lambda p: json.dumps(dict(error="rate_limited" if p == "tavily" else "no_results", provider=p))
    if failure is None:
        calls = [call(f"call_{k+1}", k, provs[k]) for k in range(3)]
        msgs.append(dict(role="assistant", content="", tool_calls=calls))
        for k in range(3):
            c, res = result(k, provs[k]); msgs.append(tool(f"call_{k+1}", c)); sources.append(res[0])
    elif failure == "retry":
        calls = [call(f"call_{k+1}", k, provs[k]) for k in range(3)]
        msgs.append(dict(role="assistant", content="", tool_calls=calls))
        msgs.append(tool("call_1", err("tavily")))
        for k in (1, 2):
            c, res = result(k, provs[k]); msgs.append(tool(f"call_{k+1}", c)); sources.append(res[0])
        msgs.append(dict(role="assistant", content="", tool_calls=[call("call_4", 0, "ddgs")]))
        c, res = result(0, "ddgs"); msgs.append(tool("call_4", c)); sources.insert(0, res[0])
    elif failure == "all_fail":
        msgs.append(dict(role="assistant", content="", tool_calls=[call("call_1", 0, "tavily"), call("call_2", 1, "tavily")]))
        msgs.append(tool("call_1", err("tavily"))); msgs.append(tool("call_2", err("tavily")))
        msgs.append(dict(role="assistant", content="", tool_calls=[call("call_3", 0, "ddgs"), call("call_4", 1, "ddgs")]))
        msgs.append(tool("call_3", err("ddgs"))); msgs.append(tool("call_4", err("ddgs")))
    seen, src = set(), []
    for s in sources:
        if s["url"] not in seen:
            seen.add(s["url"]); src.append(s)
    return msgs, src


def resources_for(m):
    r = [dict(type="docs", title=t, url=u, verified=True) for t, u in m.docs]
    r.append(dict(type="video", title=f"YouTube search: {m.vq}", url=yt(m.vq), verified=True,
                  note="search link; choose a recent, well-rated free video"))
    return r


def resource_trace(plan, targets, cid="call_r"):
    args = dict(role=plan["role"].title, types=["docs", "video"],
                modules=[dict(id=f"M{x['n']}", name=x["m"].name, topics=[t[0] for t in x["m"].topics]) for x in targets])
    call = dict(id=cid, type="function", function=dict(name="find_resources", arguments=args))
    out = [dict(module_id=f"M{x['n']}", name=x["m"].name, resources=resources_for(x["m"])) for x in targets]
    return [dict(role="assistant", content="", tool_calls=[call]),
            dict(role="tool", tool_call_id=cid, name="find_resources", content=json.dumps(out, ensure_ascii=False))]


# ---------------------------------------------------------------- rendering
INTROS = ["Great goal! Here is your personal plan.", "Thanks for the details. Here is a plan made for you.",
          "Nice, let's make this simple. Here is your roadmap."]


def render_head(plan, rng, sources):
    role = plan["role"]
    lines = [rng.choice(INTROS), "", f"## Your {role.title} roadmap", "",
             f"**Plan size:** about {g(plan['total'])} study hours in {len(plan['mods'])} modules and "
             f"{len(plan['phases'])} {'phase' if len(plan['phases'])==1 else 'phases'}. I count 6 study days a week at {dt(plan['daily'])} a day.", "",
             "### Before you start (prerequisites)"]
    lines += [f"- **{n}:** {e}" for n, e in role.prereqs]
    notes = []
    if plan["sk_known"]:
        notes.append("**You already know this, so I skipped it:** " + ", ".join(m.name for m in plan["sk_known"]) + ".")
    if plan["sk_level"]:
        sl = plan["sk_level"]
        names_ = ", ".join(m.name for m in sl) if len(sl) <= 3 else ", ".join(m.name for m in sl[:3]) + f" and {len(sl)-3} more"
        notes.append(f"**Skipped for your {plan['level']} level:** {names_}. If any of these feels hard, tell me and I will add it back.")
    rev = [x["m"].name for x in plan["mods"] if x["review"]]
    if rev:
        notes.append("**Quick review only (you know some of it):** " + ", ".join(rev) + ".")
    if plan["dropped"]:
        notes.append("**Left out to fit your time (learn later):** " + ", ".join(m.name for m in plan["dropped"]) + ".")
    if notes:
        lines += [""] + notes
    return lines


def render_sources(sources):
    if not sources:
        return []
    return ["", "**Sources I checked (" + ASOF + "):** " + "; ".join(f"[{s['title']}]({s['url']})" for s in sources)]


def next_line(plan, x):
    nxt = [y for y in plan["mods"] if y["n"] == x["n"] + 1]
    return f"Module {nxt[0]['n']}: {nxt[0]['m'].name}" if nxt else "You have finished the modules. See the next steps below."


def render_overview(plan, rng, sources, note=None, ask=True):
    role = plan["role"]
    L = render_head(plan, rng, sources)
    if note:
        L += ["", note]
    for k, ph in enumerate(plan["phases"], 1):
        L += ["", f"### Phase {k}: {ph['name']} ({fmt_weeks(ph['weeks'])})", ph["why"]]
        for x in ph["mods"]:
            L.append(f"- **Module {x['n']}: {x['m'].name}** (about {g(x['hours'])}h) - {x['m'].why}")
    L += ["", f"**At the end:** {role.final}"]
    L += render_sources(sources)
    L += ["", "**Which module do you want to open first?** Tell me its name or number, and I will give you every topic to learn in it, plus free videos and docs."]
    return "\n".join(L)


def res_by_module(tool_msg):
    return {d["module_id"]: d["resources"] for d in json.loads(tool_msg["content"])}


def res_lines(rs):
    out = []
    for r in rs:
        out.append(f"- {'Docs' if r['type']=='docs' else 'Video'}: [{r['title']}]({r['url']})")
    return out


def render_full(plan, rng, sources, res_msg):
    role = plan["role"]
    rbm = res_by_module(res_msg)
    L = render_head(plan, rng, sources)
    for k, ph in enumerate(plan["phases"], 1):
        L += ["", f"### Phase {k}: {ph['name']} ({fmt_weeks(ph['weeks'])})", ph["why"]]
        for x in ph["mods"]:
            L += ["", f"#### Module {x['n']}: {x['m'].name} (about {g(x['hours'])}h, ~{x['days']} study days)",
                  f"*Why:* {x['m'].why}", "*Learn, in this order:*"]
            L += [f"{i}. {t[0]}" for i, t in enumerate(x["m"].topics, 1)]
            L += ["*Free resources:*"] + res_lines(rbm[f"M{x['n']}"])
            L += [f"*Practice:* {x['m'].practice}", f"*Next:* {next_line(plan, x)}"]
    L += ["", f"### Next steps", role.final]
    L += render_sources(sources)
    L += ["", "Want more detail on any module, like what each topic means? Tell me its name or number."]
    return "\n".join(L)


def render_detail(plan, x, res_msg):
    m = x["m"]
    rbm = res_by_module(res_msg)
    L = [f"## Module {x['n']}: {m.name}", "", f"**Why this module matters:** {m.why}",
         f"**Time:** about {g(x['hours'])} hours (~{x['days']} study days at {dt(plan['daily'])} a day)"]
    reqs = [f"Module {plan['ids'][r]}" for r in m.requires if r in plan["ids"]]
    if reqs:
        L.append("**Finish first:** " + ", ".join(reqs))
    if x["review"]:
        L.append("**Note:** you already know some of this, so treat it as a quick review. Skim what you know and spend time on what feels new.")
    L += ["", "### What to learn, in order"]
    L += [f"{i}. **{t[0]}** - {t[1]}." for i, t in enumerate(m.topics, 1)]
    L += ["", "### Free resources"] + res_lines(rbm[f"M{x['n']}"])
    L += ["", "### Practice task", m.practice, "", "### What comes next"]
    nxt = [y for y in plan["mods"] if y["n"] == x["n"] + 1]
    if nxt:
        L.append(f"Go to **Module {nxt[0]['n']}: {nxt[0]['m'].name}** - {nxt[0]['m'].why}")
    else:
        L.append(plan["role"].final)
    L += ["", "Want details for another module? Tell me its name or number."]
    return "\n".join(L)


# ---------------------------------------------------------------- user messages
PERSONAS = ["college student", "final-year student", "working professional", "school student", "fresher", "graduate"]


def form_message(role, level, known, daily, weeks, rng):
    goal = rng.choice(role.aliases + [role.title])
    k = known_text(known, rng); tf = TF[weeks]; d = dt(daily)
    style = rng.choice(["form", "c1", "c2", "c3", "c4", "c5"])
    L = level.capitalize()
    if style == "form":
        return f"Goal / Target role: {role.title}\nWhat I already know: {k}\nDaily time: {d}\nTarget time frame: {tf}\nExperience level: {L}"
    if style == "c1":
        return f"I want to become a {goal}. I already know {k}. I can study {d} every day and I want to be ready in {tf}. My level is {level}."
    if style == "c2":
        return f"hi, i am a {rng.choice(PERSONAS)} and want a career as {goal}. what i know: {k}. time: {d} per day, target {tf}, {level} level"
    if style == "c3":
        return f"Can you make me a roadmap for {goal}? I am {level}, I know {k}, I can give {d} daily, and I want to finish in {tf}."
    if style == "c4":
        return f"goal: {goal}, {tf}, {d}/day, level: {level}, already know: {k}"
    return f"I work full time so I only get {d} a day. I want to switch to {goal} in {tf}. Level: {level}. Already know: {k}."


def keyword(plan, x, rng):
    others = " ".join(y["m"].name.lower() for y in plan["mods"] if y is not x)
    for w in re.findall(r"[A-Za-z0-9/+#]+", x["m"].name):
        wl = w.lower()
        if wl in STOP or len(wl) < 3:
            continue
        if wl not in re.findall(r"[a-z0-9/+#]+", others):
            return wl
    return x["m"].name.lower()


def typo(w, rng):
    if len(w) < 6:
        return w
    i = rng.randrange(1, len(w) - 2)
    return w[:i] + w[i + 1] + w[i] + w[i + 2:]


def select_message(plan, x, rng):
    n, name = x["n"], x["m"].name
    kw = keyword(plan, x, rng)
    t = rng.choice(["num", "num2", "details", "more", "kw", "kw2", "learn", "explain", "topics", "ord", "typo", "show"])
    pre = rng.choice(["", "", "ok ", "great, ", "now ", "thanks. "])
    if t == "num": s = f"module {n}"
    elif t == "num2": s = f"{n}"
    elif t == "details": s = f"details of module {n} please"
    elif t == "more": s = f"tell me more about {name.lower()}"
    elif t == "kw": s = f"{kw} details"
    elif t == "kw2": s = f"what about the {kw} part?"
    elif t == "learn": s = f"what do I learn in {name}?"
    elif t == "explain": s = f"explain {name.lower()}"
    elif t == "topics": s = f"give me topics for module {n}"
    elif t == "ord": s = f"the {ORD[n-1]} one" if n <= len(ORD) else f"module {n}"
    elif t == "typo": s = f"{typo(kw, rng)} details"
    else: s = f"show me {name}"
    return pre + s


# ---------------------------------------------------------------- example assembly
def finish(messages, meta, split, kind, idx):
    chars = sum(len(m.get("content") or "") + len(json.dumps(m.get("tool_calls", ""), ensure_ascii=False)) for m in messages)
    meta = dict(meta); meta["est_tokens"] = math.ceil(chars / 3.6) + TOKEN_OVERHEAD
    meta["train_on"] = "all_assistant"
    return dict(id=f"{split}-{kind}-{idx:05d}", split=split, type=kind,
                messages=[dict(role="system", content=SYSTEM)] + messages, tools=TOOLS, meta=meta)


def plan_meta(plan, **kw):
    d = dict(role=plan["role"].id, level=plan["level"], daily=plan["daily"], weeks=plan["weeks"], known=plan["known"],
             mode=plan["mode"], budget_hours=plan["B"], total_hours=plan["total"],
             module_order=[x["m"].id for x in plan["mods"]], synthetic_tool_results=True)
    d.update(kw)
    return d


def known_sets(role, level, rng):
    pool = sorted({t for m in all_modules(role) for t in m.tags if t in KNOWN_LABEL})
    size = {"beginner": [0, 0, 1, 2], "intermediate": [1, 2, 3], "expert": [2, 3, 4]}[level]
    out = []
    for _ in range(4):
        k = rng.choice(size)
        out.append(tuple(sorted(rng.sample(pool, min(k, len(pool))))))
    return out


def combos(role):
    rng = random.Random(f"combos-{role.id}")
    good, bad, seen = [], [], set()
    for level in ["beginner", "intermediate", "expert"]:
        for daily in [1, 2, 3, 4]:
            for weeks in [8, 12, 16, 24, 36, 52]:
                for kn in known_sets(role, level, rng):
                    key = (level, daily, weeks, kn)
                    if key in seen:
                        continue
                    seen.add(key)
                    p = make_plan(role, level, kn, daily, weeks)
                    if p is None:
                        continue
                    (bad if p["infeasible"] else good).append(key)
    rng.shuffle(good); rng.shuffle(bad)
    return good, bad


def build_research_example(role, key, split, rng, failure=None):
    level, daily, weeks, kn = key
    plan = make_plan(role, level, kn, daily, weeks)
    user = form_message(role, level, kn, daily, weeks, rng)
    msgs = [dict(role="user", content=user)]
    tmsgs, src = search_trace(plan, rng, failure)
    msgs += tmsgs
    if failure == "all_fail":
        plan_b = dict(plan, mode="B")
        text = render_overview(plan_b, rng, [], note="**Note:** live research was not available right now, so this plan uses what I already know and may miss very recent changes. I can try the live search again later. Links will be added when search works.", ask=True)
        text = text.replace("plus free videos and docs.", "and I will try to add free videos and docs when search works.")
        meta = plan_meta(plan_b, user_message=user, failure=failure)
        msgs.append(dict(role="assistant", content=text))
        return plan, msgs, meta, "overview"
    if plan["mode"] == "A":
        rt = resource_trace(plan, plan["mods"])
        msgs += rt
        msgs.append(dict(role="assistant", content=render_full(plan, rng, src, rt[1])))
        return plan, msgs, plan_meta(plan, user_message=user, failure=failure), "full_roadmap"
    msgs.append(dict(role="assistant", content=render_overview(plan, rng, src)))
    return plan, msgs, plan_meta(plan, user_message=user, failure=failure), "overview"


def build_detail(plan, ctx_msgs, rng):
    x = rng.choice(plan["mods"])
    umsg = select_message(plan, x, rng)
    rt = resource_trace(plan, [x], cid="call_d")
    msgs = list(ctx_msgs) + [dict(role="user", content=umsg)] + rt
    msgs.append(dict(role="assistant", content=render_detail(plan, x, rt[1])))
    return msgs, plan_meta(plan, selected_module=x["m"].id, selected_number=x["n"], user_message=umsg)


def build_ambiguous(plan, ctx_msgs, rng):
    names = {x["n"]: x["m"].name for x in plan["mods"]}
    tok = {}
    for n, nm in names.items():
        for w in set(re.findall(r"[a-z0-9]+", nm.lower())):
            if w not in STOP and len(w) >= 3:
                tok.setdefault(w, []).append(n)
    shared = {w: ns for w, ns in tok.items() if len(ns) >= 2}
    if not shared:
        return None
    w = sorted(shared)[rng.randrange(len(shared))]
    ns = shared[w][:3]
    umsg = rng.choice([f"{w} details", f"tell me about {w}", f"what about the {w} part?"])
    opts = "\n".join(f"- Module {n}: {names[n]}" for n in ns)
    txt = f"I found more than one module about \"{w}\":\n{opts}\n\nWhich one do you want to open? Tell me the number."
    return list(ctx_msgs) + [dict(role="user", content=umsg), dict(role="assistant", content=txt)], \
        plan_meta(plan, user_message=umsg, ambiguous_token=w, candidates=ns)


NOMATCH = ["blockchain", "quantum computing", "game design", "photography", "cooking", "robotics"]


def build_nomatch(plan, ctx_msgs, rng):
    w = rng.choice(NOMATCH)
    umsg = rng.choice([f"{w} details", f"tell me about {w}", f"what about {w}?"])
    lst = "\n".join(f"- Module {x['n']}: {x['m'].name}" for x in plan["mods"])
    txt = (f"I do not see \"{w}\" in your roadmap. Here are your modules:\n{lst}\n\n"
           f"Pick a module by name or number. If you want {w} added to your plan, tell me and we can talk about it.")
    return list(ctx_msgs) + [dict(role="user", content=umsg), dict(role="assistant", content=txt)], \
        plan_meta(plan, user_message=umsg, no_match=w)


FIELDS = ["goal", "known", "daily", "tf", "level"]
Q = {"daily": "How many hours can you study each day?",
     "tf": "In how much time do you want to reach your goal? For example, 6 months.",
     "level": "How would you describe your level: beginner, intermediate or expert?",
     "known": "What do you already know about this field? It is fine to say nothing yet."}


def build_missing(role, rng):
    level = rng.choice(["beginner", "intermediate", "expert"]); daily = rng.choice([1, 2, 3, 4])
    weeks = rng.choice(list(TF)); kn = known_sets(role, level, rng)[0]
    provide = ["goal"] + rng.sample(["known", "daily", "tf", "level"], rng.choice([0, 1, 2, 3]))
    goal = rng.choice(role.aliases + [role.title])
    parts = []
    if "goal" in provide: parts.append(f"I want to become a {goal}.")
    if "known" in provide: parts.append(f"I know {known_text(kn, rng)}.")
    if "daily" in provide: parts.append(f"I can study {dt(daily)} a day.")
    if "tf" in provide: parts.append(f"I want to finish in {TF[weeks]}.")
    if "level" in provide: parts.append(f"I am a {level}.")
    umsg = " ".join(parts)
    missing = [f for f in ["daily", "tf", "level", "known"] if f not in provide]
    ask = missing[:2]
    qs = "\n".join(f"{i}. {Q[f]}" for i, f in enumerate(ask, 1))
    lead = "Nice goal!" if len(ask) else ""
    txt = (f"{lead} To make a plan that really fits you, I need {'one more thing' if len(ask)==1 else 'two more things'}:\n{qs}\n\n"
           "You can answer in one short line.")
    return [dict(role="user", content=umsg), dict(role="assistant", content=txt)], \
        dict(role=role.id, kind="missing_info", provided=provide, asked=ask, user_message=umsg)


VAGUE = [
    ("I want a good job in computers but I don't know what to learn", ["frontend_web", "backend_python", "data_analyst"]),
    ("Please help me choose a career. I like computers and creative work", ["ux_designer", "frontend_web", "digital_marketing"]),
    ("I just finished college and I'm confused about my career", ["data_analyst", "digital_marketing", "backend_python"]),
    ("I want to earn well and work from home. What skill should I learn?", ["frontend_web", "digital_marketing", "data_analyst"]),
    ("I like solving problems and working with numbers, what career fits me?", ["data_analyst", "ml_engineer", "backend_python"]),
    ("I like drawing and also like phones and apps. What can I become?", ["ux_designer", "frontend_web", "digital_marketing"]),
    ("I want to switch my career from teaching to tech. Where do I start?", ["data_analyst", "frontend_web", "digital_marketing"]),
    ("My friend says tech is good. What should I choose?", ["backend_python", "devops", "data_analyst"]),
    ("I'm in 12th grade and want an IT career, suggest something", ["frontend_web", "backend_python", "cybersecurity"]),
    ("I enjoy writing and social media, what job can I do?", ["digital_marketing", "ux_designer", "data_analyst"]),
    ("I like protecting things and solving puzzles, any career?", ["cybersecurity", "devops", "backend_python"]),
    ("I want to work with data or AI but I don't know the difference", ["data_analyst", "ml_engineer", "backend_python"]),
]


def build_vague(phrase, ids):
    lines = "\n".join(f"- **{ROLES[i].title}:** {ROLES[i].intro}" for i in ids)
    txt = (f"That is okay. Many people start without a clear goal, and you can change your path later. "
           f"Here are three directions that may fit you:\n{lines}\n\n"
           "Which one sounds most like you? Or tell me what you enjoy doing, and I will help you choose.")
    return [dict(role="user", content=phrase), dict(role="assistant", content=txt)], dict(kind="vague_goal", user_message=phrase, suggested=ids)


def build_infeasible(role, key, rng):
    level, daily, weeks, kn = key
    plan = make_plan(role, level, kn, daily, weeks)
    base, B = plan["base"], plan["B"]
    user = form_message(role, level, kn, daily, weeks, rng)
    need_w = math.ceil(base / (daily * 6))
    need_d = math.ceil(base / (weeks * 6) * 2) / 2
    items = [i for i in plan["items"]]
    cum, k = 0, 0
    for i in items:
        if cum + i[2] <= B: cum += i[2]; k += 1
        else: break
    opts = [f"**Option A - more time:** keep {dt(daily)} a day and plan for about {need_w} weeks."]
    if need_d <= 6:
        opts.append(f"**Option B - more hours:** keep {weeks} weeks and study about {g(need_d)} hours a day.")
    if k >= 2:
        opts.append(f"**Option C - smaller first goal:** start with the first {k} modules ({g(round(cum))} hours) and continue later.")
    txt = (f"Thanks for the details. Here is an honest check: becoming job-ready as a {role.title} needs about {g(round(base))} study hours at your level. "
           f"With {dt(daily)} a day for {TF[weeks]} you have about {g(B)} hours, and that is not enough for the full plan. "
           "I do not want to give you a plan that makes you feel behind. You can choose one of these:\n\n" + "\n".join(opts) +
           "\n\nWhich option do you prefer?")
    return [dict(role="user", content=user), dict(role="assistant", content=txt)], \
        dict(role=role.id, kind="infeasible", level=level, daily=daily, weeks=weeks, known=list(kn), base_hours=round(base), budget_hours=B, user_message=user)


def build_edit(plan, ctx_msgs, rng, role):
    which = rng.choice(["daily", "weeks"])
    d2, w2 = plan["daily"], plan["weeks"]
    if which == "daily":
        d2 = rng.choice([x for x in [1, 2, 3, 4] if x != plan["daily"]])
        umsg = rng.choice([f"Update: I can only study {dt(d2)} a day now.", f"My schedule changed. I now have {dt(d2)} daily.",
                           f"Can you change the plan for {dt(d2)} per day?"])
    else:
        w2 = rng.choice([x for x in TF if x != plan["weeks"]])
        umsg = rng.choice([f"I now want to finish in {TF[w2]}.", f"Can we change the time frame to {TF[w2]}?", f"My deadline is now {TF[w2]}."])
    p2 = make_plan(role, plan["level"], tuple(plan["known"]), d2, w2)
    if p2 is None or p2["infeasible"] or p2["mode"] != "B":
        return None
    note = f"**Updated plan:** before, your plan had about {g(plan['total'])} hours. Now it has about {g(p2['total'])} hours ({dt(d2)} a day, {TF[w2]})."
    txt = render_overview(p2, rng, [], note=note).replace("Great goal! Here is your personal plan.", "Done! Here is your updated plan.") \
        .replace("Thanks for the details. Here is a plan made for you.", "Done! Here is your updated plan.") \
        .replace("Nice, let's make this simple. Here is your roadmap.", "Done! Here is your updated plan.")
    return list(ctx_msgs) + [dict(role="user", content=umsg), dict(role="assistant", content=txt)], \
        plan_meta(p2, user_message=umsg, edited=which, previous_daily=plan["daily"], previous_weeks=plan["weeks"])


def build_followup(plan, ctx_msgs, rng, role):
    """Follow-up chat after a roadmap overview. The right behavior is a short text answer, with NO tool call."""
    mods = plan["mods"]; d, w = plan["daily"], plan["weeks"]; m1 = mods[0]
    x = rng.choice(mods)
    faster_d = d + 1
    pool = [
        (["thanks!", "thank you, this looks great", "ok thanks"],
         f"You are welcome! When you are ready, tell me which module to open first. Module 1 ({m1['m'].name}) is a good place to start."),
        (["is this plan too hard for me?", "will I be able to finish this?"],
         f"It is a serious plan, but it is made for your level ({plan['level']}) and your time ({dt(d)} a day). Each module has a small practice task so you can see progress. If it feels too heavy after the first week, tell me and I will make it lighter or give it more time."),
        (["what if I miss a few days?", "I have exams next week, can I pause?"],
         "You can miss days or pause without breaking the plan. The plan already counts 6 study days a week, so you have one rest day. If you miss more, continue from where you stopped. If you need a longer break, tell me and I will update the timeline."),
        (["can I finish faster?", "how can I complete this in less time?"],
         f"Your plan has about {g(plan['total'])} study hours. To finish faster you need more hours each day. With {dt(faster_d)} a day, the same plan would take about {math.ceil(plan['total'] / (faster_d * 6))} weeks instead of {w}. Rushing can hurt learning, so only raise your time if you can keep it up."),
        (["do I need to buy any course?", "are the resources free?"],
         "No. I choose free documents and free videos first. When you open a module, I will find free resources for it. You can add a paid course later if you want, but you do not need one to follow this plan."),
        (["how many hours a week is this?", "how much time per week do I need?"],
         f"At {dt(d)} a day and 6 study days a week, it is about {d * 6} hours a week."),
        ([f"why is {x['m'].name} in my plan?", f"do I really need {x['m'].name}?"],
         f"Here is the short reason: {x['m'].why} It is Module {x['n']} in your plan, so you will reach it after the earlier modules prepare you for it."),
        (["what jobs can I apply for after this?", "will I get a job after this plan?"],
         f"After you finish the modules and your portfolio projects, you can start applying for junior {role.title} roles, internships, or freelance work. I cannot promise a job, because that depends on the market and your effort, but real projects and interview practice make your chances much stronger."),
        (["can you make it easier?", "this is too much for me"],
         "Yes. I can do it in two ways: give you more time for the same modules, or keep only the core modules for now and leave the rest for later. Tell me which one you prefer, or give me a new daily time or deadline."),
        (["I feel lost", "I don't know where to begin"],
         f"That is okay, and it is exactly why the plan is in small steps. Start with only Module 1: {m1['m'].name}. Do its first topic today, nothing more. When you finish, come back and I will help you with the next step."),
        ([f"how long will module {x['n']} take?", f"how much time for {x['m'].name}?"],
         f"Module {x['n']}, {x['m'].name}, is planned for about {g(x['hours'])} hours. That is around {x['days']} study days at {dt(d)} a day."),
        (["I want to change my goal to something else", "can I change my target role?"],
         "Sure. Tell me the new goal, and I will make a new plan. Your daily time, deadline and level can stay the same unless you want to change them."),
        (["what should I do today?", "where do I start right now?"],
         f"Open Module 1: {m1['m'].name}. Study its first topic, {m1['m'].topics[0][0]}, for about {dt(d)} and try a small practice. When you are ready for the full topic list and free resources, tell me \"module 1\"."),
    ]
    users, ans = rng.choice(pool)
    umsg = rng.choice(users)
    return list(ctx_msgs) + [dict(role="user", content=umsg), dict(role="assistant", content=ans)], \
        plan_meta(plan, user_message=umsg)


INTERESTS = {
    "I like drawing and designing things": ["ux_designer", "frontend_web", "digital_marketing"],
    "I like numbers and charts": ["data_analyst", "ml_engineer", "digital_marketing"],
    "I like solving puzzles and logic": ["backend_python", "cybersecurity", "ml_engineer"],
    "I enjoy writing and social media": ["digital_marketing", "ux_designer", "data_analyst"],
    "I like building websites": ["frontend_web", "backend_python", "ux_designer"],
    "I like working with computers and servers": ["devops", "cybersecurity", "backend_python"],
    "I like protecting things and finding problems": ["cybersecurity", "devops", "backend_python"],
    "I am curious about AI": ["ml_engineer", "data_analyst", "backend_python"],
    "I like talking to people and understanding them": ["ux_designer", "digital_marketing", "data_analyst"],
    "I want to work from home": ["frontend_web", "digital_marketing", "data_analyst"],
}
SITUATIONS = ["I just finished college", "I am in 12th grade", "I work as a teacher", "I am a fresh graduate",
              "I am a school student", "I work in a shop and want a change", "I lost my job last month",
              "I want to restart my career after a break", "I am in the final year of university", "I am 35 and want a new career"]
WANTS = ["What career should I choose?", "Where should I start?", "Can you suggest something?", "What fits me?"]


def vague_phrases():
    rng = random.Random("vague-v2")
    combos = [(s, i, w) for s in SITUATIONS for i in INTERESTS for w in WANTS]
    rng.shuffle(combos)
    return [(f"{s}. {i}. {w}", INTERESTS[i]) for s, i, w in combos]


def vague_ids(ids, split):
    if split != "test":
        ids = [i for i in ids if i not in HELDOUT_ROLES]
        for extra in ["frontend_web", "backend_python", "data_analyst", "devops", "digital_marketing", "ml_engineer"]:
            if len(ids) >= 3: break
            if extra not in ids: ids.append(extra)
    return ids[:3]


def chat_split(q):
    if re.search(r"cyber|UI/UX|designer", q, re.I):
        return "test"   # keeps the two held-out roles out of train and val
    h = int(hashlib.md5(q.encode()).hexdigest(), 16) % 10
    return "val" if h == 0 else ("test" if h == 1 else "train")


# ---------------------------------------------------------------- main
def main():
    os.makedirs(OUT, exist_ok=True)
    data = {"train": [], "val": [], "test": []}
    counters = {s: 0 for s in data}

    seen = set()

    def add(split, kind, msgs, meta):
        seen.add(json.dumps(msgs, sort_keys=True))
        counters[split] += 1
        data[split].append(finish(msgs, meta, split, kind, counters[split]))

    plan_counts = {"train": 55, "val": 8, "test": 10}
    detail_counts = {"train": 2, "val": 1, "test": 1}
    misc = {"train": dict(amb=5, nom=5, miss=16, inf=8, edit=8, fol=14), "val": dict(amb=1, nom=1, miss=2, inf=2, edit=2, fol=2),
            "test": dict(amb=2, nom=2, miss=3, inf=2, edit=2, fol=3)}

    for rid in TRAIN_ROLES + HELDOUT_ROLES:
        role = ROLES[rid]
        good, bad = combos(role)
        heldout = rid in HELDOUT_ROLES
        pos = 0; bpos = 0
        splits = ["test"] if heldout else ["train", "val", "test"]
        for sp in splits:
            n = 14 if heldout else plan_counts[sp]
            keys = good[pos:pos + n]; pos += n
            ctxs = []
            for i, key in enumerate(keys):
                rng = random.Random(f"{rid}-{sp}-{i}")
                failure = None
                if sp == "train" and i % 12 == 5: failure = "retry"
                elif sp == "train" and i % 20 == 7: failure = "all_fail"
                plan, msgs, meta, kind = build_research_example(role, key, sp, rng, failure)
                if heldout: meta["heldout_role"] = True
                add(sp, kind, msgs, meta)
                if kind == "overview" and failure != "all_fail":
                    ctxs.append((plan, msgs))
                    for j in range(2 if sp == "train" else 1) if not heldout else range(1):
                        r2 = random.Random(f"{rid}-{sp}-{i}-d{j}")
                        m2, mt2 = build_detail(plan, msgs, r2)
                        if heldout: mt2["heldout_role"] = True
                        add(sp, "module_detail", m2, mt2)
            # misc
            cfg = misc[sp] if not heldout else dict(amb=1, nom=1, miss=2, inf=1, edit=0, fol=2)
            rng = random.Random(f"{rid}-{sp}-misc")
            for t in range(cfg["amb"]):
                if not ctxs: break
                r = build_ambiguous(*rng.choice(ctxs), rng)
                if r:
                    if heldout: r[1]["heldout_role"] = True
                    add(sp, "ambiguous_module", *r)
            for t in range(cfg["nom"]):
                if not ctxs: break
                r = build_nomatch(*rng.choice(ctxs), rng)
                if heldout: r[1]["heldout_role"] = True
                add(sp, "no_match_module", *r)
            for t in range(cfg["miss"]):
                for attempt in range(50):
                    r = build_missing(role, random.Random(f"{rid}-{sp}-miss{t}-{attempt}"))
                    if json.dumps(r[0], sort_keys=True) not in seen:
                        break
                if heldout: r[1]["heldout_role"] = True
                add(sp, "missing_info", *r)
            for t in range(cfg["inf"]):
                if bpos < len(bad):
                    r = build_infeasible(role, bad[bpos], random.Random(f"{rid}-{sp}-inf{t}")); bpos += 1
                    if heldout: r[1]["heldout_role"] = True
                    add(sp, "infeasible_timeline", *r)
            for t in range(cfg["edit"]):
                if not ctxs: break
                for _ in range(10):
                    pl, cm = rng.choice(ctxs)
                    r = build_edit(pl, cm, rng, role)
                    if r:
                        add(sp, "roadmap_edit", *r); break
            for t in range(cfg["fol"]):
                if not ctxs: break
                pl, cm = rng.choice(ctxs)
                r = build_followup(pl, cm, rng, role)
                if heldout: r[1]["heldout_role"] = True
                add(sp, "followup_chat", *r)

    allv = list(VAGUE) + vague_phrases()
    counts = {"train": 60, "val": 6, "test": 8}
    pos = {"train": 0, "val": 0, "test": 0}
    order = ["test"] * 8 + ["val"] * 6 + ["train"] * 60
    seen_ph = set()
    for (phrase, ids), sp in zip(allv, order * 20):
        if phrase in seen_ph: continue
        seen_ph.add(phrase)
        if pos[sp] >= counts[sp]: continue
        pos[sp] += 1
        add(sp, "vague_goal", *build_vague(phrase, vague_ids(list(ids), sp)))
    for q, a_ in CHAT_ALL:
        sp = chat_split(q)
        add(sp, "general_chat", [dict(role="user", content=q), dict(role="assistant", content=a_)], dict(kind="general_chat", user_message=q))

    for sp in data:
        random.Random(sp).shuffle(data[sp])
        with open(os.path.join(OUT, f"{sp}.jsonl"), "w", encoding="utf-8") as f:
            for ex in data[sp]:
                f.write(json.dumps(ex, ensure_ascii=False) + "\n")
    with open(os.path.join(OUT, "train_le2048.jsonl"), "w", encoding="utf-8") as f:
        n = 0
        for ex in data["train"]:
            if ex["meta"]["est_tokens"] <= 2048:
                f.write(json.dumps(ex, ensure_ascii=False) + "\n"); n += 1
    print({s: len(v) for s, v in data.items()}, "train_le2048:", n)


if __name__ == "__main__":
    main()
