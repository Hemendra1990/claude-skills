#!/usr/bin/env python3
"""Lint a narration script (plain text, or voice.txt with one line per line) against the study's script patterns.
usage: lint_script.py voice.txt          exit code 1 when a HARD rule fails
HARD = held by >= 18/20 reference videos. SOFT = a majority habit (kept only if most reference videos pass): fix unless the story has a reason.
Whether the hook is actually surprising is a judgement call no regex can make: see SKILL.md."""
import re, sys

WPS = 3.7
OPEN_BAD = r"^(how|why|what|when|where|do you|did you|have you|today|welcome|hey|in this|let me|here'?s (how|why)|imagine (if )?a world)\b"
DATE = r"^(in|back in|on|around|during)\s+(the\s+)?(\d{3,4}s?|\w+\s+\d{4}|(eighteen|nineteen|twenty|seventeen|sixteen)[ -]\w+)"
CTA = r"\b(subscribe|like and|hit the bell|follow for|thanks for watching|see you in the next|comment below|let me know)\b"
MORAL = r"\b(the moral|the lesson|so remember|remember,|always remember|that'?s why you should)\b"
PIVOT = r"\b(you see|see,|turns out|here'?s the (thing|trick|catch)|the truth is|in real life|what (he|she|they) (knew|didn'?t know))\b"


def sentences(t):
    return [s.strip() for s in re.findall(r'[^.?!]+[.?!]+["”]?|[^.?!]+$', t) if s.strip()]


def lint(t):
    t = re.sub(r'\s+', ' ', t).strip()
    S = sentences(t)
    W = t.split()
    n = len(W)
    hook, last = S[0], S[-1]
    hw = len(hook.split())
    pos = lambda m: len(t[:m.start()].split()) / n * 100
    R = []

    def rule(kind, ok, msg):
        R.append((kind, ok, msg))

    rule('HARD', re.search(OPEN_BAD, hook, re.I) is None and not hook.rstrip('"').endswith('?'),
         f'hook is a statement of something happening, not a question or "how/why" opener: "{hook[:70]}"')
    rule('HARD', re.search(DATE, hook, re.I) is None, 'hook does not open on a date (0 of 20 reference hooks do)')
    rule('HARD', hw <= 23, f'hook <= 23 words (reference max 23, median 13): {hw}')
    rule('SOFT', hw <= 16, f'hook <= 16 words (about 4.3 s): {hw}')
    rule('HARD', re.search(CTA, t, re.I) is None, 'no call to action anywhere (0 of 20)')
    rule('HARD', re.search(MORAL, last, re.I) is None, 'does not end on a moral')
    piv = [pos(m) for m in re.finditer(PIVOT, t, re.I)]
    rule('SOFT', any(58 <= p <= 92 for p in piv), f'late reveal pivot at 58-92 % of words (found at {[round(p) for p in piv]})')
    q = [pos(m) for m in re.finditer(r'\?', t)]
    rule('SOFT', any(p <= 70 for p in q), f'a question or "Wait, what?" before 70 % (found at {[round(p) for p in q]})')
    secs = n / WPS
    rule('SOFT', 40 <= secs <= 66, f'{n} words = about {secs:.0f} s at {WPS} w/s (best band 56-66 s; 40-55 s is fine only for one-twist stories)')
    return R


if __name__ == '__main__':
    R = lint(open(sys.argv[1], encoding='utf8').read())
    for kind, ok, msg in R:
        print(f"{'ok  ' if ok else 'FAIL'} {kind} {msg}")
    sys.exit(1 if any(k == 'HARD' and not ok for k, ok, _ in R) else 0)
