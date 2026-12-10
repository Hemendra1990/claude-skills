"""Shared by the history-doc-3d tools. Run them with ~/.cache/retention-short-venv/bin/python."""
import json, os, re, sys

KINDS = {"card", "narration", "dialogue", "breath", "song"}


def project(argv):
    if len(argv) < 2 or argv[1].startswith("-"):
        sys.exit(f"usage: {os.path.basename(argv[0])} <project dir> [options]")
    P = os.path.abspath(argv[1])
    story = json.load(open(os.path.join(P, "docs", "story.json")))
    cfg = json.load(open(os.path.join(P, "docs", "project.json")))
    return P, story, cfg, argv[2:]


def spoken_text(story, scene):
    """What the voice is asked to say: "say" overrides the caption, then the pronunciation table applies."""
    text = scene.get("say") or scene["text"]
    for k, v in story.get("pronounce", {}).items():
        text = text.replace(k, v)
    return text


def voice_of(story, cfg, who):
    v = story["cast"][who].get("voice")
    if isinstance(v, dict):
        return v
    lib = json.load(open(os.path.join(cfg["library"], "voices.json"))).get(story["lang"], {})
    return lib.get(v)


def has_word(text, bad):
    """bad at the start of a word (so ଆଜା matches ଆଜାଙ୍କୁ but not the middle of another word)"""
    return re.search(r"(?:^|[\s\"'“‘(,.!?।-])" + re.escape(bad), text) is not None


def option(args, name, default=None):
    return args[args.index(name) + 1] if name in args else default
