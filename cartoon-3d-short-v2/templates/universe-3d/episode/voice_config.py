"""Per-episode narration settings read by voice_rec.py. Edit LINES and BEATS to match the approved script."""

SCRIPT = '__VIDEOS__/docs/voice_script.txt'  # one narration line (one take) per text line
ENV_FILE = '/Volumes/Learning/KevitChannel2DAnimation/cartoon/.env'  # ELEVENLABS_API_KEY; never printed

ENGINE = 'elevenlabs'  # or 'voicestudio' (local app on localhost:3900, free)
VOICESTUDIO = dict(profile='ca2b8a4d', speed=0.875, num_step=32)  # never slow; with this engine start LINES tempo at 1.0

# ElevenLabs. Voices auditioned on the first episode (3 Dec 2026):
#   vvd7MYEujDJnVe4ncdpN  Deekshith, Indian English (picked)
#   cgSgspJ2msm6clMCkdW9  Jessica, bright      JBFqnCBsd6RMkjVDRZzb  George, storyteller
#   Nqq3Kr2AiGtk9G8OYzDp  Victor, house voice
VOICE = 'vvd7MYEujDJnVe4ncdpN'
MODEL = 'eleven_v4'
SETTINGS = dict(stability=0.4, similarity_boost=0.8)
SEED = 777
# candidates for audition.py (name -> voice id)
AUDITION = {'jessica_bright': 'cgSgspJ2msm6clMCkdW9', 'george_storyteller': 'JBFqnCBsd6RMkjVDRZzb',
            'deekshith_indian_english': 'vvd7MYEujDJnVe4ncdpN', 'victor_house': 'Nqq3Kr2AiGtk9G8OYzDp'}
ASR_MODEL = 'small.en'

# one entry per script line: (delivery tags, tempo, silence after the line in seconds)
# Pace is brisk, never slow. Typical: tempo 1.13-1.15, silence .14-.22; the closing line warmer (1.08, 0).
LINES = [
    ('[curious] [speaking fast]', 1.15, .14),
]
# scripted pauses: {line index (0-based): [(words the pause goes before, seconds)]}
BEATS = {}
