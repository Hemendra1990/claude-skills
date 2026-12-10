#!/usr/bin/env python3
"""cues.py: the sound cue sheet for Lakshmi and Jagannath, keyed to SCENE ids. Applies amb / music / sfx to story.json through
tools/sp.py (locked) and clears a few shot hits that clash with the design.
sfx entry:  "name@seconds-after-scene-start:dB"   optional "/cap" = cut the clip to `cap` seconds (hard cut at a picture cut).
Shot-keyed times are resolved from web/public/timeline.json with sh(scene, shot_number, offset): if a scene is re-split, edit the shot numbers.
Run: cues.py --dry   (parse, check names against docs/sound.json + gen_list.py, check tails; writes nothing)
     cues.py         (apply: only after Step 2 has generated the clips and register.py has registered them)
Names without a prefix that are in gen_list.py are NEW sounds; `simulia_*` and the older names are library clips."""
import json, os, sys
P = "/Volumes/Learning/KevitChannel2DAnimation/Projects/laxmi-jagannath-untold"
sys.path.insert(0, os.path.join(P, "tools")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sp import edit, scene
import gen_list

TL = json.load(open(os.path.join(P, "web", "public", "timeline.json")))
_scene, _shots = {}, {}
for _s in TL["shots"]:
    _k = _s["id"].rsplit("_", 1)[0]
    a = _scene.setdefault(_k, [_s["t0"], _s["t1"]]); a[0] = min(a[0], _s["t0"]); a[1] = max(a[1], _s["t1"])
    _shots.setdefault(_k, []).append(_s["t0"])
for _k in _shots: _shots[_k].sort()
def start(sid): return _scene[sid][0]
def scene_dur(sid): return _scene[sid][1] - _scene[sid][0]
def sh(sid, k, off=0.0):
    """scene-relative time of `off` seconds into shot k (1-based)"""
    t = _shots[sid]; k = min(k, len(t))
    return round(t[k - 1] - _scene[sid][0] + off, 2)
def e(name, at, g=0.0, cap=None): return f"{name}@{at:.2f}:{g:g}" + (f"/{cap:.2f}" if cap else "")

# bed gains (dB over the mixer's -34 LUFS base): each bed about 13-16 dB under the voice while it speaks. New beds are re-levelled in Step 2.
PD, PN = "puri_dusk:+8", "puri_night:+8.5"
NS, MS, TK, CD = "nila_surf:+7", "milk_sea:+7", "temple_kitchen:+8", "courtyard_dawn:+7.5"
TW, TCR = "temple_wind:+8", "temple_crowd:+8"
RL, RH, WD, FDY, PH, RS = "rain_light:+8", "rain_heavy:+8", "wet_dusk:+8", "forest_day:+7", "palace_hall:+9", "rath_street:+8"
VM, VA, VDU = "winter_dawn:+8", "simulia_village_afternoon:+8", "simulia_village_dusk:+7"

# Spot-effect trim (same method as Simulia): the mixer peak-normalises every clip, so each clip gets an automatic trim from its own
# active-RMS-to-peak ratio, except the loud one-shots below, which are used at their written dB.
NOAUTO = {"simulia_impact_low", "simulia_riser_card", "simulia_heartbeat_thump", "simulia_swell_down", "bell_temple", "wood_creak",
          "thunder_roll", "thunder_crack", "sandstorm_roar", "pots_smash_heap", "pots_smash_muffled", "temple_door_boom", "surf_roll",
          "maids_column", "lakshmi_theme"}
EXTRA = {"simulia_crows": -2, "simulia_dog_far": -1, "simulia_cow_far": -1, "simulia_cow_moo": -1, "simulia_lamp_on": 0, "simulia_glass_clink": -2,
         "conch_blow": -2, "horse_hooves": -1, "light_shimmer": -2, "moth_flutter": -2, "anklets_walk": -1}
INS = -15.0     # inserts (a few seconds of a bed laid over the scene bed): written dB is relative to this
ALLOW = {"simulia_impact_low": 0.0, "thunder_roll": 3.0, "thunder_crack": 1.5, "surf_roll": 1.5, "temple_door_boom": 1.5, "pots_smash_heap": 2.0,
         "conch_blow": 1.5, "bell_temple": 2.0, "sandstorm_roar": 3.0, "pennant_flap": 0.6}

# per-scene design offsets for the calibration (positive = quieter than the 14.5 / 14 LU target)
DESIGN_AMB = {"S108": 3.0, "S501": 1.5, "S502": 1.5, "S503": 2.0, "S608": 2.0, "S900": 2.0, "S901": 2.0}
DESIGN_MUSIC = {"S121": -2.5, "S302": 1.5, "S308": 1.5}
# global and scene trims applied on top of calib.json (design decisions after the first ASR/line-SNR pass)
BED_TRIM, MUSIC_TRIM = -0.5, -1.0
# film-sound-reviewer fixes (explicit asks), then calib2.json (automatic p10 pass, written by calib2.py)
REV_AMB = {"S406": -3.0, "S407": -3.0, "S408": -3.0, "S111": -2.0, "S117": -2.0, "S123": -2.0, "S209": -2.0, "S214": -2.0, "S301": -4.0, "S509": -2.0, "S437": -3.0, "S208": -2.0, "S410": -2.0, "S414": -2.0, "S601": -2.0, "S607": -1.5, "S404": -1.5}
REV_MUSIC = {"S121": -3.0}
CAL2P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "calib2.json")
SFX_SCENE_TRIM = {"S101": -3.0, "S105": -8.0, "S113": -4.0, "S002": -3.0, "S509": -3.0, "S417": -3.0, "S304": -2.0, "S315": -2.0, "S317": -2.0, "S313": -2.0}
CALP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "calib.json")

def M(cue, gain, fade_in=2.0, **kw): return {"cue": cue, "gain": gain, "fade_in": fade_in, **kw}

CUES = {}
def cue(sid, amb=None, music=None, sfx=None, why=""):
    d = {}
    if amb: d["amb"] = amb
    if music: d["music"] = music
    d["sfx"] = sfx or []
    d["why"] = why
    CUES[sid] = d

# ================================================================ HOOK (S001-S004) ======================================================
# S001: shot 1 storm-dark flood (0-3.4), hard cut to gold dusk hill (3.4-6.8). The storm is a sfx pair, not a bed, so it can end ON the cut.
cue("S001", amb="none", music=M("flood_drone", -8, 0.3),
    sfx=[e("ins_storm_flood", 0.0, 7, 3.45), e("thunder_roll", 0.3, -3, 3.0), e("surf_roll", 1.3, -6, 2.0), e("thunder_crack", 2.85, 2, 0.55),
         e("ins_nila_surf", sh("S001", 2, 0.0), 2), e("yama_steps_sand", sh("S001", 2, 0.1), -2, 3.2), e("simulia_cloth_swish", sh("S001", 2, 0.4), -9)],
    why="storm ends on the cut with a chopped thunder crack; calm gold hill surf under Yama's heavy sand footfalls, no sting")
cue("S002", amb=NS, sfx=[e("yama_steps_sand", 0.1, -6, sh("S002", 2) - 0.1), e("sandstorm_roar", sh("S002", 2, 0.4), -12, 3.2),
                         e("lamp_puff_out", sh("S002", 2, 1.7), -6), e("lamp_puff_out", sh("S002", 2, 2.1), -6), e("lamp_puff_out", sh("S002", 2, 2.5), -6)],
    why="Yama walks off (steps fade), sand wall breaks and lamps blow out one by one: first sketch of the storm, held back")
cue("S003", amb=PD, music={"cue": "stop", "fade_out": 0.8},
    sfx=[e("simulia_swell_down", -1.3, -8), e("simulia_impact_low", 0.0, -3), e("bell_temple", 0.5, -17), e("simulia_cloth_swish", 0.3, -11), e("paste_dab", 0.05, -12)],
    why="hook turn: swell and one low impact, then music stops; veranda dusk with a far temple bell")
cue("S004", amb=PD, music=M("simulia_tanpura_warm", -10, 2.0),
    sfx=[e("grain_pour", 0.9, -8, 1.2), e("simulia_cloth_swish", 2.0, -14), e("palm_leaf_turn", sh("S004", 2, 0.2), -9), e("simulia_newspaper_tap", sh("S004", 2, 0.5), -10),
         e("simulia_newspaper_tap", sh("S004", 2, 0.85), -10), e("simulia_cloth_rustle", sh("S004", 2, 1.5), -12)],
    why="paddy into the mana, Aja taps the old book twice, Mili scoots; tanpura under the frame")

# ================================================================ PART 1 (hill) ========================================================
cue("S101", amb="nila_surf_hp70:+7", sfx=[e("simulia_crows", 0.0, -11, 1.5), e("veena_theme_a", 0.2, -4, scene_dur("S101") - 0.2), e("light_shimmer", sh("S101", 2, 0.8), -10)],
    why="gold hill, surf; Lakshmi's veena is diegetic (plays under the scene, the narrator carries her words); splash hit stays")
cue("S105", amb=NS, music=M("simulia_dread_heartbeat", -10.5, 1.5),
    sfx=[e("veena_lull", 0.0, -9, sh("S105", 3) + 0.1), e("yama_steps_sand", 0.15, -1, sh("S105", 2) - 0.1), e("yama_sigh", sh("S105", 2, 0.6), -6, 1.6),
         e("staff_lay", sh("S105", 3, 0.25), -6), e("yama_prostrate", sh("S105", 3, 0.7), -2)],
    why="Yama climbs (heavy sand steps), long low sigh, lays staff and prostrates; the lute falls quiet when he kneels; drum_war_deep hit cleared")
cue("S106", amb=NS, sfx=[e("veena_damp", sh("S106", 2, 0.15), -6), e("simulia_cloth_rustle", sh("S106", 2, 1.2), -13)],
    why="her palm on the strings; she rises")
cue("S108", amb="nila_surf:+4", music=M("lakshmi_theme_solo", -9, 1.5),
    sfx=[e("simulia_steps_slow_yard", 0.2, -12, 1.8), e("simulia_cloth_swish", 0.9, -14), e("simulia_cloth_rustle", sh("S108", 2, 0.4), -14)],
    why="the sea wind drops: bed 3 dB down, dread music gives way to bare veena (first hint of the theme)")
cue("S109", amb=NS, sfx=[e("simulia_cloth_rustle", sh("S109", 2, 0.3), -14)], why="cotton puff hit stays")
cue("S110", amb=NS, music=M("lakshmi_theme", -9, 1.2), sfx=[e("yama_prostrate", 1.8, -5)],
    why="the thumbnail picture earned: THE THEME enters (warm veena + pad); bell_temple hit cleared (no temple yet)")
cue("S111", amb=PD, sfx=[e("simulia_cloth_swish", 0.4, -12)], why="Mili tugs Aja's hem; theme continues under the frame")
cue("S112", amb=PD, sfx=[e("simulia_cloth_swish", 2.3, -14)], why="Aja's circle in the air")
cue("S113", amb=NS, sfx=[e("simulia_cloth_rustle", 1.0, -14), e("ins_storm_flood", sh("S113", 2, 0.0), 0, sh("S113", 2) and scene_dur("S113") - sh("S113", 2) + 0.2),
                         e("thunder_roll", sh("S113", 2, 0.6), -9, 4.0), e("surf_roll", sh("S113", 2, 3.6), -9, 1.8)],
    why="shot 2 is Lakshmi's memory of the flood: storm insert, soft thunder, a wave rears")
cue("S115", amb=PD, sfx=[e("palm_leaf_turn", 0.3, -12), e("simulia_newspaper_tap", 1.4, -10), e("simulia_newspaper_tap", 1.8, -10)], why="Aja taps the line twice")
cue("S116", amb=NS, sfx=[e("yama_steps_sand", 0.9, -5, 4.2), e("simulia_cloth_rustle", 0.2, -14)], why="Yama walks away unhurried, steps fade as he shrinks")
cue("S117", amb=PD, sfx=[e("simulia_cloth_rustle", 1.4, -12)], why="hand rests on the knot of the tied bundle")
cue("S118", amb=PD, sfx=[e("simulia_file_thud", 0.4, -9), e("simulia_cloth_swish", 0.9, -14)], why="Mili's stamp on the veranda floor")
cue("S119", amb=PD, sfx=[e("simulia_newspaper_tap", 0.6, -10), e("simulia_page_turn", sh("S119", 2, 0.4), -6), e("simulia_page_turn2", sh("S119", 2, 0.9), -9),
                         e("simulia_cloth_rustle", sh("S119", 2, 2.4), -12)], why="Aja pats the book, then opens a later page")
# S121: the biggest sound so far; shots 1-5. Bed is a sfx insert so it can drop to nothing for the clean heap (shot 5).
s5 = sh("S121", 5)
cue("S121", amb="none", music=M("sand_swell", -7, 1.5, fade_out=1.0),
    sfx=[e("ins_nila_surf", 0.0, 2, sh("S121", 2) + 0.6), e("yama_steps_sand", 0.3, -8, 3.0), e("wind_howl", sh("S121", 2, 0.3), -9, 4.0),
         e("crowd_gasp", sh("S121", 3, 0.5), -9), e("sandstorm_roar", sh("S121", 3, -0.4), 3, s5 - sh("S121", 3) + 0.4 + 2.5),
         e("lamp_puff_out", sh("S121", 3, 0.3), -5), e("lamp_puff_out", sh("S121", 3, 0.6), -5), e("lamp_puff_out", sh("S121", 3, 0.9), -5),
         e("copper_ring", sh("S121", 3, 1.0), -9), e("copper_ring", sh("S121", 3, 1.6), -12),
         e("lamp_gutter", s5 + 2.2, -9, 1.0)],
    why="wind builds, gust hits, 'banyan roars' (sandstorm_roar peaks in shot 4); in shot 5 everything drops to a hush on the clean heap. conch hit stays")
cue("S122", amb=PD, music=M("simulia_tanpura_warm", -10, 2.5, at=0.4),
    sfx=[e("grain_pour", 0.8, -8, 1.4), e("grain_pour", 2.3, -13, 1.0)], why="after the silence: paddy runs through Mili's fingers like sand")
cue("S123", amb=PD, sfx=[e("bell_temple", 0.5, -19), e("simulia_cloth_swish", 4.6, -14)], why="far spire, far bell")

# ================================================================ PART 2 (copper plate, c.1230) ==========================================
cue("S200", amb=MS, music=M("stone_epigraphy", -8, 1.0),
    sfx=[e("simulia_riser_card", -1.6, -7), e("simulia_impact_low", 0.05, -4), e("surf_roll", 0.5, -8, 2.2), e("simulia_cloth_rustle", 1.4, -12)],
    why="card sting; milk-white wave soaks his hem; calm milk sea bed")
cue("S202", amb=VA, sfx=[e("copper_tap_hammer", 0.0, -5, 1.1), e("horse_hooves", 2.0, -18, 1.2)],
    why="hammer taps and stops mid-air; the courier's horse shifts at the edge; stone_chisel hit cleared (it was a stone stand-in)")
cue("S203", amb="simulia_village_afternoon_sh:+8", sfx=[e("simulia_cloth_rustle", 0.8, -14), e("simulia_newspaper_tap", sh("S203", 2, 0.1), -7)], why="master raps the palm-leaf draft")
cue("S204", amb=VA, sfx=[e("copper_tap_hammer", 0.2, -12, 5.6), e("simulia_file_thud", 4.0, -13)], why="master cuts under the apprentice's reading; forehead slap")
cue("S205", amb="milk_sea:+5", sfx=[e("simulia_cloth_rustle", 1.5, -14), e("stone_chisel", sh("S205", 2, 0.1), -12, 3.5), e("wood_creak", sh("S205", 2, 0.4), -12, 2.8),
                                    e("simulia_crowd_short", sh("S205", 2, 0.2), -13)],
    why="shot 1 milk sea, shot 2 temple site near the sea (builders, rope strain, stone); elephant_trumpet hit stays")
cue("S206", amb=PD, sfx=[e("grain_pour", 0.2, -10, 1.2), e("simulia_cloth_rustle", 1.2, -14)], why="Mili laughs; Aja pours paddy")
cue("S207", amb=VA, sfx=[e("simulia_hand_fan", 0.4, -16, 0.9), e("simulia_newspaper_tap", 1.2, -10)], why="master blows copper dust, takes the draft")
cue("S208", amb=VDU, sfx=[e("copper_tap_hammer", 0.0, -8, 0.8), e("tool_set_down", 1.15, -7), e("simulia_cloth_rustle", 1.9, -12)], why="last stroke, tools down, hands wiped; sun at the treetops")
cue("S209", amb=VDU, sfx=[e("copper_ring", 1.2, -4), e("simulia_cloth_rustle", 2.4, -10), e("finger_snap", 3.7, -8), e("finger_snap", 4.05, -8)],
    why="knuckle rap rings the copper (can_clank hit cleared: tin was wrong); courier snaps twice")
cue("S210", amb=VDU, music={"cue": "stop", "fade_out": 1.0},
    sfx=[e("plate_slide", 0.2, -6), e("ring_click", 1.9, -4), e("simulia_cloth_rustle", 2.5, -12), e("horse_hooves", 3.3, -8, 2.4),
         e("ins_milk_sea", sh("S210", 2, 0.0), 2), e("anklets_walk", sh("S210", 2, 0.25), -8, 1.4), e("surf_roll", sh("S210", 2, 0.7), -9, 2.0),
         e("simulia_cloth_rustle", sh("S210", 2, 2.2), -12)],
    why="threading the ring, courier rides off at sunset; shot 2 returns to the milk sea as she steps onto the stair. plate_flip and horse hits cleared and re-cued")
CUES["S210"]["music"] = M("lakshmi_theme", -9, 1.5, at=sh("S210", 2, 0.1))
cue("S214", amb=PD, sfx=[e("clay_pot_set", 0.3, -8), e("simulia_newspaper_tap", 1.8, -8), e("bell_temple", 3.0, -18), e("conch_blow", 3.6, -21)],
    why="lamp-lighting hour: pot set down, leaf cover tapped; far bell and conch at dusk")
cue("S215", amb=PD, sfx=[e("simulia_cloth_swish", 0.5, -14), e("simulia_lamp_on", 2.7, -9)], why="match hit stays; the evening lamp catches")

# ================================================================ PART 3 (kitchen, courtyard, fever) ===================================
cue("S300", amb=TK, music=M("kirtan_theme", -9, 1.2),
    sfx=[e("simulia_riser_card", -1.6, -7), e("simulia_impact_low", 0.05, -4), e("clay_pots_clatter", 0.3, -10, 2.4), e("steam_hiss_lid", 1.2, -12, 1.5)],
    why="card sting; the big kitchen: fires (hit stays), pots on poles, steam")
cue("S301", amb=TK, sfx=[e("steam_hiss_lid", 0.8, -6, 2.0), e("clay_pots_clatter", 1.6, -8, 2.5), e("wood_drop", 3.0, -9), e("simulia_steps_run_dirt", 2.6, -12, 1.6),
                         e("ladle_clay_stir", sh("S301", 2, 0.5), -6, 3.4)], why="lid steam, pole of pots, boy's firewood, the old cook's ladle")
cue("S302", amb=CD, music=M("puri_dawn", -12, 3.0),
    sfx=[e("simulia_steps_group", 0.3, -8, 4.8), e("pigeons_lift", 2.2, -10, 1.5), e("bell_temple", 1.0, -19), e("simulia_cloth_rustle", sh("S302", 2, 0.9), -12),
         e("clay_pots_clatter", sh("S302", 2, 1.4), -13, 1.2)],
    why="blue dawn; procession steps, pigeons hop aside, far bell. Quiet dawn bed (music soft, not stopped: 10 s without music felt long)")
cue("S303", amb=CD, sfx=[e("simulia_cloth_rustle", 1.5, -16)], why="king murmurs: bed only")
cue("S304", amb=CD, music=M("lakshmi_theme", -9, 1.0),
    sfx=[e("light_shimmer", 0.3, -9), e("simulia_water_bucket", 1.0, -10, 1.6), e("anklets_walk", sh("S304", 2, 0.1), -6, 2.9),
         e("simulia_cloth_rustle", sh("S304", 3, 0.7), -8), e("simulia_file_thud", sh("S304", 3, 0.5), -12), e("simulia_cloth_rustle", sh("S304", 3, 1.3), -10)],
    why="the gold doorway: her anklets and ladle (THE THEME as she first appears among us); drop on stone is the existing glass_clink hit")
cue("S305", amb=TK, sfx=[e("fire_whoosh", sh("S305", 2, 0.2), -6, 2.5), e("simulia_cloth_rustle", 1.5, -14), e("ladle_clay_stir", 2.6, -10, 3.4)], why="she blows the embers and every fire leaps; fire_crackle hit stays")
cue("S306", amb=PD, sfx=[e("simulia_cloth_swish", 0.8, -14), e("moth_flutter", 1.0, -17, 2.2)], why="lamp now lit, a moth at it")
cue("S307", amb=PD, sfx=[e("simulia_cloth_swish", sh("S307", 2, 0.3), -12)], why="Aja pushes the imaginary plate away")
cue("S308", amb=CD, music=M("puri_dawn", -12, 2.0),
    sfx=[e("simulia_steps_group", 0.2, -8, 3.3), e("pigeons_lift", 2.8, -9, 1.5), e("simulia_steps_slow_yard", sh("S308", 2, 0.15), -10, 3.4)],
    why="sea-shore blue dawn: household in single file, pigeons lift, slow circuit; bell_temple hit stays")
cue("S309", amb=CD, sfx=[e("steam_hiss_lid", 0.5, -13, 1.5)], why="attendant lifts the lid")
cue("S310", amb=CD, sfx=[e("simulia_cloth_swish", 1.8, -10), e("simulia_cloth_rustle", 3.0, -14)], why="shawl drawn in, leaf lowered")
cue("S311", amb=CD, sfx=[e("simulia_cloth_rustle", 0.4, -14)], why="wife whispers")
cue("S312", amb=CD, sfx=[e("simulia_cloth_swish", 1.0, -12), e("clay_pot_set", 3.2, -8)], why="the covered pot set on the step")
cue("S313", amb=PN, music=M("simulia_ward_drone", -9, 1.5),
    sfx=[e("clay_pot_set", 1.0, -12), e("clay_pot_set", 2.0, -12), e("clay_pot_set", 3.0, -12), e("simulia_crows", 2.2, -15, 1.2),
         e("simulia_groan", sh("S313", 2, 1.0), -10), e("simulia_breath_heavy", sh("S313", 2, 2.0), -12, 1.8)],
    why="three pots set down as the light swings; then a fever night (one lamp, crickets, groans)")
cue("S314", amb=PN, sfx=[e("simulia_breath_heavy", 0.0, -8, 2.8), e("simulia_cloth_rustle", 1.5, -14)], why="son's groan hit stays; palm on his forehead")
cue("S315", amb=PN, sfx=[e("simulia_breath_heavy", 0.3, -12, 4.0), e("simulia_groan", 2.2, -14), e("simulia_cloth_rustle", sh("S315", 2, 0.5), -10),
                         e("simulia_sigh", sh("S315", 2, 1.5), -12), e("moth_flutter", sh("S315", 2, 3.2), -19, 2.0)], why="three sick faces; he drags round to pray; a moth on a lid")
cue("S316", amb=PN, sfx=[e("simulia_cloth_rustle", 2.8, -12)], why="forehead to hands")
s2_, s3_, s4_, s5_ = sh("S317", 2), sh("S317", 3), sh("S317", 4), sh("S317", 5)
cue("S317", amb="fire_roar:+1", music=M("vision_pad", -9, 1.5, at=s2_ - 0.1),
    sfx=[e("ins_puri_night", 0.0, 0, s2_ + 0.2), e("lamp_gutter", 0.6, -6, 1.6), e("simulia_gasp", s3_ + 1.4, -10), e("light_shimmer", s4_ + 0.6, -8),
         e("grain_pour", s4_ + 1.2, -8, 1.2), e("ins_courtyard_dawn", s5_, 3, scene_dur("S317") - s5_ + 0.2), e("simulia_steps_run_dirt", s5_ + 1.4, -6, scene_dur("S317") - s5_ - 1.2)],
    why="the lamp dies; black-and-red vision on a low fire roar + deep pad; grains land; real dawn returns and he runs")
cue("S319", amb=CD, music=M("puri_dawn", -9, 2.0), sfx=[e("simulia_cloth_rustle", 0.6, -12), e("simulia_paper_rustle", 0.4, -10, 1.4)], why="recovery at dawn: leaf of dry rice prasad")
cue("S320", amb=CD, sfx=[e("simulia_cloth_rustle", 0.5, -14), e("simulia_cloth_rustle", 1.9, -12)], why="she flexes her wrists; he tests his knees")
cue("S321", amb=CD, sfx=[e("simulia_paper_rustle", 0.8, -10), e("simulia_cloth_swish", 2.9, -14)], why="empty leaf held out; rice heaped; saree end to the eyes")
cue("S322", amb=TCR, sfx=[e("simulia_paper_rustle", 0.6, -12, 1.4), e("ladle_clay_stir", 0.5, -10, 1.8), e("eating_leaf", 1.5, -12, 2.8), e("simulia_crowd_murmur", sh("S322", 2, 0.0), -11, 4.2),
                          e("eating_leaf", sh("S322", 2, 0.5), -13, 3.5), e("simulia_paper_rustle", sh("S322", 3, 2.0), -10)],
    why="all eat together: porch, then rows in the forecourt; dog_far hit stays")
cue("S324", amb=PN, sfx=[e("simulia_cloth_swish", 0.4, -14), e("bell_temple", 1.0, -20), e("moth_flutter", 2.0, -19, 2.0)], why="night: lamp and tulsi lamp; far bell")
cue("S325", amb=PN, sfx=[e("simulia_cloth_rustle", sh("S325", 2, 0.4), -14)], why="Mili tries to push his fists together")
cue("S326", amb=PN, sfx=[e("simulia_cloth_rustle", 0.4, -10), e("simulia_cloth_swish", 1.5, -12)], why="red book lifted out of reach")
cue("S327", amb=PN, sfx=[e("simulia_page_turn2", 2.0, -6)], why="Aja opens the red book")

# ================================================================ PART 4 (the poem) ====================================================
cue("S400", amb=VM, music=M("kirtan_theme", -9, 1.2),
    sfx=[e("simulia_riser_card", -1.6, -7), e("simulia_impact_low", 0.05, -4), e("broom_sweep", 0.2, -12, 2.4)], why="card sting; cow-dung wash in wide arcs; rooster hit stays")
cue("S402", amb=VM, sfx=[e("paste_dab", 1.4, -12), e("simulia_steps_slow_yard", sh("S402", 2, -0.7), -12, 2.0), e("light_shimmer", sh("S402", 2, 0.1), -8)],
    why="last petal; the old woman walks the painted footprints barefoot; gold light on the lotus; lamp_ping hit stays")
cue("S403", amb=VM, sfx=[e("simulia_cloth_rustle", 2.0, -14), e("light_shimmer", 0.0, -16, 2.0), e("simulia_cloth_swish", sh("S403", 2, 2.1), -14)], why="Shriya counts wishes, then bows her head")
cue("S404", amb=VM, sfx=[e("simulia_glass_clink", 1.0, -10), e("baby_laugh", 1.1, -12), e("simulia_cow_far", 1.6, -14), e("light_shimmer", 2.3, -14, 0.9)],
    why="gifts fill the yard: cows (hit stays), bangle, baby; the old woman vanishes in the mist")
cue("S405", amb=VM, sfx=[e("child_clap", 1.8, -11), e("simulia_cloth_rustle", 0.6, -14), e("ins_puri_night", sh("S405", 2, 0.0), 2, 3.7), e("simulia_cloth_rustle", sh("S405", 2, 1.4), -13)],
    why="poet's ring of villagers (mridanga hit stays); shot 2 is tonight, veranda crickets under the page turn")
cue("S406", amb=FDY, music=M("simulia_tense_pulse", -9.5, 0.8),
    sfx=[e("horse_whinny", 1.6, -8), e("horse_hooves", sh("S406", 2, 0.2), -10, 3.0), e("wood_creak", sh("S406", 2, 1.5), -17, 1.0)],
    why="forest road in hard sun; Balabhadra's horse rears (hooves hit stays)")
cue("S407", amb=FDY, sfx=[e("simulia_cloth_rustle", 0.3, -12), e("horse_hooves", 0.4, -17, 1.5), e("simulia_steps_walk_dirt", 1.2, -10, 1.8),
                          e("simulia_slippers", sh("S407", 2, 0.9), -8, 1.2), e("simulia_cloth_swish", sh("S407", 2, 1.8), -12)], why="dismount under the banyan; the sandal tapped twice")
cue("S408", amb=FDY, music={"cue": "stop", "fade_out": 1.0}, sfx=[e("wood_creak", 3.2, -18, 1.0)], why="sandals alone in the dust; riders leave (hooves hit stays); music stops, sadly")
cue("S409", amb=PN, music=M("simulia_tanpura_warm", -11, 2.0), sfx=[e("simulia_cloth_swish", 0.4, -12)], why="Mili's huff")
cue("S410", amb=PN, sfx=[e("simulia_page_turn", 2.0, -8), e("simulia_steps_walk_dirt", 3.0, -14, 1.0), e("simulia_cloth_rustle", 3.4, -12)], why="Aja beckons; Mili comes back to the bench")
s2_, s3_, s4_ = sh("S411", 2), sh("S411", 3), sh("S411", 4)
cue("S411", amb=TW, music=M("simulia_dread_heartbeat", -11, 2.0),
    sfx=[e("anklets_walk", 0.3, -9, 1.5), e("simulia_cloth_swish", 1.8, -10), e("crowd_gasp", 2.3, -15), e("cowrie_clack", s2_ + 0.4, -8), e("simulia_cloth_rustle", s2_ + 2.0, -12),
         e("simulia_cloth_swish", s3_ + 0.7, -12), e("simulia_file_thud", s4_ + 1.5, -6)],
    why="white noon at the Lion Gate: her anklets on the step, his arm across, the cowries, the hard slap on the wall; chilika_waves hit stays")
cue("S412", amb=PN, sfx=[e("simulia_cloth_swish", 2.5, -12)], why="Mili's hand over her mouth")
cue("S413", amb="temple_wind:+5", music=M("lakshmi_theme_solo", -9, 1.5),
    sfx=[e("ins_village_afternoon", sh("S413", 2, 0.0), 2, sh("S413", 4) - sh("S413", 2) + 0.0 + (scene_dur("S413") - sh("S413", 4))), e("simulia_cow_moo", sh("S413", 2, 0.8), -12),
         e("ladle_clay_stir", sh("S413", 2, 0.4), -14, 2.2), e("simulia_paper_rustle", sh("S413", 3, 0.4), -12), e("simulia_paper_rustle", sh("S413", 4, 0.4), -14)],
    why="the four memories she counts: warm afternoon insert, calf, shared bowl, leaf plate, hunter's fruit; cow_far hit stays")
cue("S414", amb=PN, sfx=[e("simulia_newspaper_tap", 1.5, -8), e("simulia_page_turn", 2.0, -8)], why="fist bump; three pages at once")
cue("S415", amb=TW, music=M("simulia_tense_pulse", -9.5, 0.4), sfx=[e("jewellery_drop", 0.3, -5)], why="she drops necklace, bangles and anklets in a heap; the last bangle rings (glass_clink hit stays)")
cue("S416", amb=TW, music=M("lakshmi_theme_solo", -9, 1.5),
    sfx=[e("simulia_steps_group", 0.5, -10, 4.4), e("leaf_scratch", 2.0, -14)],
    why="she leaves bare of gold: NO anklets in her footfalls, only the maids' bare feet; hot wind rolls a leaf. Veena solo, sad")
s2_, s3_ = sh("S417", 2), sh("S417", 3)
cue("S417", amb=PH, music=M("simulia_tense_pulse", -9.5, 1.0),
    sfx=[e("stone_chisel", 0.3, -13, 1.5), e("simulia_file_thud", 1.5, -9), e("light_shimmer", 1.9, -8, 2.0),
         e("snore_deep", s2_ + 0.3, -10, 2.8), e("pots_smash_muffled", s2_ + 0.4, -6, 3.0), e("simulia_pouch_crinkle", s2_ + 2.3, -13, 1.2),
         e("ins_lane_noon", s3_, 1, scene_dur("S417") - s3_ + 0.2), e("hut_door_shut", s3_ + 1.35, -6), e("simulia_steps_walk_dirt", s3_ + 2.2, -10, 1.2)],
    why="three-place montage. The spirits smash the pots 'without a sound' in the picture: heard as a dream (muffled, behind the brothers' snore). door_slam (ambulance) hit cleared")
cue("S424", amb=PH, music=M("simulia_steady_pulse", -9, 0.8), sfx=[e("simulia_cloth_rustle", 0.6, -14)], why="maid at the palace gate")
cue("S425", amb=PH, sfx=[e("pots_smash_heap", sh("S425", 2, 0.75), 1), e("simulia_cloth_swish", sh("S425", 2, 0.2), -10)],
    why="cold pots; his stick; pots burst one after another with cold water on the gold floor (impact_low hit cleared)")
cue("S426", amb=PH, music={"cue": "stop", "fade_out": 1.0},
    sfx=[e("simulia_steps_walk_dirt", 0.2, -8, 1.6), e("simulia_cloth_rustle", 1.7, -10), e("simulia_steps_run_dirt", 1.9, -10, 1.0), e("simulia_steps_group", 2.4, -12, 0.8)],
    why="he walks over the shards to the hall and sits; Jagannath scrambles; maids run. Music stops (comic quiet)")
cue("S427", amb=PN, sfx=[e("simulia_cloth_rustle", 1.0, -14)], why="Mili bounces on her knees")
cue("S428", amb=PH, music=M("lakshmi_theme", -9, 1.5),
    sfx=[e("anklets_walk", 1.5, -9, 1.6), e("simulia_cloth_swish", 2.8, -10), e("simulia_steps_slow_yard", sh("S428", 2, 0.2), -12, 1.4)],
    why="she serves in secret: THE THEME returns, her anklets and saree")
cue("S429", amb=PH, sfx=[e("simulia_file_thud", 1.3, -12), e("plate_set", 2.0, -8), e("eating_leaf", 2.6, -12, 1.2)], why="plate set before Balabhadra; he eats at once")
cue("S430", amb=PH, sfx=[e("eating_leaf", 0.2, -8, sh("S430", 2) - 0.2), e("plate_set", sh("S430", 2, 0.15), -8)], why="the feast; the poda pitha set down")
cue("S431", amb=PH, music=M("legacy_theme", -8, 1.5), sfx=[e("simulia_cloth_swish", 1.8, -10), e("simulia_cloth_rustle", sh("S431", 2, 0.6), -14)],
    why="the terms: a water pot, his feet washed (water_bucket hit stays); the music turns grave")
cue("S434", amb=TCR, sfx=[e("eating_leaf", 0.5, -12, 3.3), e("simulia_steps_walk_dirt", 2.0, -12, 2.0), e("simulia_cloth_rustle", sh("S434", 2, 0.8), -12), e("simulia_cloth_rustle", sh("S434", 2, 1.5), -12)],
    why="rows eat together; the water boy walks on; both wipe hands on their heads; bell hit stays")
cue("S435", amb=PN, sfx=[e("simulia_cloth_swish", 1.6, -12)], why="Mili's palm on her head")
cue("S436", amb=PN, sfx=[e("simulia_newspaper_tap", 1.4, -10), e("simulia_cloth_rustle", 3.4, -14)], why="Aja taps the closed book")
cue("S437", amb=CD, sfx=[e("simulia_paper_rustle", 1.0, -12, 1.4), e("eating_leaf", 1.6, -14, 2.0), e("ins_palace_hall", sh("S437", 2, 0.0), 0, scene_dur("S437") - sh("S437", 2) + 0.2),
                         e("eating_leaf", sh("S437", 2, 0.8), -12, 2.8)], why="the two books side by side: dawn porch, then the gold hall")
cue("S440", amb=PN, music={"cue": "stop", "fade_out": 1.5}, sfx=[e("simulia_cloth_rustle", 0.8, -14), e("moth_flutter", 3.0, -19, 2.0), e("simulia_cloth_swish", sh("S440", 3, 0.7), -10)],
    why="the hook's payoff is spoken bare: music stops, only lamp-light veranda; Mili's head jerks up")

# ================================================================ PART 5 (the four, the street) ========================================
cue("S500", amb=RL, music=M("legacy_theme", -9, 1.0),
    sfx=[e("simulia_riser_card", -1.6, -7), e("simulia_impact_low", 0.05, -4), e("pennant_flap", 0.2, -12, 2.6), e("simulia_steps_slow_yard", 0.6, -13, 2.0), e("ladle_clay_stir", 1.0, -17, 1.6)],
    why="card sting over a monsoon-grey ground; the canopy bellies; conch hit stays")
cue("S501", amb="rain_light:+5", sfx=[e("light_shimmer", 0.8, -12), e("brush_wood", 2.4, -8, 1.2), e("brush_wood", sh("S501", 2, 0.2), -6, 4.1), e("brush_wood", sh("S501", 3, 0.2), -6, 3.6),
                                      e("simulia_steps_slow_yard", sh("S501", 3, 2.4), -14, 1.0)],
    why="a quiet awed hush: shaft of light, brushes laying cloud-blue and conch-white, then saffron")
cue("S502", amb="rain_light:+5", sfx=[e("simulia_cloth_rustle", 2.4, -14)], why="painter asks under his breath")
cue("S503", amb="rain_light:+4", music=M("lakshmi_theme_solo", -9, 0.8, at=0.2), sfx=[e("brush_drop", 1.2, -8), e("simulia_cloth_rustle", 2.0, -12)],
    why="the saffron figure glows: THE THEME on bare veena alone (replaces the story's 'stop'); conch hit stays; the king stands like a post")
cue("S504", amb=PN, sfx=[e("simulia_cloth_rustle", 0.6, -14)], why="Mili clutches her head")
cue("S505", amb=PN, sfx=[e("simulia_newspaper_tap", 1.4, -10)], why="Aja taps the chapter")
cue("S507", amb="rain_light:+4", sfx=[e("simulia_cloth_rustle", 0.8, -14), e("bell_temple", 1.5, -19), e("light_shimmer", sh("S507", 2, 0.3), -12),
                                     e("ins_puri_night", sh("S507", 3, 0.0), 2, scene_dur("S507") - sh("S507", 3) + 0.2), e("simulia_newspaper_tap", sh("S507", 3, 1.6), -10)],
    why="two pilgrims at the shrine door in night drizzle; shot 3 is the veranda again (crickets, lamp lowered to the print)")
cue("S508", amb=WD, music=M("lakshmi_theme", -9, 1.5),
    sfx=[e("wet_steps", 0.3, -8, 3.6), e("simulia_clay_lamps", sh("S508", 2, 0.4), -10, 1.8), e("wet_steps", sh("S508", 2, 1.7), -12, 1.5)],
    why="dusk after rain: wet paving, lamp carried to Gaja-Lakshmi's shrine; her own shrine, THE THEME warm; bell hit stays")
cue("S509", amb=PN, sfx=[e("simulia_door_creak", 0.3, -10, 2.5), e("simulia_cloth_swish", 2.2, -12), e("plate_set", sh("S509", 2, 0.5), -8), e("simulia_steps_slow_yard", sh("S509", 2, 1.7), -14, 2.0)],
    why="the custom at the doorway: door, saree end, brass plate on the threshold, he turns away")
cue("S510", amb=PN, sfx=[e("simulia_file_thud", 0.5, -9), e("simulia_file_thud", 0.9, -9), e("simulia_cloth_rustle", 2.4, -14)], why="Mili slaps the red book twice")
cue("S511", amb=RS, music=M("march_theme", -9, 2.0, start=5.0),
    sfx=[e("pennant_flap", 0.3, -11, 2.8), e("conch_blow", 1.2, -16), e("bell_temple", 2.0, -19), e("palanquin_steps", sh("S511", 2, 0.1), -6, 3.6),
         e("simulia_cloth_swish", sh("S511", 2, 1.3), -14), e("maids_column", sh("S511", 3, 0.0), -8, scene_dur("S511") - sh("S511", 3) + 0.3)],
    why="far crowd that does not shout (crowd_cheer hit cleared); four bearers in step, then hundreds of maids with pitchers")
cue("S516", amb="rain_heavy_sh:+8", music={"cue": "stop", "fade_out": 1.0},
    sfx=[e("thunder_roll", 0.1, -12, 3.0), e("simulia_steps_group", 0.3, -10, 2.0), e("simulia_cloth_rustle", 0.8, -14), e("temple_door_boom", 1.8, -3)],
    why="heavy rain; the temple doors boom shut (ambulance door_slam hit cleared); music stops")
cue("S517", amb=RH, sfx=[e("simulia_cloth_rustle", 1.0, -16), e("giggle_maid", 1.2, -10), e("knock_polite", 2.2, -6)], why="the maid peeps and giggles; a servitor knocks politely; nothing opens")
cue("S518", amb=PN, music=M("simulia_tanpura_warm", -10, 2.5), sfx=[e("simulia_file_thud", 1.2, -14), e("simulia_newspaper_tap", 1.9, -10)], why="back on the veranda; Aja pats the two books")

# ================================================================ CLOSE (S6xx, cards) ===================================================
cue("S601", amb=PN, sfx=[e("moth_flutter", 0.0, -19, 2.0), e("simulia_paper_rustle", 1.5, -8, 1.4)], why="leaf cover untied")
cue("S602", amb=PN, sfx=[e("grain_pour", 1.0, -13, 0.6), e("grain_pour", 2.4, -13, 0.6), e("grain_pour", sh("S602", 2, 0.8), -13, 0.6), e("grain_pour", sh("S602", 2, 2.2), -13, 0.6)], why="one pinch for each place he names")
cue("S603", amb=PN, sfx=[e("simulia_cloth_swish", 1.0, -16)], why="Mili wiggles her last finger")
cue("S604", amb=PN, sfx=[e("simulia_newspaper_tap", sh("S604", 2, 0.3), -10), e("simulia_newspaper_tap", sh("S604", 2, 1.5), -10), e("simulia_newspaper_tap", sh("S604", 3, 1.1), -14), e("simulia_paper_rustle", sh("S604", 3, 1.6), -10),
                         e("eating_leaf", sh("S604", 3, 2.2), -14, 0.5)], why="two books tapped, her fist closed, the leaf handed over, she begins to eat")
cue("S605", amb=PN, sfx=[e("simulia_cloth_swish", 1.8, -12)], why="wipes her hand on her head; tea_glass hit stays (the water pot)")
cue("S606", amb=PN, music=M("lakshmi_theme_end", -8, 2.5, fade_out=4.0),
    sfx=[e("simulia_steps_run_dirt", 0.3, -8, 1.2), e("simulia_paper_rustle", sh("S606", 2, 0.1), -12), e("simulia_cloth_swish", sh("S606", 2, 0.9), -12), e("simulia_cloth_rustle", sh("S606", 2, 1.7), -14)],
    why="her mother at the door: THE ENDING STATEMENT of the theme begins here and runs to the end of the film")
cue("S607", amb=PN, sfx=[e("simulia_cloth_rustle", 1.8, -12), e("simulia_file_thud", 2.2, -13)], why="books tucked under the bench")
cue("S608", amb="puri_night:+6", sfx=[e("paddy_rustle", 0.8, -13), e("paste_dab", 2.6, -10)], why="the ending image: a breath moves the paddy ears; Mili dabs the last footprint")
cue("S900", amb="puri_night:+6", sfx=[e("moth_flutter", 1.0, -15, 2.6), e("bell_temple", 4.0, -21)], why="sources card on the lamp-lit veranda; a moth circles the flame")
cue("S901", amb="puri_night:+6", sfx=[e("simulia_dog_far", 3.0, -19), e("bell_temple", 7.0, -23)], why="the lamp burns low; theme fades out under the film's end")

# shot hits that clash with the design (cleared through sp.py; every other story hit is kept)
CLEAR_HITS = {"S001_2": "drum_war_deep: a war drum is a cartoon sting for Yama", "S105_1": "drum_war_deep: same",
              "S110_1": "bell_temple: no temple exists on the hill yet", "S202_1": "stone_chisel: copper, not stone (copper_tap_hammer instead)",
              "S209_1": "simulia_can_clank: tin can; copper_ring instead", "S210_1": "plate_flip and horse hits re-cued with the picture",
              "S417_3": "simulia_door_slam: ambulance door; hut_door_shut instead", "S425_2": "simulia_impact_low: replaced by the pot smash",
              "S511_1": "crowd_cheer: the street crowd does not shout", "S516_1": "simulia_door_slam: ambulance door; temple_door_boom instead"}

# ----------------------------------------------------------------------------------------------------------------------------------
def parse(e_):
    body, _, cap = e_.partition("/")
    name, _, rest = body.partition("@")
    at, _, g = rest.partition(":")
    return name, float(at), float(g or 0), (float(cap) if cap else None)

_len = {}
def clip_len(name):
    if name in gen_list.G: return gen_list.G[name]["secs"]
    if name not in SJ["sfx"]: return 0.0
    if name not in _len:
        import soundfile as sf
        _len[name] = sf.info(SJ["sfx"][name]).duration
    return _len[name]
SJ = json.load(open(os.path.join(P, "docs", "sound.json")))

def check():
    story = json.load(open(os.path.join(P, "docs", "story.json")))
    ids = [s["id"] for s in story["scenes"]]
    out = dict(missing_scene=[x for x in ids if x not in CUES], extra_scene=[x for x in CUES if x not in ids], late=[], unknown=[], tails=[], lib=set(), new=set(), n_sfx=0)
    for sid, c in CUES.items():
        if sid not in _scene: continue
        d = scene_dur(sid)
        for e_ in c["sfx"]:
            out["n_sfx"] += 1
            name, at, g, cap = parse(e_)
            if name in gen_list.G: out["new"].add(name)
            elif name in SJ["sfx"]: out["lib"].add(name)
            else: out["unknown"].append(f"{sid}: {name}")
            if at > d - 0.15: out["late"].append(f"{sid}: {e_} (scene {d:.1f}s)")
            L = min(clip_len(name), cap) if (cap and (name in gen_list.G or name in SJ["sfx"])) else clip_len(name)
            if at >= 0 and at + L > d + ALLOW.get(name, 0.25) + 0.05 and not cap: out["tails"].append(f"{sid}: {name} ends {at + L - d:+.1f}s past the scene (apply will cut it)")
        for k, reg in (("amb", "amb"), ("music", "music")):
            v = c.get(k)
            if not v: continue
            nm = v if isinstance(v, str) else v["cue"]
            nm = nm.split(":")[0]
            if nm in ("none", "stop"): continue
            if nm in gen_list.G or nm in SJ[reg]: out["new" if nm in gen_list.G else "lib"].add(nm)
            else: out["unknown"].append(f"{sid}: {k} {nm}")
    return out

CAL = {"amb": {}, "music": {}, "sfx": {}}
_rel = {}
def rel(name):
    """active RMS relative to the clip's peak, dB (frames within 25 dB of the loudest 50 ms)"""
    if name not in _rel:
        import numpy as np, soundfile as sf
        path = json.load(open(os.path.join(P, "docs", "sound.json")))["sfx"][name]
        y, sr = sf.read(path, always_2d=True); m = y.mean(1); pk = np.abs(y).max()
        hop = int(0.05 * sr); n = len(m) // hop
        e_ = np.sqrt(np.mean(m[:n * hop].reshape(n, hop) ** 2, axis=1)) + 1e-9
        ed = 20 * np.log10(e_ / pk); act = e_[ed > ed.max() - 25]
        _rel[name] = 20 * np.log10(np.sqrt(np.mean(act ** 2)) / pk)
    return _rel[name]

def ensure_cut(S, name, cap):
    """clip `name` cut to `cap` seconds with a short fade-out so it never runs on into the next picture; returns the registered name"""
    import numpy as np, soundfile as sf
    ms = int(round(cap * 20)) * 50
    cname = f"{name}_c{ms}"
    out = os.path.join(P, "voice", "sfx", "cut", cname + ".wav")
    if cname not in S["sfx"] or not os.path.exists(out):
        y, sr = sf.read(S["sfx"][name], always_2d=True)
        y = y[: int(ms / 1000 * sr)].copy()
        f = min(int(0.3 * sr), len(y) // 2)
        y[-f:] *= np.linspace(1, 0, f)[:, None]
        os.makedirs(os.path.dirname(out), exist_ok=True)
        sf.write(out, y, sr, subtype="PCM_24")
        S["sfx"][cname] = out
    return cname

def trimmed(e_, sid, S, idx=0):
    name, at, g, cap = parse(e_)
    g += CAL["sfx"].get(f"{sid}|{idx}", 0.0) + SFX_SCENE_TRIM.get(sid, 0.0) + CAL.get("sfx_scene", {}).get(sid, 0.0)
    if name.startswith("ins_"): g += INS
    elif name not in NOAUTO: g += max(-6.0, min(9.0, 0.6 * (-14.0 - rel(name)))) + 1.6 + EXTRA.get(name, 0)
    if at >= 0:
        import soundfile as sf
        info = sf.info(S["sfx"][name]); L = info.frames / info.samplerate
        c = cap if cap else scene_dur(sid) - at + ALLOW.get(name, 0)
        if L > c + 0.05 and c > 0.4: name = ensure_cut(S, name, c)
    return f"{name}@{at:g}:{g:.1f}"

def apply():
    global CAL
    CAL = json.load(open(CALP)) if os.path.exists(CALP) else {"amb": {}, "music": {}, "sfx": {}}
    C2 = json.load(open(CAL2P)) if os.path.exists(CAL2P) else {"amb": {}, "music": {}, "sfx": {}}
    for k in ("amb", "music", "sfx"):
        for kk, vv in C2.get(k, {}).items(): CAL[k][kk] = CAL[k].get(kk, 0.0) + vv
    CAL["sfx_scene"] = dict(C2.get("sfx_scene", {}))
    for kk, vv in REV_AMB.items(): CAL["amb"][kk] = CAL["amb"].get(kk, 0.0) + vv
    for kk, vv in REV_MUSIC.items(): CAL["music"][kk] = CAL["music"].get(kk, 0.0) + vv
    sp = os.path.join(P, "docs", "sound.json")
    S = json.load(open(sp))
    def f(s):
        for sc in s["scenes"]:
            c = CUES.get(sc["id"])
            if not c: continue
            for k in ("amb", "music"):
                if k in c: sc[k] = c[k]
                else: sc.pop(k, None)
            if isinstance(sc.get("amb"), str) and ":" in sc["amb"]:
                nm, _, g_ = sc["amb"].partition(":"); sc["amb"] = f"{nm}:{float(g_) + CAL['amb'].get(sc['id'], 0.0) + BED_TRIM:+.1f}"
            if isinstance(sc.get("music"), dict) and sc["music"].get("cue") != "stop":
                sc["music"] = {**sc["music"], "gain": round(sc["music"]["gain"] + CAL["music"].get(sc["id"], 0.0) + MUSIC_TRIM, 1)}
            sc["sfx"] = [trimmed(x, sc["id"], S, i) for i, x in enumerate(c["sfx"])]
            if not sc["sfx"]: sc.pop("sfx")
            for n, shot in enumerate(sc.get("shots", []), 1):
                if f'{sc["id"]}_{n}' in CLEAR_HITS: shot["hits"] = []
    edit(f)
    tmp = sp + ".tmp"; json.dump(S, open(tmp, "w"), indent=1, ensure_ascii=False); os.replace(tmp, sp)

if __name__ == "__main__":
    r = check()
    print("scenes in story without a cue:", r["missing_scene"] or "none")
    print("cues for scenes not in the story:", r["extra_scene"] or "none")
    print("sfx entries:", r["n_sfx"], "| scenes cued:", len(CUES))
    print("cues past the end of their scene:", r["late"] or "none")
    print("clip names that are neither in docs/sound.json nor on the generation list:", r["unknown"] or "none")
    print("tails that run past the scene end (apply will cut them):", len(r["tails"]))
    for t in r["tails"]: print("   ", t)
    print("library clips used:", len(r["lib"]), "| new clips used:", len(r["new"]), "| new clips on the list:", len(gen_list.G), "| unused new clips:", sorted(set(gen_list.G) - r["new"] - {n for n in gen_list.G if gen_list.G[n]["src"]} ) or "none")
    print("clear shot hits:", len(CLEAR_HITS), "| ElevenLabs credits on the list:", gen_list.total())
    if "--dry" not in sys.argv:
        apply(); print("applied", len(CUES), "scenes")
