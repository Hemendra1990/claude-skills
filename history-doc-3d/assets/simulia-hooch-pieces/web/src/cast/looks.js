// Original cast for the Kanchi Vijay film. height = metres in the 3D world (feet to top of canvas figure ~1000 units).
const base = {
  head: "oval", hw: 300, hh: 340, legL: 330, torsoL: 235, sw: 184, hipW: 138, armL: 255, legT: 30, armT: 30,
  skin: "#C98B5E", hairC: "#1E1512", hair: "short", top: "kurta", topC: "#E8E0CC", lower: "dhoti", lowerC: "#F7F1E1",
  sleeve: "long", feet: "bare", nose: "bulb", height: 1.75,
};
const L = (o) => ({ ...base, ...o });

// Bisar Mohanty: thin, shortish, wheat-brown, in his thirties. The disguise is the same man (same head, face and build).
const BISAR = { head: "oval", hw: 290, hh: 334, legL: 306, torsoL: 222, sw: 152, hipW: 114, armL: 252, legT: 26, armT: 24,
  skin: "#C68C5E", hairC: "#1C1411", hair: "shikha", mous: "thin", tilak: "sandal", nose: "point", noseS: 0.85, browW: 16,
  top: "kurta", topC: "#B94A1E", trim: "#F2B33A", sleeve: "long", lower: "dhoti", lowerC: "#FBF6E8", beads: 2, feet: "bare", height: 1.62 };

export const LOOKS = {
  // ---- 15th century court
  gajapati: L({ head: "oval", hw: 296, hh: 346, hair: "wavy", mous: "curl", tilak: true, hat: "mukut", earring: "ring", nose: "point", noseS: 0.85,
    skin: "#C4825A", top: "silk", topC: "#FFF3D6", trim: "#D9342B", lower: "dhoti", lowerC: "#FFFBF0", sash: "#D9342B", necklace: true, bangle: "#F4C02C",
    feet: "juti", footC: "#C79222", cape: "#C22B34", height: 1.84, armlet: true }),
  kapilendra: L({ head: "square", hairC: "#E9E5DC", hair: "wavy", mous: "walrus", beard: "full", tilak: true, hat: "mukut", earring: "ring", nose: "hook",
    skin: "#B87E58", top: "silk", topC: "#7C2438", trim: "#F4C02C", sash: "#F4C02C", necklace: true, cape: "#3F1D52", feet: "juti", footC: "#8A5B1E", height: 1.82, lid: 0.35 }),
  hamvira: L({ head: "long", hw: 280, hh: 360, hair: "short", mous: "droop", beard: "goatee", hat: "turban", hatC: "#1F7A5C", plume: "#F6F0DE", nose: "point", noseS: 1.15,
    skin: "#B97A50", top: "silk", topC: "#23674F", trim: "#E8B93A", lowerC: "#EFE6CF", sash: "#8A2432", earring: "stud", height: 1.86, browW: 18 }),
  kanchiKing: L({ head: "pear", hw: 340, hh: 330, legL: 260, torsoL: 250, sw: 200, hipW: 190, belly: 36, hair: "long", mous: "walrus", hat: "kireetam", hatC: "#1F9E6E",
    tilak: true, earring: "ring", nose: "hook", noseS: 1.2, skin: "#8E5A3A", top: "bare", sleeve: "none", armlet: true, bangle: "#F4C02C", necklace: true, pendant: "#1F9E6E",
    lowerC: "#6D2B8F", trim: "#F4C02C", shawl: "#E8A21F", sash: "#1F9E6E", feet: "juti", footC: "#C79222", height: 1.78, lid: 0.45 }),
  padmavati: L({ head: "round", hw: 292, hh: 318, hair: "braid", flowers: true, earring: "jhumka", bindi: true, lash: true, nose: "button", cheeks: true, skin: "#D2976C",
    top: "saree", topC: "#1F8F8A", lower: "saree", lowerC: "#E0246E", trim: "#F4C02C", sleeve: "short", necklace: true, bangle: "#E4264F", sw: 140, hipW: 130, height: 1.68, eyeR: 0.155, armT: 25 }),
  minister: L({ head: "long", hw: 285, hh: 345, hair: "bald", hairC: "#EEEAE0", mous: "droop", beard: "long", browC: "#EEEAE0", browW: 18, tilak: true, nose: "bulb", noseS: 1.15,
    skin: "#BF8660", top: "bare", sleeve: "none", lowerC: "#F5EBD0", shawl: "#E87B21", trim: "#8A2432", earring: "stud", height: 1.7, lid: 0.3 }),
  envoy: L({ head: "long", hw: 276, hh: 350, mous: "thin", hat: "turban", hatC: "#C8342C", nose: "point", skin: "#96603F", top: "stripe", topC: "#F1D9A0", trim: "#B0632A",
    sash: "#6D2B8F", earring: "ring", sw: 150, hipW: 115, legL: 360, height: 1.82 }),
  manika: L({ head: "round", hw: 304, hh: 308, hair: "bun", earring: "jhumka", bindi: true, lash: true, nose: "button", cheeks: true, skin: "#A96B45", top: "saree", topC: "#2E8B57",
    lower: "saree", lowerC: "#F5B71F", trim: "#C8342C", sleeve: "short", necklace: true, bangle: "#E4264F", sw: 148, hipW: 150, height: 1.64, eyeR: 0.155, armT: 28 }),
  scribe: L({ head: "oval", hair: "topknot", hairC: "#D8D3C7", browC: "#D8D3C7", beard: "goatee", beardC: "#D8D3C7", tilak: true, nose: "hook", skin: "#B87A52",
    top: "bare", sleeve: "none", lowerC: "#F4ECD6", trim: "#C8342C", sw: 145, hipW: 125, lid: 0.25, height: 1.68 }),
  poet: L({ head: "round", hair: "topknot", tilak: true, mous: "thin", skin: "#C58A60", top: "bare", sleeve: "none", lowerC: "#F2D58C", shawl: "#FFF3D6", trim: "#C8342C", necklace: true, pendant: "#7B4A24", height: 1.7 }),
  priest: L({ head: "round", hair: "topknot", hat: null, tilak: true, skin: "#C28559", top: "bare", sleeve: "none", lowerC: "#F59B22", trim: "#C8342C", shawl: "#FFF3D6", garland: true, belly: 14, height: 1.72, nose: "bulb" }),
  soldierP: L({ head: "square", mous: "walrus", hat: "helmet", hatC: "#D4232F", nose: "bulb", skin: "#B0714A", top: "armor", topC: "#C8342C", lower: "dhoti", lowerC: "#F3E3BC", trim: "#8A2432", shield: "#9E2A26", sash: "#F4C02C", height: 1.76 }),
  soldierK: L({ head: "round", mous: "droop", hat: "helmet", hatC: "#6D2B8F", nose: "point", skin: "#855235", top: "armor", topC: "#6D2B8F", lowerC: "#E8DDF2", trim: "#3F1D52", shield: "#4A2468", sash: "#E8A21F", height: 1.76 }),
  soldierB: L({ head: "long", hw: 285, mous: "walrus", beard: "full", hat: "turban", hatC: "#235C38", nose: "hook", skin: "#B87A55", top: "armor", topC: "#2E6B45", lower: "pants", lowerC: "#5A4632", feet: "shoe", shield: "#1F4A30", height: 1.8 }),
  // ---- the two riders of the legend (deities in soldier disguise; they never speak)
  riderJ: L({ head: "round", hw: 308, hh: 318, hair: "long", hat: "mukut", tilak: true, earring: "ring", nose: "button", skin: "#33304F", hairC: "#100C18", browC: "#0B0812",
    top: "armor", topC: "#F2C230", lowerC: "#D9342B", trim: "#F4C02C", sash: "#2E8B57", necklace: true, garland: true, height: 1.8, eyeR: 0.165 }),
  riderB: L({ head: "round", hw: 308, hh: 318, hair: "long", hat: "mukut", tilak: true, earring: "ring", nose: "button", skin: "#F4E4D2", hairC: "#1B130F",
    top: "armor", topC: "#2A5DB0", lowerC: "#1F6F5B", trim: "#F4C02C", sash: "#D9342B", necklace: true, garland: true, height: 1.82, eyeR: 0.165 }),
  // ---- later centuries
  playwright: L({ head: "oval", hair: "part", mous: "walrus", nose: "point", skin: "#C28A62", top: "coat", topC: "#2B2B33", lower: "dhoti", lowerC: "#FBF7EC", trim: "#7A7A86", feet: "shoe", footC: "#1C1714", height: 1.74 }),
  historian: L({ head: "square", hair: "side", glasses: "#2A1A14", nose: "bulb", skin: "#B57D55", hairC: "#4A4440", top: "coat", topC: "#6A6050", lower: "pants", lowerC: "#8A8478", feet: "shoe", footC: "#3A2A20", height: 1.72, lid: 0.2 }),
  archaeologist: L({ head: "oval", hair: "braid", hat: "sunhat", lash: true, nose: "button", skin: "#BE8258", glasses: "#7A3B2E", top: "shirt", topC: "#C9A86A", sleeve: "short", lower: "pants", lowerC: "#6E6A48", feet: "shoe", footC: "#5A3B26", sw: 148, height: 1.68 }),
  // ---- present day narrators in the story
  aja: L({ head: "pear", hw: 312, hh: 326, hair: "bald", hairC: "#F2EFE8", mous: "walrus", browC: "#F2EFE8", browW: 18, glasses: "#3A2A20", nose: "bulb", noseS: 1.2, tilak: true,
    skin: "#BC8260", top: "kurta", topC: "#F6EBD2", lower: "dhoti", lowerC: "#FDF8EC", trim: "#C8342C", shawl: "#C8412F", belly: 16, legL: 290, height: 1.66 }),
  mili: L({ head: "round", hw: 318, hh: 310, hair: "pigtails", lash: true, nose: "button", noseS: 0.8, cheeks: true, skin: "#C98B62", top: "tee", topC: "#FF6B57", trim: "#FFD23B",
    sleeve: "short", lower: "skirt", lowerC: "#2E7FC1", feet: "shoe", footC: "#E4264F", legL: 250, torsoL: 170, sw: 130, hipW: 118, armL: 248, legT: 28, armT: 25, height: 1.28, eyeR: 0.17, bangle: "#FFD23B" }),
  // ---- more of the cast
  gajapatiToday: L({ head: "round", hw: 300, hh: 326, hair: "short", hairC: "#3A2C26", mous: "thin", tilak: true, hat: "turban", hatC: "#FFF6E0", plume: "#F4C02C", nose: "button", glasses: "#7A5A20",
    skin: "#CE976C", top: "silk", topC: "#FFFDF4", trim: "#E3A91F", lower: "dhoti", lowerC: "#FFFDF4", sash: "#E3A91F", necklace: true, garland: true, belly: 12, feet: "bare", height: 1.76 }),
  prataparudra: L({ head: "oval", hw: 290, hh: 332, hair: "wavy", mous: "thin", tilak: true, hat: "mukut", earring: "ring", nose: "point", noseS: 0.8, skin: "#CB8C62",
    top: "silk", topC: "#FFFBEF", trim: "#E3A91F", lowerC: "#FFFBF0", sash: "#E3A91F", necklace: true, bangle: "#F4C02C", feet: "juti", footC: "#C79222", cape: "#E8B93A", height: 1.76, armlet: true }),
  courtierA: L({ head: "long", hair: "long", mous: "thin", tilak: true, earring: "ring", nose: "point", skin: "#8E5A3A", top: "bare", sleeve: "none", necklace: true, lowerC: "#1F8F8A", trim: "#F4C02C", shawl: "#E0246E", feet: "bare", height: 1.72 }),
  courtierB: L({ head: "pear", hair: "topknot", mous: "droop", tilak: true, earring: "stud", nose: "hook", skin: "#9C6240", top: "bare", sleeve: "none", necklace: true, belly: 30, lowerC: "#F4C430", trim: "#8A2432", shawl: "#2E7FC1", height: 1.68 }),
  courtierC: L({ head: "round", hair: "bun", flowers: true, bindi: true, lash: true, earring: "jhumka", nose: "button", skin: "#A96B45", top: "saree", topC: "#8E3FB0", lower: "saree", lowerC: "#2E8B57", trim: "#F4C02C", sleeve: "short", necklace: true, sw: 142, hipW: 138, height: 1.64 }),
  senapati: L({ head: "square", hw: 310, mous: "walrus", beard: "stubble", hat: "helmet", hatC: "#E3A91F", plume: "#D9342B", nose: "hook", skin: "#A86A46", top: "armor", topC: "#8A2432", lowerC: "#F3E3BC", trim: "#F4C02C", sash: "#F59B22", cape: "#E8731F", sw: 215, height: 1.84, browW: 18 }),
  apprentice: L({ head: "round", hw: 308, hh: 310, hair: "topknot", tilak: true, nose: "button", noseS: 0.8, cheeks: true, skin: "#C08257", top: "bare", sleeve: "none", lowerC: "#F5EBD0", trim: "#2E8B57", legL: 270, torsoL: 185, sw: 140, hipW: 115, armL: 215, height: 1.45, eyeR: 0.165 }),
  rupambika: L({ head: "round", hw: 292, hh: 318, hair: "bun", flowers: true, earring: "jhumka", bindi: true, lash: true, nose: "button", cheeks: true, skin: "#D2976C",
    top: "saree", topC: "#7C2438", lower: "saree", lowerC: "#FFF0CE", trim: "#C8342C", sleeve: "short", necklace: true, bangle: "#F4C02C", sw: 140, hipW: 130, height: 1.68, eyeR: 0.155, armT: 25 }),
  laterWriter: L({ head: "oval", hair: "bald", hairC: "#EEEAE0", browC: "#D8D3C7", tilak: true, nose: "point", glasses: null, skin: "#C28A62", top: "bare", sleeve: "none", lowerC: "#FDF8EC", trim: "#C8A12C", shawl: "#FFFDF6", necklace: true, pendant: "#7B4A24", height: 1.68, lid: 0.25 }),
  actor: L({ head: "oval", hair: "wavy", mous: "curl", tilak: true, hat: "mukut", nose: "bulb", cheeks: true, skin: "#D9A57C", top: "silk", topC: "#E0246E", trim: "#F4C02C", lowerC: "#F4C430", sash: "#2E8B57", necklace: true, feet: "juti", footC: "#C79222", height: 1.74 }),
  folkA: L({ head: "round", hair: "short", mous: "walrus", hat: "turban", hatC: "#F59B22", nose: "bulb", skin: "#9C6240", top: "kurta", topC: "#2E8B57", lowerC: "#F6EFDC", shawl: "#D9342B", height: 1.72 }),
  folkB: L({ head: "pear", hair: "bun", lash: true, bindi: true, earring: "jhumka", nose: "button", skin: "#B0714A", top: "saree", topC: "#D9342B", lower: "saree", lowerC: "#2E7FC1", trim: "#F4C02C", sleeve: "short", sw: 145, hipW: 145, height: 1.62 }),
  // ---- 1568: Bisar Mohanty and the mridanga
  mridanga: L({ only: "drum", height: 1.7 }),   // the drum alone, for a shot where it is set down
  bisar: L(BISAR),
  bisar_disguise: L({ ...BISAR, alias: "bisar", hair: "wild", hat: "headcloth", hatC: "#F4DE96", printC: "#A8321F", beard: "stubble", topC: "#7A1E30", gown: "#7A1E30", gownLen: 0.98, trim: "#E8A83A", beads: 3 }),
  kalapahad: L({ head: "square", hw: 298, hh: 344, legL: 348, torsoL: 250, sw: 212, hipW: 148, armL: 270, legT: 34, armT: 32, skin: "#BC8662", hair: "short", hairC: "#19110F", browW: 19,
    beard: "trim", mous: "trimmed", nose: "point", noseS: 0.9, lid: 0.12, hat: "warturban", hatC: "#E4D9BC", top: "plate", topC: "#1F4D39", gown: "#1F4D39", gownLen: 1.1, trim: "#C09440",
    sash: "#8E2A22", sword: true, lower: "pants", lowerC: "#4C3B2C", feet: "boot", footC: "#3B2518", height: 1.88 }),
  bengal_soldier: L({ head: "oval", sw: 188, legL: 335, legT: 32, mous: "droop", beard: "stubble", hat: "turban", hatC: "#A9481F", nose: "point", skin: "#AE744E", hair: "short",
    top: "tunic", topC: "#3D6B39", gown: "#3D6B39", gownLen: 0.78, trim: "#D9A441", sash: "#A9481F", lower: "pants", lowerC: "#6A4B31", feet: "shoe", footC: "#3B2518", shield: "#7A3B1E", boss: "#C9D2DC", height: 1.76 }),
  parichha: L({ head: "long", hw: 286, hh: 344, hair: "short", hairC: "#E4E0D6", browC: "#E4E0D6", browW: 19, mous: "trimmed", beard: "trim", tilak: true, nose: "bulb", skin: "#B87E58",
    top: "bare", sleeve: "none", drape: "#FDFBF4", trim: "#B2352A", lowerC: "#F6F1E0", beads: 1, sw: 164, hipW: 134, legL: 308, lid: 0.22, height: 1.69 }),
  informer: L({ head: "long", hw: 272, hh: 340, hair: "short", mous: "thin", hat: "hood", hatC: "#586070", nose: "point", noseS: 1.0, skin: "#A8734F",
    top: "kurta", topC: "#6F6B45", shawl: "#586070", trim: "#B59A55", lowerC: "#D9CFB4", sw: 140, hipW: 108, legL: 342, legT: 27, armT: 26, lid: 0.18, height: 1.7 }),
  mukunda: L({ head: "square", hw: 298, hh: 340, hair: "wavy", hairC: "#2E2420", mous: "trimmed", beard: "trim", tilak: true, hat: "mukut", band: "#FFF6DC", earring: "ring", nose: "point", noseS: 0.85,
    skin: "#BE805A", top: "silk", topC: "#FFFBEF", trim: "#E0A21C", lowerC: "#FFFBF0", sash: "#E8B32C", necklace: true, pendant: "#FFF6DC", bangle: "#F4C02C", armlet: true, cape: "#E6B33A", feet: "juti", footC: "#C79222", sw: 198, height: 1.82 }),
  kujang_raja: L({ head: "pear", hw: 334, hh: 330, legL: 252, torsoL: 254, sw: 214, hipW: 206, belly: 56, legT: 34, armT: 34, hair: "long", mous: "droop", hat: "turban", hatC: "#7B2F86", plume: "#F4C02C", tilak: true,
    earring: "ring", nose: "bulb", noseS: 1.1, skin: "#A56C46", top: "silk", topC: "#F3E3B8", trim: "#E3A91F", drape: "#1D8074", lowerC: "#B9502A", sash: "#7B2F86", necklace: true, armlet: true, bangle: "#F4C02C", feet: "juti", footC: "#C79222", height: 1.72 }),
  ramachandra: L({ head: "oval", hw: 292, hh: 334, hair: "long", mous: "thin", tilak: true, hat: "mukut", earring: "ring", nose: "point", noseS: 0.8, skin: "#C8895E",
    top: "silk", topC: "#EDB52A", trim: "#BF1F2B", lowerC: "#C4262F", sash: "#BF1F2B", cape: "#A81B27", necklace: true, bangle: "#F4C02C", armlet: true, feet: "juti", footC: "#C79222", height: 1.8 }),
  padmanabha: L({ head: "round", hw: 300, hh: 316, hair: "wavy", tilak: true, hat: "turban", hatC: "#1E7FA8", plume: "#FFF6E4", earring: "stud", nose: "button", noseS: 0.9, cheeks: true, skin: "#CD9167",
    top: "silk", topC: "#F8EAC2", trim: "#1E7FA8", lowerC: "#FFF8E8", sash: "#D9462F", necklace: true, pendant: "#1E7FA8", legL: 296, torsoL: 214, sw: 150, hipW: 118, armL: 240, eyeR: 0.158, feet: "juti", footC: "#B4551F", height: 1.62 }),
  boatman: L({ head: "oval", hair: "short", hat: "gamcha", hatC: "#D8442F", mous: "thin", beard: "stubble", nose: "bulb", skin: "#8F5A38", top: "bare", sleeve: "none", shawl: "#D8442F", trim: "#F7EBD0",
    lowerC: "#DED5BC", dhotiLen: 0.3, dhotiShort: 44, sash: "#2E6F8E", sw: 172, hipW: 126, legT: 29, armT: 29, height: 1.7 }),
  villager_w: L({ head: "round", hw: 292, hh: 318, hair: "bun", hat: "veil", hatC: "#E2741F", lash: true, bindi: true, earring: "jhumka", nose: "button", skin: "#B0734C",
    top: "saree", topC: "#2E7D4F", lower: "saree", lowerC: "#E2741F", trim: "#F4C02C", sleeve: "short", bangle: "#C6202B", sw: 142, hipW: 142, armT: 25, eyeR: 0.155, height: 1.6 }),
};

// ---- present day, rural north Odisha. All fictional: no look is modelled on a real person.
Object.assign(LOOKS, {
  hm_ma: L({ sari: true, head: "oval", hw: 292, hh: 322, hair: "bun", plain: true, lash: true, bindi: true, earring: "stud", nose: "button", skin: "#B0734C",
    top: "saree", topC: "#8E2F3C", lower: "saree", lowerC: "#12897F", trim: "#F4B81F", sleeve: "short", bangle: "#C6202B", sw: 142, hipW: 140, armT: 25, eyeR: 0.158, height: 1.6 }),
  hm_bapa: L({ head: "long", hw: 288, hh: 340, hair: "short", mous: "thin", beard: "stubble", nose: "bulb", skin: "#8F5A38",
    top: "check", topC: "#4E78A8", trim: "#E8E4D4", sleeve: "long", lower: "saree", lowerC: "#35604A", shawl: "#C4472F", sw: 168, hipW: 120, legT: 28, armT: 28, height: 1.68 }),
  hm_jhia: L({ head: "round", hw: 312, hh: 308, hair: "pigtails", lash: true, nose: "button", noseS: 0.8, cheeks: true, skin: "#BC8058",
    top: "kurta", topC: "#F2B33A", trim: "#8E2F3C", sleeve: "short", lower: "skirt", lowerC: "#2A7FCB", legL: 246, torsoL: 168, sw: 128, hipW: 114, armL: 236, legT: 27, armT: 24, height: 1.26, eyeR: 0.17, bangle: "#E4264F" }),
  hm_padosi: L({ head: "pear", hw: 306, hh: 328, hair: "bald", hairC: "#C9C4BA", browC: "#C9C4BA", mous: "walrus", nose: "bulb", skin: "#9C6240",
    top: "kurta", topC: "#EE8A2C", trim: "#7A3A10", lower: "dhoti", lowerC: "#F7E6B4", shawl: "#2E7D4F", belly: 14, height: 1.7, lid: 0.2 }),
  hm_doctor: L({ sari: true, head: "oval", hw: 294, hh: 328, hair: "bun", plain: true, glasses: "#3A3F4A", lash: true, bindi: true, earring: "stud", nose: "button", skin: "#B87C55",
    top: "coat", topC: "#F7F8F6", trim: "#C9CFD6", sleeve: "long", lower: "saree", lowerC: "#148FB0", trim: "#F2C92E", feet: "shoe", footC: "#2A2420", steth: true, sw: 150, hipW: 128, height: 1.66 }),
  hm_attendant: L({ head: "square", hw: 296, hh: 332, hair: "side", mous: "trimmed", nose: "point", skin: "#A56C46",
    top: "shirt", topC: "#2F8F86", trim: "#F2F2EA", lower: "pants", lowerC: "#2C3340", feet: "shoe", footC: "#20181A", height: 1.74 }),
  hm_officer: L({ head: "square", hw: 300, hh: 332, hair: "short", mous: "trimmed", hat: "cap", hatC: "#9A875A", nose: "bulb", skin: "#A86A46",
    top: "shirt", topC: "#A8925F", trim: "#3A2E1E", lower: "pants", lowerC: "#A8925F", feet: "boot", footC: "#2E2016", sw: 188, height: 1.76 }),
  // present-day villagers (single actors and the "village" crowd)
  hm_vm1: L({ head: "square", hw: 292, hh: 330, hair: "short", mous: "walrus", nose: "bulb", skin: "#A56C46",
    top: "shirt", topC: "#C86A3A", trim: "#F2E8CC", lower: "saree", lowerC: "#2C4A6E", shawl: "#E3A91F", height: 1.7 }),
  hm_vm2: L({ head: "long", hw: 286, hh: 338, hair: "side", hairC: "#B9B4AA", browC: "#B9B4AA", mous: "thin", nose: "point", skin: "#8F5A38",
    top: "check", topC: "#4FA545", trim: "#F4F0E0", lower: "pants", lowerC: "#35588C", height: 1.72 }),
  hm_vm3: L({ head: "round", hw: 300, hh: 320, hair: "short", nose: "button", skin: "#B87C55",
    top: "stripe", topC: "#D9443A", trim: "#F8E4B8", lower: "pants", lowerC: "#2C4A8E", height: 1.7 }),
  hm_vw1: L({ sari: true, head: "round", hw: 296, hh: 318, hair: "bun", plain: true, lash: true, bindi: true, earring: "stud", nose: "button", skin: "#A86A46",
    top: "saree", topC: "#C9861F", lower: "saree", lowerC: "#3E7A4A", trim: "#8E2F3C", sleeve: "short", bangle: "#2E6B8F", sw: 142, hipW: 142, height: 1.57 }),
  hm_vw2: L({ sari: true, head: "oval", hw: 290, hh: 320, hair: "bun", hairC: "#C9C4BA", browC: "#B9B4AA", plain: true, hat: "veil", hatC: "#4FB0D8", lash: true, nose: "point", skin: "#8F5A38",
    top: "saree", topC: "#8A4FB0", lower: "saree", lowerC: "#4FB0D8", trim: "#A82F55", sleeve: "short", sw: 138, hipW: 132, height: 1.52 }),
  hm_vw3: L({ sari: true, head: "long", hw: 286, hh: 326, hair: "braid", lash: true, bindi: true, earring: "jhumka", nose: "button", skin: "#BC8058",
    top: "saree", topC: "#2E7D4F", trim: "#F2D24A", sleeve: "short", lower: "saree", lowerC: "#C2417A", sw: 138, hipW: 134, height: 1.6 }),
  hm_nurse: L({ sari: true, head: "oval", hw: 292, hh: 322, hair: "bun", plain: true, lash: true, bindi: true, earring: "stud", nose: "button", skin: "#B0734C",
    top: "saree", topC: "#BDE6F4", lower: "saree", lowerC: "#BDE6F4", trim: "#1B6FA8", sleeve: "short", sw: 140, hipW: 132, height: 1.6 }),
});

// random townspeople for crowds
const SKINS = ["#C98B5E", "#B0714A", "#D29A70", "#9C6240", "#C4825A"];
const TOPS = ["#E4264F", "#F59B22", "#2E8B57", "#2E7FC1", "#8E3FB0", "#F4C430", "#1F8F8A", "#F2EBD8", "#D9342B"];
export function townsperson(i) {
  const r = (n) => Math.abs(Math.sin(i * 91.7 + n * 13.3) * 43758.5) % 1;
  const woman = r(1) < 0.46, c = TOPS[Math.floor(r(2) * TOPS.length)], c2 = TOPS[Math.floor(r(3) * TOPS.length)];
  const skin = SKINS[Math.floor(r(4) * SKINS.length)], head = ["oval", "round", "square", "long", "pear"][Math.floor(r(5) * 5)];
  return woman
    ? L({ sari: true, head, skin, hw: 295, hh: 318, hair: r(6) < 0.5 ? "bun" : "braid", hat: r(7) < 0.3 ? "veil" : null, hatC: c, lash: true, bindi: true, earring: "jhumka", nose: "button", top: "saree", topC: c2, lower: "saree", lowerC: c, sleeve: "short", bangle: c2, sw: 142, hipW: 140, height: 1.58 + r(8) * 0.12 })
    : L({ head, skin, hair: ["short", "topknot", "bald", "side"][Math.floor(r(6) * 4)], mous: r(7) < 0.6 ? ["thin", "walrus", "droop"][Math.floor(r(9) * 3)] : null, hat: r(10) < 0.35 ? "turban" : null, hatC: c2, nose: ["bulb", "point", "hook", "button"][Math.floor(r(11) * 4)], top: r(12) < 0.4 ? "bare" : "kurta", topC: c, sleeve: r(12) < 0.4 ? "none" : "long", lowerC: r(13) < 0.6 ? "#F6EFDC" : c2, shawl: r(14) < 0.4 ? c2 : null, belly: r(15) < 0.3 ? 20 : 0, height: 1.66 + r(8) * 0.16 });
}

export const VILLAGERS = ["hm_vm1", "hm_vw1", "hm_vm2", "hm_vw3", "hm_vm3", "hm_vw2"];

// ------------------------------------------------------------------ this film's cast as black-ink doodles
const K = "#151515", W = "#FFFFFF";
const FACE_INK = { skin: "#ECE6D9", browC: K, cheeks: false, eyeR: 0.08, mouthS: 0.9 };
// face: hair, glasses, hat. wear: clothes when the whole figure is black and white
export const INK_CAST = {
  hm_ma: { face: { hairC: K }, wear: { topC: K, lowerC: W, trim: K, bangle: W } },
  hm_bapa: { face: { hairC: K, mous: "thin" }, wear: { topC: K, trim: W, lowerC: W, shawl: W } },
  hm_jhia: { face: { hairC: K, eyeR: 0.092 }, wear: { topC: W, trim: K, lowerC: K, bangle: W } },
  hm_padosi: { face: { hairC: W }, wear: { topC: W, trim: K, lowerC: W, shawl: K } },
  hm_doctor: { face: { hairC: K, glasses: K }, wear: { topC: W, trim: W, lowerC: K, footC: K } },
  hm_attendant: { face: { hairC: K }, wear: { topC: W, trim: K, lowerC: K, footC: K } },
  hm_officer: { face: { hatC: K }, wear: { topC: W, trim: K, lowerC: K, footC: K } },
  hm_nurse: { face: { hairC: K }, wear: { topC: W, trim: K, lowerC: W } },
  hm_vm1: { face: { hairC: K, hat: null }, wear: { topC: W, trim: K, lowerC: K, shawl: K } },
  hm_vm2: { face: { hairC: W, glasses: K }, wear: { topC: K, trim: W, lowerC: W } },
  hm_vm3: { face: { hairC: K, hair: "curly", beard: "full" }, wear: { top: "stripe", topC: W, trim: K, lowerC: K } },
  hm_vw1: { face: { hairC: K }, wear: { topC: W, lowerC: K, trim: W, bangle: W } },
  hm_vw2: { face: { hairC: W }, wear: { topC: K, lowerC: W, trim: K, hatC: W } },
  hm_vw3: { face: { hairC: K }, wear: { topC: W, lowerC: W, trim: K } },
};
export const inkLook = (id, base, mode = "full") => ({ ...base, ...FACE_INK, ...INK_CAST[id].face, ...(mode === "full" ? INK_CAST[id].wear : {}), ink: mode });
export const COLOUR_CAST = Object.fromEntries(Object.keys(INK_CAST).map((id) => [id, LOOKS[id]]));
export const CAST_STYLE = "head";   // "full" | "head" (ink face, coloured clothes) | "colour"
if (CAST_STYLE !== "colour") for (const id of Object.keys(INK_CAST)) LOOKS[id] = inkLook(id, COLOUR_CAST[id], CAST_STYLE);
