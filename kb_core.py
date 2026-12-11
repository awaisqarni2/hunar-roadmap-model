"""Core structures for the Hunar role knowledge base.

Every role is written by hand. Topics use the compact form
"Topic = short explanation | Topic = short explanation".
Docs use "Title @ URL". Only stable, official or well-known pages are used.
"""
from dataclasses import dataclass


@dataclass
class Module:
    id: str
    name: str
    why: str
    hours: float
    tier: int            # 0 = foundations, 1 = core, 2 = advanced
    topics: list         # [(name, explanation)]
    docs: list           # [(title, url)]
    vq: str              # video search query
    practice: str
    tags: tuple = ()
    requires: tuple = ()
    optional: bool = False
    project: bool = False


@dataclass
class Role:
    id: str
    title: str
    aliases: list
    intro: str
    prereqs: list        # [(name, explanation)]
    phases: list         # [(phase name, why, [Module])]
    final: str
    known_pool: tuple = ()


def M(id, name, why, hours, tier, topics, docs, vq, practice,
      tags=(), requires=(), optional=False, project=False):
    tl = []
    for part in topics.split(" | "):
        n, e = part.split(" = ", 1)
        tl.append((n.strip(), e.strip()))
    dl = [tuple(x.split(" @ ")) for x in docs]
    for t, u in dl:
        assert u.startswith("https://"), (id, u)
    return Module(id, name, why, hours, tier, tl, dl, vq, practice,
                  tuple(tags), tuple(requires), optional, project)


def all_modules(role):
    return [m for _, _, mods in role.phases for m in mods]
