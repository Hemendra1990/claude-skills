"""Voice audition: the same script line in each candidate voice, for the owner to pick.
usage: audition.py [--line 0] [--dry-run]
ElevenLabs only; it spends credits (characters x voices). --dry-run prints that number and calls nothing.
Writes voice/audition/<name>.mp3. Candidates: voice_config.AUDITION. The key is read from ENV_FILE, never printed."""
import os, sys, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import voice_config as C

ap = argparse.ArgumentParser(); ap.add_argument('--line', type=int, default=0); ap.add_argument('--dry-run', action='store_true')
A = ap.parse_args()
line = [l.strip() for l in open(C.SCRIPT) if l.strip()][A.line]
text = f'{C.LINES[min(A.line, len(C.LINES) - 1)][0]} {line}'
print(f'{len(C.AUDITION)} voices x {len(text)} characters = {len(C.AUDITION) * len(text)} characters\n{text}')
if A.dry_run:
    print('voices:', ', '.join(C.AUDITION)); sys.exit(0)
from dotenv import load_dotenv; load_dotenv(C.ENV_FILE)
from elevenlabs import ElevenLabs, VoiceSettings
c = ElevenLabs(api_key=os.environ.get('ELEVENLABS_API_KEY'))
OUT = f'{HERE}/voice/audition'; os.makedirs(OUT, exist_ok=True)
for name, vid in C.AUDITION.items():
    audio = c.text_to_speech.convert(text=text, voice_id=vid, model_id=C.MODEL, output_format='mp3_44100_128', language_code='en',
                                     voice_settings=VoiceSettings(**C.SETTINGS), seed=C.SEED)
    with open(f'{OUT}/{name}.mp3', 'wb') as f:
        for ch in audio: f.write(ch)
    print('wrote', f'{OUT}/{name}.mp3')
