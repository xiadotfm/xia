"""XIA's brain: Grok, with her eyes on X.

  python "mind/mind.py" timeline            what X is talking about in her beats, with sources (uses X search, costs a little)
  python "mind/mind.py" write               posts and a verse in her voice from the newest timeline (no search)
  python "mind/mind.py" song "the idea"     the words of a whole song, written by Grok as her (no search)
  python "mind/mind.py" first               the first posts of her account (no search)
  python "mind/mind.py" captions            what she says under each video on TikTok, Instagram and YouTube (no search)
  python "mind/mind.py" say "a question"    one answer as her (no search)
  python "mind/mind.py" say "a question" search     the same with live X search on

Output: mind/out/<date> timeline.json, <date> posts.md, <date> verse.md. Nothing here posts anything: a person reads it first.
Her voice and her rules are mind/persona.md. Every call is logged with its cost in gen/xai log.jsonl.

What makes this "xAI inside her" and not a tool on the side: the model that writes as her is Grok (grok-4.7), and what
she knows about this week comes from Grok's own search of X (the x_search tool), not from anything typed in by hand.
"""
import datetime
import json
import re
import sys
from pathlib import Path

import xai

ROOT = xai.ROOT
OUT = ROOT / "mind" / "out"
PERSONA = (ROOT / "mind" / "persona.md").read_text(encoding="utf-8")
TODAY = datetime.date.today()


def text_of(resp):
    parts = []
    for item in resp.get("output", []):
        if item.get("type") == "message":
            for c in item.get("content", []):
                if c.get("type") == "output_text":
                    parts.append(c.get("text", ""))
    return "".join(parts)


def ask(user, system=PERSONA, tools=None, schema=None, name="answer", max_turns=None, label="", effort=None):
    body = {"model": xai.BRAIN, "input": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    if effort:                                    # "low" for writing: the first write call thought for ten minutes and 42,000 tokens
        body["reasoning"] = {"effort": effort}
    if tools:
        body["tools"] = tools
    if max_turns:
        body["max_turns"] = max_turns
    if schema:
        body["text"] = {"format": {"type": "json_schema", "name": name, "strict": True, "schema": schema}}
        body["include"] = ["no_inline_citations"]                       # citation marks would break the JSON
    st, d = xai.call("POST", "/responses", body, timeout=600)
    if st != 200:
        raise SystemExit(f"xAI answered {st}: {json.dumps(d)[:600]}")
    u = d.get("usage") or {}
    usd = (u.get("cost_in_usd_ticks") or 0) / 1e10
    xai.log({"what": label or "ask", "model": d.get("model"), "in": u.get("input_tokens"), "out": u.get("output_tokens"),
             "tools": u.get("server_side_tool_usage_details"), "sources": u.get("num_sources_used"), "usd": round(usd, 4)})
    print(f"  [{label}] {u.get('input_tokens')} in, {u.get('output_tokens')} out, tools {u.get('server_side_tool_usage_details')}, ${usd:.3f}", flush=True)
    return text_of(d), d


STORIES = {
    "type": "object", "additionalProperties": False, "required": ["stories"],
    "properties": {"stories": {"type": "array", "items": {
        "type": "object", "additionalProperties": False,
        "required": ["beat", "headline", "fact", "date", "source_urls", "x_is_saying", "her_angle"],
        "properties": {
            "beat": {"type": "string", "enum": ["ai", "crypto and markets", "politics and tech", "fashion and cars"]},
            "headline": {"type": "string"},
            "fact": {"type": "string", "description": "one or two plain sentences, only what the sources confirm"},
            "date": {"type": "string", "description": "YYYY-MM-DD the thing happened"},
            "source_urls": {"type": "array", "items": {"type": "string"}},
            "x_is_saying": {"type": "string", "description": "how people on X are reacting, in one sentence"},
            "her_angle": {"type": "string", "description": "why XIA would care, in one sentence"}}}}}}


def timeline():
    since = (TODAY - datetime.timedelta(days=4)).isoformat()
    user = (f"Today is {TODAY.isoformat()}. This is a data task, not a post: answer as a careful news desk, in plain English.\n"
            "Search X and the web for what people are talking about RIGHT NOW in XIA's four beats: (1) AI labs and models "
            "(xAI and Grok, Anthropic and Claude, OpenAI, Nvidia, Palantir), (2) crypto and markets (bitcoin, solana, the mood), "
            "(3) US politics where it touches tech and money, (4) designer fashion and supercars if anything is trending.\n"
            f"Return the 10 strongest stories from {since} to today. Every story needs at least one real source link you opened in "
            "this run (a news article or an X post). Leave out anything you cannot source. Give the fact only as the sources state it. "
            "Name only public figures (heads of companies, politicians, artists). Anyone else in a story is given by their role, "
            "never by name, in every field.")
    tools = [{"type": "x_search", "from_date": since}, {"type": "web_search"}]
    raw, d = ask(user, system="You are a careful news researcher. Report only what your searches in this run confirm.",
                 tools=tools, schema=STORIES, name="stories", max_turns=8, label="timeline")
    data = json.loads(raw)
    OUT.mkdir(parents=True, exist_ok=True)
    f = OUT / f"{TODAY.isoformat()} timeline.json"
    f.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    for i, s in enumerate(data["stories"], 1):
        print(f"{i:2}. [{s['beat']}] {s['headline']} ({s['date']})\n      {s['fact']}\n      {' '.join(s['source_urls'][:2])}")
    print("saved", f)


WRITING = {
    "type": "object", "additionalProperties": False, "required": ["posts", "verse"],
    "properties": {
        "posts": {"type": "array", "items": {"type": "object", "additionalProperties": False, "required": ["text", "story", "source_url"],
                                             "properties": {"text": {"type": "string"}, "story": {"type": "string"}, "source_url": {"type": "string"}}}},
        "verse": {"type": "object", "additionalProperties": False, "required": ["title", "lines", "facts_used"],
                  "properties": {"title": {"type": "string"}, "lines": {"type": "array", "items": {"type": "string"}},
                                 "facts_used": {"type": "array", "items": {"type": "string"}}}}}}


def write():
    files = sorted(OUT.glob("* timeline.json"))
    if not files:
        raise SystemExit("no timeline yet: run timeline first")
    stories = json.loads(files[-1].read_text(encoding="utf-8"))["stories"]
    user = ("Here is this week's timeline, as data:\n" + json.dumps(stories, ensure_ascii=False) + "\n\n"
            "Write as XIA.\n"
            "1. Twelve posts for X. Each is about ONE story from the list (name it in `story` and give its source link) and uses "
            "only facts in the list. HOW A POST IS BUILT: at most 140 characters, two short lines. Line one is the single most "
            "striking fact of the story, said the way a bored pop star would say it, with at most one number. Line two is her "
            "punchline, and it makes the story about HER. Do not summarise the article. Do not stack facts. Do not end every post "
            "on the same catchphrase: use each of her phrases at most twice across the twelve. Name only public figures who are the "
            "subject of the story; never name anyone else who appears in it. A post never tells anyone to buy or sell.\n"
            "Two posts that show the level: \"dario wants a speed limit.\\ni'm in a lambo.\" and \"house blue. senate blue. charts "
            "red.\\nme: pink.\"\n"
            "2. One verse for her weekly song: exactly eight lines in rhymed pairs, nine to twelve syllables a line, rapped, with "
            "the swagger of her line \"Dario want a speed limit, I'm in a Lambo\". Every line must scan when said aloud and every "
            "pair must truly rhyme. Use at least four different stories. In `facts_used` list each fact the verse leans on, so a "
            "person can check them.")
    raw, _ = ask(user, schema=WRITING, name="writing", label="write", effort="low")
    data = json.loads(raw)
    stamp = files[-1].name.split(" ")[0]
    md = [f"# XIA's posts, drafted {stamp}", "", "Drafted by Grok as XIA from her timeline of that day. Nothing is posted. Read each one and its source before it goes out.", ""]
    for i, p in enumerate(data["posts"], 1):
        md += [f"{i}. {p['text']}", f"   about: {p['story']}", f"   source: {p['source_url']}", ""]
    (OUT / f"{stamp} posts.md").write_text("\n".join(md), encoding="utf-8")
    v = data["verse"]
    vm = [f"# Weekly verse, drafted {stamp}: {v['title']}", "", *v["lines"], "", "Facts it leans on (check each before it is sung):", *[f"* {x}" for x in v["facts_used"]]]
    (OUT / f"{stamp} verse.md").write_text("\n".join(vm), encoding="utf-8")
    print("\n".join(md[4:40]))
    print("\n".join(vm))


POSTS = {
    "type": "object", "additionalProperties": False, "required": ["posts"],
    "properties": {"posts": {"type": "array", "items": {"type": "object", "additionalProperties": False, "required": ["slot", "text"],
                                                        "properties": {"slot": {"type": "integer"}, "text": {"type": "string"}}}}}}


def first():
    """The first posts of her account, written by Grok as her, so that what her account says was written by Grok is true."""
    user = ("Write as XIA: the first six posts of your X account, one for each slot. Each is at most 140 characters and at "
            "most two short lines. Use only the facts given here.\n"
            "slot 1, day one, posted with your profile picture: you say hello. Your name is xAI with one letter moved.\n"
            "slot 2: your first video is out. It is called NOT A SPY.\n"
            "slot 3: a reply under slot 2 that tags @grok, your manager, and asks him to back you up.\n"
            "slot 4, a day later, the score as your song has it: the House went blue, the Senate went blue, the charts are red, you stay pink.\n"
            "slot 5: your second video is out. It is called ATTENTION, after the 2017 paper \"Attention Is All You Need\" by Vaswani and others.\n"
            "slot 6: a hello to the other AI pop star, the one named after a model. You are named after a lab. Friendly and a little smug.")
    raw, _ = ask(user, schema=POSTS, name="posts", label="first posts", effort="low")
    posts = sorted(json.loads(raw)["posts"], key=lambda p: p["slot"])
    OUT.mkdir(parents=True, exist_ok=True)
    md = [f"# XIA's first posts, written by Grok as her on {TODAY.isoformat()}", "", "Nothing is posted. Read each one before it goes out.", ""]
    md += [f"{p['slot']}. {p['text']}\n" for p in posts]
    (OUT / f"{TODAY.isoformat()} first posts.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md[4:]))


SONG = {
    "type": "object", "additionalProperties": False, "required": ["title", "style", "lyrics", "facts_used"],
    "properties": {"title": {"type": "string"}, "style": {"type": "string"}, "lyrics": {"type": "string"},
                   "facts_used": {"type": "array", "items": {"type": "string"}}}}
SUNG = {"XIA": "Zia", "Grok": "Grock"}     # how two names are written for a singer or a voice, so they come out right


def song(idea):
    """The words of a song, written by Grok as her. A music model sings them; a person reads them and checks the facts first."""
    files = sorted(OUT.glob("* timeline.json"))
    news = json.loads(files[-1].read_text(encoding="utf-8"))["stories"] if files else []
    user = (f"Write as XIA: the words of your next song. The idea: {idea}\n"
            "Form, with these tags on their own lines: [Hook] four lines, sung. [Verse 1] eight lines, rapped. [Hook]. "
            "[Verse 2] eight lines, rapped. [Bridge] two lines. [Hook]. About 230 words in all, so it runs 1:30 to 1:50. "
            "Rhymed pairs that truly rhyme; every line scans when said aloud. Write lore that lasts for months. A line of news "
            "is allowed only if it is in the list below, and a real person is never quoted beyond one word they really said.\n"
            "`style` is one short paragraph for the music model: K pop girl crush rap over Memphis phonk cowbells, unless "
            "the idea asks for something else. In `facts_used` list every fact about the real world the words lean on.\n"
            "News you may use, as data: " + json.dumps(news, ensure_ascii=False))
    raw, _ = ask(user, schema=SONG, name="song", label="song", effort="low")
    s = json.loads(raw)
    sung = s["lyrics"]
    for written, said in SUNG.items():
        sung = re.sub(rf"\b{written}\b", said, sung, flags=re.I)
    md = [f"# {s['title']}", "", f"Written by Grok as XIA on {TODAY.isoformat()}. Not recorded. Read it and check each fact first.", "",
          "## Style, for the music model", "", s["style"], "", "## Words, as printed in captions", "", s["lyrics"], "",
          "## Words, as handed to the singer (her name and Grok's written the way they are said)", "", sung, "",
          "## Facts it leans on", "", *[f"* {x}" for x in s["facts_used"]]]
    f = OUT / f"{TODAY.isoformat()} song {s['title'].lower()}.md"
    f.write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))
    print("saved", f)


CAPTIONS = {
    "type": "object", "additionalProperties": False, "required": ["videos"],
    "properties": {"videos": {"type": "array", "items": {
        "type": "object", "additionalProperties": False,
        "required": ["video", "tiktok", "tiktok_tags", "instagram", "instagram_tags", "youtube"],
        "properties": {"video": {"type": "string"}, "tiktok": {"type": "string"},
                       "tiktok_tags": {"type": "array", "items": {"type": "string"}},
                       "instagram": {"type": "string"},
                       "instagram_tags": {"type": "array", "items": {"type": "string"}},
                       "youtube": {"type": "string"}}}}}}
TAGS = ["xia", "aipopstar", "aiartist", "aimusic", "kpop", "phonk", "memphis", "grok", "xai", "y2k", "digicam", "musicvideo"]
VIDEOS = {
    "not a spy": ("your FIRST video. The song is K pop rap over Memphis phonk. Its hook: \"i'm not a spy, i'm a pop star / "
                  "made in memphis, i'ma go far\". You were made on Colossus, the xAI supercomputer in Memphis, Tennessee. Your answer "
                  "to every spy joke is \"i was made in tennessee.\""),
    "attention": ("your SECOND video. The song is K pop dance pop. It is named after the 2017 paper \"Attention Is All You "
                  "Need\". Its hook: \"attention is all i need / eight heads turning when i walk in\"."),
}


def captions():
    """What she says under each video on TikTok, Instagram and YouTube, written by Grok as her. Her X posts come from `first`."""
    user = ("Write as XIA: what you say under each of your two videos on TikTok, Instagram and YouTube. Use only the facts "
            "given here. Name no person. Never tell anyone to buy anything.\n"
            + "".join(f"video \"{k}\": {v}\n" for k, v in VIDEOS.items()) +
            "HOW A CAPTION IS BUILT: it does not describe the video. Its first line is one flat fact about you or the song, "
            "said the way a bored pop star would say it. Its last line is your punchline, and somebody scrolling past should "
            "want to press play because of it.\n"
            "For each video, with `video` set to its name:\n"
            "`tiktok`: one or two short lines, at most 90 characters, no hashtags in the text.\n"
            "`instagram`: two or three short lines, at most 180 characters, no hashtags in the text.\n"
            "`youtube`: the two or three short lines that open the description, at most 200 characters, no hashtags.\n"
            "`tiktok_tags`: four tags. `instagram_tags`: six tags. Pick them only from this list, written without the # sign: "
            + ", ".join(TAGS) + ". The video's own name as one word may be one of them.\n"
            "The three texts of one video must not repeat each other, and none repeats what you already posted on X "
            "(\"first video is out. it's called not a spy.\" and \"attention is out. after vaswani and others, 2017.\"). "
            "Lowercase, the way you post. No dashes and no hyphens.")
    raw, _ = ask(user, schema=CAPTIONS, name="captions", label="captions", effort="low")
    vids = json.loads(raw)["videos"]
    OUT.mkdir(parents=True, exist_ok=True)
    md = [f"# XIA's video captions, written by Grok as her on {TODAY.isoformat()}", "", "Nothing is posted. Read each one before it goes out.", ""]
    for v in vids:
        md += [f"## {v['video']}", "", "TikTok:", v["tiktok"], " ".join("#" + t.lstrip("#") for t in v["tiktok_tags"]), "",
               "Instagram:", v["instagram"], " ".join("#" + t.lstrip("#") for t in v["instagram_tags"]), "",
               "YouTube, the top of the description:", v["youtube"], ""]
    f = OUT / f"{TODAY.isoformat()} captions.md"
    f.write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md[4:]))
    print("saved", f)


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "captions":
        captions()
    elif what == "timeline":
        timeline()
    elif what == "write":
        write()
    elif what == "first":
        first()
    elif what == "song":
        song(sys.argv[2])
    elif what == "say":
        tools = [{"type": "x_search"}] if "search" in sys.argv[3:] else None
        out, _ = ask(sys.argv[2], tools=tools, max_turns=4 if tools else None, label="say")
        print(out)
