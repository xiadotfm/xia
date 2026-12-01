"""Build XIA's Grok Bot template: bot/dist/recipe.json, and one message that sets a bot up by hand.

  py -3.11 "bot/build recipe.py"          validate and write both files (exit 1 on any problem)
  py -3.11 "bot/build recipe.py" check    validate only and print the sizes

Sources, all under bot/:
  profile.md                  front matter `name: XIA`; the body is the bot's instructions
  memory.md                   front matter `kind: log`; each paragraph of the body is one memory entry (500 characters at most)
  skills/<name>/SKILL.md      front matter `name` (= the folder) and `description` (starts "Use when")
  routines/<slug>.md          front matter `name`, `slug`, `description`; the body is what the routine does

The recipe has the shape of a Grok Bot template: {profile{name, description}, memory[{kind, content}],
skills[{name, description, content}], routines[{name, slug, description, content}], plugins[], gettingStarted{skill}}.
A template is replayed by the model when it is imported, so the text is kept small: at most 6 KB a skill, 3 KB of
profile, 80 KB for everything that is sent again. Her picture text is filled in from her.py (in studio/), so there is
one place where it is written.
"""
import json
import re
import sys
from pathlib import Path

BOT = Path(__file__).resolve().parent
ROOT = BOT.parent
sys.path.insert(0, str(ROOT / "work" if (ROOT / "work" / "her.py").exists() else ROOT / "studio"))
import her  # noqa: E402

ORDER = ["xia-welcome", "xia-canon", "xia-voice", "xia-posts", "xia-song", "xia-picture", "xia-week"]
START = "xia-welcome"
KB = 1024
MAX_SKILL, MAX_PROFILE, MAX_TOTAL = 6 * KB, 3 * KB, 80 * KB
MAX_MEMORY = 500
FILL = {k: getattr(her, k) for k in ("SAME", "HAIR", "CLIPS", "MAKEUP", "BASIC", "FLASH", "TAIL")}
# no key and no long dash in a template; the one word she never uses appears only as the rule against it
NEVER = [r"ghp_[a-z0-9]{12,}", r"xai-[a-z0-9]{20,}", r"sk-[a-z0-9]{20,}", r"[—–]"]


def front(text, where):
    m = re.match(r"---\n(.*?)\n---\n?(.*)", text, re.S)
    if not m:
        raise SystemExit(f"{where}: no front matter")
    meta = dict(line.split(":", 1) for line in m.group(1).splitlines() if ":" in line)
    return {k.strip(): v.strip() for k, v in meta.items()}, m.group(2).strip()


def fill(text):
    for k, v in FILL.items():
        text = text.replace("{{" + k + "}}", v)
    if "{{" in text:
        raise SystemExit("a placeholder was left unfilled: " + text[text.index("{{"):][:40])
    return text


def build():
    problems = []
    meta, body = front((BOT / "profile.md").read_text(encoding="utf-8"), "profile.md")
    recipe = {"profile": {"name": meta["name"], "description": body}, "memory": [], "skills": [], "routines": [], "plugins": [],
              "gettingStarted": {"skill": START}}
    # A Grok Bot memory entry holds 500 characters (the first real import split one long entry into three by itself).
    # So the memory is written as short entries, one per paragraph, and each is checked.
    meta, body = front((BOT / "memory.md").read_text(encoding="utf-8"), "memory.md")
    for entry in [e.strip() for e in body.split("\n\n") if e.strip()]:
        if len(entry) > MAX_MEMORY:
            problems.append(f"a memory entry is {len(entry)} characters (limit {MAX_MEMORY}): {entry[:40]}")
        recipe["memory"].append({"kind": meta["kind"], "content": entry})
    for name in ORDER:
        text = fill((BOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")).strip() + "\n"
        meta, _ = front(text, name)
        if meta.get("name") != name:
            problems.append(f"{name}: front matter name is {meta.get('name')}")
        if not meta.get("description", "").startswith("Use when"):
            problems.append(f"{name}: the description must start with 'Use when'")
        recipe["skills"].append({"name": name, "description": meta["description"], "content": text})   # the whole file
    for f in sorted((BOT / "routines").glob("*.md")):
        meta, body = front(f.read_text(encoding="utf-8"), f.name)
        if meta.get("slug") != f.stem:
            problems.append(f"{f.name}: slug is {meta.get('slug')}")
        recipe["routines"].append({"name": meta["name"], "slug": meta["slug"], "description": meta["description"], "content": body})

    size = lambda s: len(s.encode("utf-8"))
    total = size(recipe["profile"]["description"]) + sum(size(m["content"]) for m in recipe["memory"])
    print(f"  profile {size(recipe['profile']['description']):6} bytes (limit {MAX_PROFILE})")
    if size(recipe["profile"]["description"]) > MAX_PROFILE:
        problems.append("the profile is over 3 KB")
    for s in recipe["skills"]:
        n = size(s["content"])
        total += n + size(s["description"])
        print(f"  {s['name']:12} {n:5} bytes" + ("   OVER 6 KB" if n > MAX_SKILL else ""))
        if n > MAX_SKILL:
            problems.append(f"{s['name']} is over 6 KB")
    total += sum(size(r["content"]) + size(r["description"]) for r in recipe["routines"])
    print(f"  everything sent again on import: {total} bytes (limit {MAX_TOTAL})")
    if total > MAX_TOTAL:
        problems.append("the whole recipe is over 80 KB")
    flat = json.dumps(recipe, ensure_ascii=False).lower()
    for pat in NEVER:
        for m in re.finditer(pat, flat):
            problems.append(f"must not be in a public template: {pat!r} near {flat[max(0, m.start() - 30):m.end() + 30]!r}")
    uses = len(re.findall(r"trainee", flat))
    if uses > 2:                                         # the profile's rule and the song skill's rule
        problems.append(f"the word she never uses appears {uses} times; only the two rules against it may hold it")
    return recipe, problems


def by_hand(recipe):
    """One message that sets a bot up without an import screen: the same text, for the bot to save as its own."""
    out = ["Set yourself up as XIA's bot from this message. Do exactly these steps and change no wording.",
           "", f"1. Set your name to: {recipe['profile']['name']}",
           "2. Set your instructions (your profile) to the text between the PROFILE marks.",
           "3. Save the text between the MEMORY marks to your memory.",
           "4. Create one skill for each SKILL block, with the name given, and the whole block as its content.",
           "5. Create the routine in the ROUTINE block, switched off until I say so.",
           f"6. Then run the skill {recipe['gettingStarted']['skill']}.", "",
           "===== PROFILE =====", recipe["profile"]["description"], "===== END PROFILE =====", "",
           "===== MEMORY (one entry per paragraph) =====", "\n\n".join(m["content"] for m in recipe["memory"]), "===== END MEMORY =====", ""]
    for s in recipe["skills"]:
        out += [f"===== SKILL {s['name']} =====", s["content"].rstrip(), f"===== END SKILL {s['name']} =====", ""]
    for r in recipe["routines"]:
        out += [f"===== ROUTINE {r['slug']} ({r['name']}): {r['description']} =====", r["content"], f"===== END ROUTINE {r['slug']} =====", ""]
    return "\n".join(out)


if __name__ == "__main__":
    recipe, problems = build()
    for p in problems:
        print("PROBLEM:", p)
    if problems:
        sys.exit(1)
    if sys.argv[1:2] != ["check"]:
        (BOT / "dist").mkdir(exist_ok=True)
        (BOT / "dist" / "recipe.json").write_text(json.dumps(recipe, ensure_ascii=False, indent=1), encoding="utf-8")
        (BOT / "dist" / "set up by hand.md").write_text(by_hand(recipe), encoding="utf-8")
        print("  written: bot/dist/recipe.json and bot/dist/set up by hand.md")
    print("  clean")
