// Paste as the function of mcp__plugin_playwright_playwright__browser_evaluate after navigating to any
// https://www.youtube.com/results?search_query=funny page. sp=EgQIAxAB = videos uploaded this week (EgQIBBAB = this month).
// Returns per-query [title, views, age, channel]. Rank by views / age, ignore kids-channel spam and politics.
async () => {
  const qs = ['funny', 'funny animals', 'funny fails', 'funny news', 'funny cartoon animation', 'weird history funny', 'hilarious true story', 'caught on camera', 'unbelievable facts', 'stupid criminals funny', 'animal facts shorts', 'science facts shorts'];
  const out = {};
  for (const q of qs) {
    const t = await (await fetch('https://www.youtube.com/results?search_query=' + encodeURIComponent(q) + '&sp=EgQIAxAB')).text();
    const m = t.match(/var ytInitialData = (\{.*?\});<\/script>/s);
    if (!m) { out[q] = 'noparse'; continue; }
    const vids = [];
    const walk = (o) => {
      if (!o || typeof o !== 'object') return;
      if (o.videoRenderer) { const v = o.videoRenderer; vids.push([v.title?.runs?.[0]?.text, v.viewCountText?.simpleText || v.viewCountText?.runs?.[0]?.text, v.publishedTimeText?.simpleText, v.ownerText?.runs?.[0]?.text]); return; }
      for (const k in o) walk(o[k]);
    };
    walk(JSON.parse(m[1]));
    out[q] = vids.slice(0, 14);
  }
  return JSON.stringify(out);
}
