// Katoon Original identity for three.js + Remotion shorts (values mirror ../identity.json; change both together).
// Copy this file and RangoliWipe.tsx into src/videos/<slug>/, and the font into public/<slug>/fonts/:
//   cp ~/.claude/skills/_katoon_original/fonts/Baloo2-ExtraBold.ttf public/<slug>/fonts/
// Then: useKatoonFont("<slug>") once in the root component, KATOON.font for captions / end card,
// new InkPass(scene, cam, { ...KATOON.ink, distNear: 4, distFar: 80, ... }) instead of the navy ink.
import React from "react";
import { cancelRender, continueRender, delayRender, staticFile } from "remotion";

export const KATOON = {
  font: "'KatoonBaloo', 'Arial Rounded MT Bold', sans-serif",
  ink: { color: "#0E3B43", widthNear: 2.8, widthFar: 1.4 },   // deep peacock teal (the reference ink is warm plum: never maroon/plum)
  palette: { saffron: "#F28C28", turmeric: "#F2C230", teal: "#0F8B8D", blue: "#1C5ED6", pink: "#E0218A", green: "#2C8C50", indigo: "#2E2A6B" },
  caption: { fill: "#FFFFFF", stroke: "#10313A", key: "#FFC83A", size: "8.6vw", strokeW: "1.5vw", top: "66.5%" },
  card: { titleFill: "#F28C28", titleStroke: "#10313A", pillBg: "#0F8B8D", pillText: "#FFFFFF" },
} as const;

/** Holds the render until Baloo 2 ExtraBold is loaded from public/<slug>/fonts/. */
export const useKatoonFont = (slug: string) => {
  const [hold] = React.useState(() => delayRender("katoon font", { timeoutInMilliseconds: 60000 }));
  React.useEffect(() => {
    const ff = new FontFace("KatoonBaloo", `url(${staticFile(`${slug}/fonts/Baloo2-ExtraBold.ttf`)}) format('truetype')`, { weight: "800" });
    ff.load().then((x) => { document.fonts.add(x); return document.fonts.ready; }).then(() => continueRender(hold)).catch((e) => cancelRender(e));
  }, [hold, slug]);
};

/** Caption style; key = true for the hero noun or number of the line. */
export const katoonCaption = (key: boolean): React.CSSProperties => ({
  position: "absolute", left: "4%", right: "4%", top: KATOON.caption.top, textAlign: "center", fontFamily: KATOON.font, fontWeight: 800,
  fontSize: KATOON.caption.size, lineHeight: 1.1, color: key ? KATOON.caption.key : KATOON.caption.fill,
  WebkitTextStroke: `${KATOON.caption.strokeW} ${KATOON.caption.stroke}`, paintOrder: "stroke fill", textShadow: "0 0.5vw 1vw rgba(0,0,0,0.5)",
});
