import { staticFile } from "remotion";
/** ToonStudio cast renders (transparent PNG, 900 x 1248, feet at the bottom edge) used as character cards */
export const SPRITES: Record<string, HTMLImageElement> = {};
const SPRITE_NAMES = ["chintu_scared", "chintu_happy", "munni_point", "munni_neutral"];
export const loadSprites = () => Promise.all(SPRITE_NAMES.map((n) => new Promise<void>((res) => {
  const im = new Image(); im.onload = () => { SPRITES[n] = im; res(); }; im.onerror = () => res(); im.src = staticFile(`ants/sprites/${n}.png`);
})));
