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

// ---- shared bases for the Laxmi-Jagannath film
// the poem's brothers wear the approved deity bodies (riderJ dark blue, riderB white); skin colours never change
const JAG = { head: "round", hw: 308, hh: 318, hair: "long", skin: "#33304F", hairC: "#100C18", browC: "#0B0812", nose: "button", eyeR: 0.165, earring: "ring", tilak: true };
const BAL = { head: "round", hw: 308, hh: 318, hair: "long", skin: "#F4E4D2", hairC: "#1B130F", nose: "button", eyeR: 0.165, earring: "ring", tilak: true };
// the boys: big head, short legs, small hands
const BOY = { legL: 250, torsoL: 170, sw: 130, hipW: 118, armL: 235, legT: 27, armT: 24, hw: 326, hh: 316, eyeR: 0.172, cheeks: true, noseS: 0.8, top: "bare", sleeve: "none", feet: "bare", earring: null, tilak: true };
// Lakshmi's face and build, shared by every one of her forms so the viewer always knows her
const LAK = { head: "round", hw: 296, hh: 314, nose: "button", noseS: 0.85, lash: true, cheeks: true, eyeR: 0.158, legL: 300, torsoL: 208, sw: 134, hipW: 128, armL: 240, armT: 25, legT: 27, skin: "#F2B05A", hairC: "#1A110E" };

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
  // ======================================================== Laxmi-Jagannath Untold
  // ---- speakers
  shandilya: L({ head: "long", hw: 272, hh: 352, hair: "topknot", hairC: "#4A423C", browC: "#4A423C", browW: 14, mous: "thin", mousC: "#4A423C", tilak: "sandal", nose: "point", noseS: 1.05, skin: "#B88358",
    top: "bare", sleeve: "none", marks: true, lowerC: "#FBF8EE", trim: "#B2352A", shawl: "#F7F3E8", beads: 1, sw: 142, hipW: 112, legT: 26, armT: 25, armL: 258, torsoL: 240, lid: 0.22, height: 1.74 }),
  shandilya_wife: L({ head: "oval", hw: 286, hh: 322, hair: "bun", hairC: "#2A1E1A", bindi: true, sindoor: true, lash: true, nose: "point", noseS: 0.75, skin: "#B9805A", top: "saree", topC: "#7A2432",
    lower: "saree", lowerC: "#C79A3A", trim: "#7A2432", sleeve: "short", bangle: "#C6202B", beads: 1, sw: 140, hipW: 136, height: 1.6, eyeR: 0.155, armT: 25 }),
  shandilya_son: L({ head: "round", hw: 300, hh: 322, hair: "topknot", hairC: "#1E1512", tilak: "sandal", nose: "button", noseS: 0.9, skin: "#B88358", top: "bare", sleeve: "none", lowerC: "#F6F0DE", trim: "#B2352A",
    sw: 150, hipW: 118, torsoL: 232, armL: 252, legT: 27, armT: 26, eyeR: 0.15, height: 1.7 }),
  sveta: L({ head: "round", hw: 304, hh: 322, hair: "short", hairC: "#2A201C", cheeks: true, hat: "crown", hatC: "#6FA8DC", earring: "stud", nose: "bulb", noseS: 0.95, skin: "#D3A074",
    top: "silk", topC: "#FFFDF6", trim: "#E8C86A", lower: "dhoti", lowerC: "#FFFFFF", sash: "#E8C86A", drape: "#FFFFFF", necklace: true, pendant: "#FFF6E4", bangle: "#F4C02C", feet: "juti", footC: "#E8D9A8", belly: 8, height: 1.8, eyeR: 0.155 }),
  shriya: L({ head: "pear", hw: 296, hh: 316, hair: "bun", hairC: "#241812", bindi: true, lash: true, nose: "button", noseS: 0.9, skin: "#A06A45", top: "saree", topC: "#D9C9A8",
    lower: "saree", lowerC: "#4F6D8F", trim: "#D8CDB0", sleeve: "short", sw: 138, hipW: 134, height: 1.58, eyeR: 0.155, armT: 25 }),
  shriya_rich: L({ head: "pear", hw: 296, hh: 316, hair: "bun", hairC: "#241812", flowers: true, bindi: true, lash: true, earring: "jhumka", nose: "button", noseS: 0.9, skin: "#A06A45", top: "saree", topC: "#2F7D5B",
    lower: "saree", lowerC: "#B3263A", trim: "#F4C02C", borderW: 34, gems: "#FFE08A", sleeve: "short", necklace: true, pendant: "#E4264F", bangle: "#F4C02C", sw: 138, hipW: 134, height: 1.58, eyeR: 0.155, armT: 25 }),
  tulasi: L({ head: "oval", hw: 290, hh: 326, hair: "bun", hairC: "#2E241F", bindi: true, lash: true, earring: "stud", nose: "point", noseS: 0.8, skin: "#C08258", top: "saree", topC: "#2A6F8F",
    lower: "saree", lowerC: "#FBF8EF", trim: "#2A6F8F", borderW: 22, sleeve: "short", bangle: "#F4C02C", sw: 140, hipW: 134, height: 1.62, eyeR: 0.152, armT: 25 }),
  indradyumna: L({ head: "long", hw: 284, hh: 350, hair: "short", hairC: "#BDB8AE", browC: "#BDB8AE", browW: 18, beard: "full", beardC: "#BDB8AE", tilak: true, hat: "circlet", hatC: "#E4264F", earring: "stud", nose: "bulb", noseS: 1.1, skin: "#B07A52",
    top: "bare", sleeve: "none", lowerC: "#F59A23", trim: "#B2352A", drape: "#E8761C", necklace: true, pendant: "#C58A4E", armlet: true, belly: 10, lid: 0.3, height: 1.78 }),
  // ---- deities (they act and never speak; every one keeps a calm and a happy face that works)
  lakshmi: L({ ...LAK, hair: "long", hat: "kirita", earring: "jhumka", bindi: true, top: "saree", topC: "#E8A317", lower: "saree", lowerC: "#F28C1C", trim: "#FFE066", gems: "#E4264F", borderW: 26,
    sleeve: "short", necklace: true, pendant: "#E4264F", bangle: "#F4C02C", halo: "#FFE9A8", aura: { r: 300, k: 0.28 }, height: 1.52,
    stance: { armN: [206, 56, "boon", 1], armF: [168, -92, "hold", -1, "lotus", -0.12], farFront: true, front: { armN: [112, 96, "boon", 1], armF: [126, -84, "hold", -1, "lotus", -0.08] } } }),
  lakshmi_lute: L({ ...LAK, hair: "long", hat: "kirita", earring: "jhumka", bindi: true, top: "saree", topC: "#E8A317", lower: "saree", lowerC: "#F28C1C", trim: "#FFE066", gems: "#E4264F", borderW: 26,
    sleeve: "short", necklace: true, pendant: "#E4264F", bangle: "#F4C02C", halo: "#FFE9A8", aura: { r: 300, k: 0.28 }, height: 1.52,
    stance: { armN: [168, -26, "hold", 1, "veena", -0.52], armF: [50, -118, "hold", -1], farFront: true, front: { armN: [40, -40, "hold", 1, "veena", -0.3], armF: [-10, -110, "hold", -1] } } }),
  lakshmi_cook: L({ ...LAK, hair: "bun", flowers: true, earring: "jhumka", bindi: true, top: "saree", topC: "#F4B52E", lower: "saree", lowerC: "#EE7B1E", trim: "#FFD23B", borderW: 24,
    sleeve: "short", garland: ["#FFFDF2", "#F28BAE"], bangle: "#F4C02C", anklet: true, height: 1.52,
    stance: { armN: [196, -74, "hold", 1, "ladle", 0.36] } }),
  lakshmi_plain: L({ ...LAK, hair: "bun", top: "saree", topC: "#FBF8EF", lower: "saree", lowerC: "#FBF8EF", trim: "#E8E0CC", sleeve: "short", height: 1.52 }),
  lakshmi_oldwoman: L({ ...LAK, skin: "#D9A56C", hair: "bun", hairC: "#E4E0D6", browC: "#BFB8AA", hat: "veil", hatC: "#FBF8EF", top: "saree", topC: "#FBF8EF", lower: "saree", lowerC: "#FBF8EF", trim: "#E8E0CC",
    sleeve: "short", age: 2, lid: 0.3, legL: 290, torsoL: 196, height: 1.45, stance: { lean: 0.24, armN: [168, -152, "hold", 1, "stick", 0.08] } }),
  yama: L({ head: "square", hw: 330, hh: 336, hair: "long", hairC: "#0F0D14", browC: "#0B0910", browW: 22, mous: "walrus", mousC: "#0F0D14", hat: "darkcrown", crownC: "#2E2638", earring: "ring", nose: "hook", noseS: 1.0, skin: "#56667E",
    top: "bare", sleeve: "none", armlet: true, bangle: "#F4C02C", necklace: true, pendant: "#C8342C", lowerC: "#8E1F2B", trim: "#F4C02C", sash: "#2E2638", cape: "#2A2338", legL: 270, torsoL: 214, sw: 214, hipW: 150, armT: 34, legT: 34,
    lid: 0.25, feet: "bare", height: 2.6, stance: { armN: [250, -100, "hold", 1, "danda", 0], front: { armN: [150, -110, "hold", 1, "danda", 0] } } }),
  markandeya: L({ head: "long", hw: 262, hh: 350, hair: "jata", hairC: "#CFC9BD", browC: "#EFEDE6", browW: 18, beard: "long", beardC: "#F0EDE6", tilak: "ash", nose: "hook", noseS: 1.0, skin: "#A06E4A", top: "bare", sleeve: "none", ribs: true,
    lowerC: "#E8A34A", trim: "#9A5A22", dhotiLen: 0.32, dhotiShort: 40, beads: 3, sw: 118, hipW: 90, armT: 20, legT: 22, armL: 250, legL: 318, torsoL: 224, neckT: 36, age: 2, lid: 0.35, height: 1.62, stance: { lean: 0.05 } }),
  narasimha: L({ head: "round", hw: 330, hh: 330, hair: "mane", hairC: "#FFB62E", browC: "#E08A12", browW: 20, lion: true, nose: "none", earring: "ring", skin: "#DDF1F7", gloss: true, top: "bare", sleeve: "none", armlet: true, bangle: "#F4C02C",
    necklace: true, pendant: "#E4264F", lowerC: "#F0702B", trim: "#F4C02C", sash: "#F4C02C", legL: 300, torsoL: 226, sw: 200, hipW: 150, eyeR: 0.16, feet: "bare", height: 2.0, stance: { legs: "sit" } }),
  nilamadhava: L({ head: "round", hw: 300, hh: 318, hair: "long", hairC: "#10101E", hat: "kireetam", hatC: "#E4264F", earring: "ring", tilak: true, nose: "button", skin: "#3F66B8", gloss: true, halo: "#FFE9A8", haloR: 0.84,
    top: "bare", sleeve: "none", armlet: true, bangle: "#F4C02C", necklace: true, pendant: "#E4264F", garland: true, lowerC: "#F2C230", trim: "#C8342C", sash: "#C8342C", legL: 250, torsoL: 205, sw: 190, hipW: 140,
    feet: "bare", height: 1.9, pedestal: { h: 88, c: "#C9CCD6" },
    extra: [["N", [-130, 70, "hold", 1, "conch", 0], [118, 150, "hold", 1, "conch", 0]], ["F", [156, 140, "hold", -1, "discus", 0], [118, 150, "hold", -1, "discus", 0]]],
    stance: { armN: [150, -192, "hold", 1, "mace", 0], armF: [190, -120, "hold", -1, "lotus", 0.05], front: { armN: [120, -150, "hold", 1, "mace", 0], armF: [120, -150, "hold", -1, "lotus", 0.05] } } }),
  // ---- the poem's brothers (silent): the approved deity bodies in other clothes
  jagannath_prince: L({ ...JAG, hat: "circlet", hatC: "#E4264F", top: "bare", sleeve: "none", armlet: true, bangle: "#F4C02C", necklace: true, pendant: "#2E8B57", lowerC: "#3F7A45", trim: "#C9A24A", dhotiLen: 0.34, dhotiShort: 30,
    sash: "#8A5B2E", quiver: "#6B4226", feet: "bare", height: 1.8, stance: { armN: [226, -96, "hold", 1, "bow", 0.1], front: { armN: [112, -96, "hold", 1, "bow", 0.1] } } }),
  balabhadra_prince: L({ ...BAL, hat: "circlet", hatC: "#2A5DB0", top: "bare", sleeve: "none", armlet: true, bangle: "#F4C02C", necklace: true, pendant: "#2A5DB0", lowerC: "#B07A3A", trim: "#8A5B2E", dhotiLen: 0.34, dhotiShort: 30,
    sash: "#2A5DB0", quiver: "#6B4226", feet: "bare", height: 1.82, stance: { armN: [226, -96, "hold", 1, "bow", 0.1], front: { armN: [112, -96, "hold", 1, "bow", 0.1] } } }),
  jagannath_beggar: L({ ...JAG, hair: "wavy", tilak: false, earring: null, top: "bare", sleeve: "none", lowerC: "#C9BFA6", trim: "#5A4A3A", dhotiLen: 0.40, dhotiShort: 20, shawl: "#8A7F6A", torn: true, soot: true, feet: "bare", height: 1.8,
    stance: { armF: [150, -60, "hold", -1, "umbrellaBroken", 0.12], front: { armF: [70, -70, "hold", -1, "umbrellaBroken", 0.3] } } }),
  balabhadra_beggar: L({ ...BAL, hair: "wavy", tilak: false, earring: null, top: "bare", sleeve: "none", lowerC: "#C9BFA6", trim: "#5A4A3A", dhotiLen: 0.40, dhotiShort: 20, shawl: "#8A7F6A", torn: true, feet: "bare", height: 1.82,
    stance: { armF: [150, -60, "hold", -1, "umbrellaBroken", 0.12], front: { armF: [70, -70, "hold", -1, "umbrellaBroken", 0.3] } } }),
  jagannath_silk: L({ ...JAG, top: "silk", topC: "#F6D24A", trim: "#C8342C", lowerC: "#F2C230", sash: "#C8342C", necklace: true, pendant: "#2E8B57", garland: ["#FFFDF2", "#F28BAE"], bangle: "#F4C02C", feet: "bare", height: 1.8 }),
  balabhadra_silk: L({ ...BAL, top: "silk", topC: "#F8DA5A", trim: "#2A5DB0", lowerC: "#F6D040", sash: "#2A5DB0", necklace: true, pendant: "#2A5DB0", garland: ["#FFFDF2", "#F28BAE"], bangle: "#F4C02C", feet: "bare", height: 1.82 }),
  jagannath_boy: L({ ...JAG, ...BOY, hair: "curly", lowerC: "#F2C230", trim: "#C8342C", dhotiLen: 0.3, sash: "#C8342C", beads: 1, height: 1.18 }),
  balabhadra_boy: L({ ...BAL, ...BOY, hair: "topknot", lowerC: "#2A5DB0", trim: "#F4C02C", dhotiLen: 0.3, sash: "#2A5DB0", beads: 1, height: 1.28 }),
  // ---- silent humans
  cook_old: L({ head: "round", hw: 300, hh: 320, hair: "bald", hairC: "#E4E0D6", browC: "#D8D3C7", mous: "walrus", mousC: "#E4E0D6", hat: "gamcha", hatC: "#F1E8D2", tilak: "sandal", nose: "bulb", noseS: 1.1, skin: "#8F5A38",
    top: "bare", sleeve: "none", lowerC: "#F1E8D2", trim: "#7A3B1E", dhotiLen: 0.3, dhotiShort: 44, shawl: "#D8442F", belly: 30, sw: 170, hipW: 140, legT: 29, armT: 29, age: 1, height: 1.62 }),
  cook_young: L({ head: "oval", hw: 296, hh: 330, hair: "short", hat: "gamcha", hatC: "#D8442F", maskCloth: "#F4F0E6", tilak: "sandal", nose: "bulb", skin: "#A06A45", top: "bare", sleeve: "none", lowerC: "#F6F0DE", trim: "#7A3B1E",
    dhotiLen: 0.3, dhotiShort: 44, sash: "#D8442F", sw: 178, hipW: 128, legT: 29, armT: 29, height: 1.72 }),
  crone: L({ head: "pear", hw: 300, hh: 320, hair: "short", hat: "veil", hatC: "#FBF8EF", hairC: "#D8D3C7", browC: "#CFC9BD", bindi: false, nose: "bulb", noseS: 1.1, skin: "#B07A55", top: "saree", topC: "#FBF8EF", lower: "saree", lowerC: "#FBF8EF", trim: "#E6E0D2", borderW: 8,
    sleeve: "short", sw: 130, hipW: 128, legL: 295, torsoL: 205, age: 2, lid: 0.3, eyeR: 0.15, height: 1.5, stance: { lean: 0.1 } }),
  daughter_in_law: L({ head: "round", hw: 292, hh: 316, hair: "bun", hat: "veil", hatC: "#2E8B57", bindi: true, lash: true, earring: "jhumka", cheeks: true, nose: "button", skin: "#B87A52", top: "saree", topC: "#C8342C",
    lower: "saree", lowerC: "#2E8B57", trim: "#F4C02C", sleeve: "short", bangle: "#F4C02C", sw: 138, hipW: 134, eyeR: 0.155, armT: 25, height: 1.58 }),
  jara: L({ head: "square", hw: 300, hh: 335, hair: "curly", hairC: "#171110", hat: "headband", hatC: "#8A4B22", feather: "#E4264F", beard: "stubble", earring: "stud", nose: "bulb", skin: "#7A4B2E", top: "bare", sleeve: "none",
    lowerC: "#B07A3A", trim: "#5A3620", dhotiLen: 0.3, dhotiShort: 44, sash: "#6B4226", beads: 2, quiver: "#6B4226", sw: 180, hipW: 128, legT: 29, armT: 29, feet: "bare", height: 1.7,
    stance: { armN: [226, -96, "hold", 1, "bow", 0.1], front: { armN: [112, -96, "hold", 1, "bow", 0.1] } } }),
  cowherd_woman: L({ head: "round", hw: 294, hh: 318, hair: "braid", hairC: "#1E1512", bindi: true, lash: true, earring: "stud", nose: "button", skin: "#B97F55", top: "saree", topC: "#2E5B3A", lower: "saree", lowerC: "#D9542B",
    check: "#FFF1D0", trim: "#6B2A14", sleeve: "short", bangle: "#E4264F", sw: 142, hipW: 140, eyeR: 0.155, armT: 25, height: 1.6 }),
  mili_mother: L({ head: "round", hw: 304, hh: 314, hair: "braid", hairC: "#1E1512", bindi: true, lash: true, cheeks: true, nose: "button", noseS: 0.85, skin: "#C98B62", top: "saree", topC: "#FF6B57", lower: "saree", lowerC: "#2E7FC1",
    trim: "#FFD23B", sleeve: "short", bangle: "#FFD23B", sw: 140, hipW: 136, eyeR: 0.16, armT: 25, height: 1.62 }),
  courier: L({ head: "oval", hw: 286, hh: 336, hair: "short", mous: "thin", hat: "turban", hatC: "#B8332C", plume: "#F6F0DE", nose: "button", skin: "#A56E48", top: "tunic", topC: "#8A2432", gown: "#8A2432", gownLen: 0.92, trim: "#E3A91F",
    sash: "#E3A91F", lower: "pants", lowerC: "#E8DCC0", feet: "juti", footC: "#B4551F", satchel: "#7A4A26", sw: 168, hipW: 120, legT: 28, height: 1.74 }),
};

// random townspeople for crowds
const SKINS = ["#C98B5E", "#B0714A", "#D29A70", "#9C6240", "#C4825A"];
const TOPS = ["#E4264F", "#F59B22", "#2E8B57", "#2E7FC1", "#8E3FB0", "#F4C430", "#1F8F8A", "#F2EBD8", "#D9342B"];
export function townsperson(i) {
  const r = (n) => Math.abs(Math.sin(i * 91.7 + n * 13.3) * 43758.5) % 1;
  const woman = r(1) < 0.46, c = TOPS[Math.floor(r(2) * TOPS.length)], c2 = TOPS[Math.floor(r(3) * TOPS.length)];
  const skin = SKINS[Math.floor(r(4) * SKINS.length)], head = ["oval", "round", "square", "long", "pear"][Math.floor(r(5) * 5)];
  return woman
    ? L({ head, skin, hw: 295, hh: 318, hair: r(6) < 0.5 ? "bun" : "braid", hat: r(7) < 0.3 ? "veil" : null, hatC: c, lash: true, bindi: true, earring: "jhumka", nose: "button", top: "saree", topC: c2, lower: "saree", lowerC: c, sleeve: "short", bangle: c2, sw: 142, hipW: 140, height: 1.58 + r(8) * 0.12 })
    : L({ head, skin, hair: ["short", "topknot", "bald", "side"][Math.floor(r(6) * 4)], mous: r(7) < 0.6 ? ["thin", "walrus", "droop"][Math.floor(r(9) * 3)] : null, hat: r(10) < 0.35 ? "turban" : null, hatC: c2, nose: ["bulb", "point", "hook", "button"][Math.floor(r(11) * 4)], top: r(12) < 0.4 ? "bare" : "kurta", topC: c, sleeve: r(12) < 0.4 ? "none" : "long", lowerC: r(13) < 0.6 ? "#F6EFDC" : c2, shawl: r(14) < 0.4 ? c2 : null, belly: r(15) < 0.3 ? 20 : 0, height: 1.66 + r(8) * 0.16 });
}
