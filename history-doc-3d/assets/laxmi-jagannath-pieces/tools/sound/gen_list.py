#!/usr/bin/env python3
"""gen_list.py: every sound this film needs that the library does not have. Single source for the generation list
(SOUND_PLAN.md is written from it by plan_md.py) and for cues.py --dry (a clip name is valid if it is in docs/sound.json or here).
kind: music | amb | sfx.   how: local (numpy synth, free) | el (ElevenLabs sound-effect generation, 11 credits/s measured on Simulia)
      | cut (a slice of a bed, free) | derive (made from a library clip with ffmpeg/numpy, free).
Nothing here uses ElevenLabs music, voice or transcription."""
EL_RATE = 11  # credits per generated second, measured on the Simulia film

# name: (kind, how, seconds, one-line description / prompt, source for cut/derive)
G = {}
def add(name, kind, how, secs, desc, src=""):
    assert name not in G, name
    G[name] = dict(kind=kind, how=how, secs=secs, desc=desc, src=src)

# ---------------------------------------------------------------- MUSIC (all local, free)
add("lakshmi_theme", "music", "local", 60, "THE recurring theme: 8-note veena figure in Mohanam (C D E G A), plucked-string lead over soft tanpura drone and a warm pad; the owner-recognisable tune. Warm, medium-slow.")
add("lakshmi_theme_solo", "music", "local", 24, "same figure on bare veena only (no pad), slower, sparse; for her leaving and the saffron figure reveal")
add("lakshmi_theme_end", "music", "local", 64, "ending statement: same figure, fuller pad, resolves on the tonic with a long tail; plays S606 to the end of the film")
add("flood_drone", "music", "local", 30, "hook bed: very low drone + sub rumble, a slow two-note falling figure (first two notes of the theme, low), no beat")
add("sand_swell", "music", "local", 19, "sandstorm music: low drone rising for 10 s to the film's loudest point, then a hard drop to nothing (S121 shot 5 is silence)")
add("vision_pad", "music", "local", 16, "S317 black-and-red vision: deep pad, slow sub throb, no melody")

# ---------------------------------------------------------------- AMBIENCE BEDS
add("storm_flood", "amb", "el", 12, "heavy rain on open water, wind, big swell slapping, rolling distant thunder; no birds, no land (hook, frame 0 and Lakshmi's memory)")
add("nila_surf", "amb", "el", 20, "soft surf rolling on a wide gold sand beach, light sea breeze in big banyan leaves, a few distant gulls; calm gold afternoon, no people, no vehicles")
add("milk_sea", "amb", "el", 20, "very calm milky sea, tiny waves lapping on rock and sand, faint airy silence, no gulls, no wind gusts")
add("temple_kitchen", "amb", "el", 22, "huge temple kitchen: many wood fires crackling in a big space, bubbling clay pots, ladles on clay, big stone hall echo, no voices and no speech")
add("courtyard_dawn", "amb", "el", 20, "sea-shore temple forecourt at blue dawn: gulls overhead, pigeons cooing, far gentle surf, a broom, one far temple bell; cool and quiet")
add("winter_dawn", "amb", "el", 20, "winter dawn at the edge of a small Indian town in mist: crows, sparrows, a far dove cooing, a distant cock once, no koel, no voices, no vehicles")
add("rain_light", "amb", "el", 20, "light monsoon drizzle on open sandy ground, steady sea wind, cloth canopy flapping softly, distant surf; grey and hushed")
add("rain_heavy", "amb", "el", 20, "heavy monsoon rain on stone paving and cloth parasols, water pouring off roofs, no thunder")
add("wet_dusk", "amb", "el", 20, "dusk after rain in a stone temple enclosure: water dripping from eaves, wet stone echo, faint far temple bell, no voices and no speech")
add("forest_day", "amb", "el", 20, "forest road in morning sun: birdsong, cicadas, breeze in leaves, no vehicles, no people")
add("puri_dusk", "amb", "local", 22, "frame veranda at dusk: simulia_village_dusk (crickets starting, crows roosting) + very faint far Puri surf layer (local noise swell); wet-season frogs avoided", src="simulia_village_dusk")
add("puri_night", "amb", "local", 22, "frame veranda at night and the porch at night: synthesized winter crickets (NO frogs; Margasira is winter) + faint far surf; never loud", src="synth crickets")
add("rath_street", "amb", "local", 20, "composite: rain_light at 0.6 + temple_crowd low-passed (a far crowd that does not shout)", src="rain_light + temple_crowd")
add("palace_hall", "amb", "local", 22, "gold palace: soft reverberant room tone (noise through 3.5 s reverb) with very faint far chimes")

# inserts: short cuts of a bed laid over a scene whose place changes between shots (the mixer switches beds only at scene starts)
add("ins_nila_surf", "sfx", "cut", 3.5, "hill surf for the S001 hard cut and S121 first shots", src="nila_surf")
add("ins_milk_sea", "sfx", "cut", 6.0, "milk sea inside S210 shot 2", src="milk_sea")
add("ins_storm_flood", "sfx", "cut", 5.5, "storm for the S113 memory shot and the S001 opening", src="storm_flood")
add("ins_puri_night", "sfx", "cut", 4.0, "frame veranda night inside S317 start, S405 shot 2, S507 shot 3", src="puri_night")
add("ins_courtyard_dawn", "sfx", "cut", 3.0, "dawn forecourt at the end of S317", src="courtyard_dawn")
add("ins_palace_hall", "sfx", "cut", 4.0, "palace hall inside S437 shot 2", src="palace_hall")
add("ins_lane_noon", "sfx", "cut", 3.4, "hot dry lane noon inside S417 shot 3 (wind, cicada)", src="temple_wind (library)")
add("ins_village_afternoon", "sfx", "cut", 8.0, "warm memory light inside S413 shots 2-4", src="simulia_village_afternoon (library)")

# ---------------------------------------------------------------- SFX, ElevenLabs
add("thunder_roll", "sfx", "el", 8, "long low rolling thunder, distant, no rain")
add("thunder_crack", "sfx", "el", 4, "one very close sharp thunder crack with a short roll-off")
add("surf_roll", "sfx", "el", 6, "one large wave rolling in, breaking and sliding up wet sand")
add("sandstorm_roar", "sfx", "el", 18, "violent sandstorm: roaring wind, hissing sand blasting, a huge tree roaring, then dying to a long soft sand hiss")
add("pots_smash_heap", "sfx", "el", 8, "many earthen clay pots smashing one after another on a stone floor, shards settling, cold water gushing and trickling")
add("temple_door_boom", "sfx", "el", 3, "two huge wooden temple doors swung shut with a deep boom and a bar dropping")
add("hut_door_shut", "sfx", "el", 1.5, "small wooden hut door shut with a thump and a latch")
add("pigeons_lift", "sfx", "el", 2.5, "a flock of pigeons lifting off, wing claps")
add("pennant_flap", "sfx", "el", 4, "cloth pennants and a cloth canopy snapping and bellying in sea wind")
add("clay_pots_clatter", "sfx", "el", 5, "earthen pots knocking together on carrying poles, cooks hurrying, wooden creak")
add("ladle_clay_stir", "sfx", "el", 5, "a wooden ladle stirring and tapping inside an earthen pot of rice, soft bubbling")
add("steam_hiss_lid", "sfx", "el", 3, "an earthen pot lid lifted and a burst of steam hissing")
add("maids_column", "sfx", "el", 12, "a column of hundreds of women walking in procession on a wet road, tiny anklet bells jingling, brass water pitchers clinking, soft footfalls")
add("eating_leaf", "sfx", "el", 6, "hungry eating of rice from a leaf plate with fingers, soft chewing, leaf rustle, quiet; no speech")
add("horse_whinny", "sfx", "el", 2, "a horse rearing and whinnying once, hooves scraping")
add("snore_deep", "sfx", "el", 4, "a big man snoring deeply and rolling over")
add("baby_laugh", "sfx", "el", 2.5, "a baby laughing happily")
add("giggle_maid", "sfx", "el", 1.5, "a young woman giggling quietly behind a door")

# ---------------------------------------------------------------- SFX, local (free)
add("veena_theme_a", "sfx", "local", 10, "Lakshmi's veena, diegetic: the theme figure played twice, soft, with sympathetic ring (Karplus-Strong)")
add("veena_lull", "sfx", "local", 5.5, "veena, sparse slow notes, ends open; stops when Yama kneels (S105)")
add("veena_damp", "sfx", "local", 0.8, "palm laid flat on veena strings: muted thud and a short buzz")
add("yama_steps_sand", "sfx", "derive", 6, "huge presence: simulia_steps_walk_dirt pitched down 7 semitones, low-passed, sub thump added, soft sand hiss", src="simulia_steps_walk_dirt")
add("yama_sigh", "sfx", "derive", 2.9, "long low sigh: simulia_sigh pitched down 5 semitones", src="simulia_sigh")
add("yama_prostrate", "sfx", "local", 1.4, "a huge body going down on sand: low thump + sand rustle")
add("staff_lay", "sfx", "local", 0.5, "a staff laid on sand: dull wood tick")
add("anklets_walk", "sfx", "local", 6, "jewelled anklets on a woman walking at medium pace, bright tiny bells, light bare footfalls")
add("copper_tap_hammer", "sfx", "local", 7, "hammer on chisel cutting copper: tick-ting pairs every 0.45 s, metal ring decays")
add("copper_ring", "sfx", "local", 3, "knuckle rap on a thin copper sheet: long ringing tone with inharmonic partials")
add("plate_slide", "sfx", "local", 1.6, "copper sheets slid onto a ring: soft scrape and clink")
add("ring_click", "sfx", "local", 0.4, "copper ring clasp clicking shut")
add("tool_set_down", "sfx", "local", 0.5, "hammer and chisel set on wood: two small clinks")
add("finger_snap", "sfx", "local", 0.2, "one finger snap")
add("brush_wood", "sfx", "local", 4.5, "soft brush strokes over carved wood: bandpassed noise swishes, 2 s each, bristle texture")
add("brush_drop", "sfx", "local", 0.4, "a brush slipping and clicking on a wooden floor")
add("palanquin_steps", "sfx", "local", 7, "four bearers' footfalls in step on a wet road with a wooden pole creaking on each step")
add("wet_steps", "sfx", "local", 5, "bare feet on wet temple paving: soft taps and tiny splashes")
add("knock_polite", "sfx", "local", 1.2, "three polite knocks on a heavy wooden door")
add("grain_pour", "sfx", "local", 2.5, "paddy or rice poured into a wooden measure: dry grain hiss and ticks")
add("paste_dab", "sfx", "local", 0.4, "a wet finger dab of rice paste on a dung floor")
add("moth_flutter", "sfx", "local", 2.5, "a moth fluttering round a lamp: very soft wing flutter bursts")
add("light_shimmer", "sfx", "local", 2.5, "soft glassy shimmer of high partials rising, for gold light and the rising bird of light")
add("lamp_gutter", "sfx", "local", 1.6, "a small oil lamp flame shrinking, sputtering and dying")
add("lamp_puff_out", "sfx", "local", 0.8, "a breath puffing out a lamp flame")
add("fire_whoosh", "sfx", "local", 2.5, "embers blown on and a fire leaping: noise swell with crackle")
add("wood_drop", "sfx", "local", 0.8, "a bundle of firewood dropped by a hearth")
add("clay_pot_set", "sfx", "local", 0.6, "an earthen pot set on stone: soft clunk")
add("plate_set", "sfx", "local", 0.5, "a brass plate set on a floor")
add("cowrie_clack", "sfx", "local", 1.2, "cowrie shells on a board: dry clacks")
add("jewellery_drop", "sfx", "local", 1.8, "necklace and bangles dropped in a heap on a stone step, one bangle ringing")
add("leaf_scratch", "sfx", "local", 1.5, "a dry leaf rolled over paving by hot wind")
add("child_clap", "sfx", "local", 1.2, "a child clapping out of time")
add("palm_leaf_turn", "sfx", "local", 1.3, "stiff palm-leaf pages turned: dry woody clack and rustle")
add("paddy_rustle", "sfx", "local", 2.0, "ripe paddy ears moved by a breath of air")
add("pots_smash_muffled", "sfx", "derive", 8, "dreamlike version of pots_smash_heap for S417 shot 2 (the picture says 'without a sound'): low-passed 900 Hz, reverb", src="pots_smash_heap")

def credits(name):
    g = G[name]
    return round(EL_RATE * g["secs"]) if g["how"] == "el" else 0

def total():
    return sum(credits(n) for n in G)

if __name__ == "__main__":
    for n, g in G.items():
        print(f"{n:24s} {g['kind']:5s} {g['how']:6s} {g['secs']:5.1f}s {credits(n):5d}")
    print("ElevenLabs credits:", total())
