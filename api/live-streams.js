// GET /api/live-streams
// Finds the current live video for each Live News channel. Same logic as
// scripts/fetch_live_streams.py, but run on Vercel (GitHub's servers are blocked
// by YouTube). Vercel's CDN caches the answer for 30 minutes, so YouTube is asked
// at most about twice an hour no matter how many people visit.

const CHANNELS = {
  "BBC": "UC16niRr50-MSBwiO3YDb3RA",
  "AL JAZEERA": "UCNye-wNBqNL5ZzHSJj3l8Bg",
  "NBC": "UCeY0bbntWzzVIaj2z3QigXg",
  "ABC": "UCBi2mrWuNuyYy4gbM6fU18Q",
  "REUTERS": "UChqUTb7kYRX8-EiaN3XFrSQ",
  "SKY NEWS": "UCkFclpi8U9VJjfxLYoms7Aw",
  "FRANCE 24": "UCCCPCZNChQdGa9EkATeye4g",
  "INDIA TV": "UCt4t-jeY85JegMlZ-E5UWtA",
  "BLOOMBERG": "UCIALMKvObZNtJ6AmdCLP7Lg",
  "FOX": "UCJg9wBPyKMNA5sRDnvzmkdg",
  "🔴 ME CAMS": "UCper-NWj8xdXacSpFtF4Mgg",
  "🔵 UA CAMS": "UCzpQxPIFPy4PgpULtRsE-nA",
};

const HEADERS = {
  "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
  "Accept-Language": "en-US,en;q=0.9",
  "Cookie": "CONSENT=YES+1",
};

async function page(url) {
  const r = await fetch(url, { headers: HEADERS, signal: AbortSignal.timeout(8000) });
  if (!r.ok) throw new Error(`HTTP ${r.status}`);
  return r.text();
}

async function liveVideo(channelId) {
  const html = await page(`https://www.youtube.com/channel/${channelId}/live`);
  const m = html.match(/<link rel="canonical" href="https:\/\/www\.youtube\.com\/watch\?v=([\w-]{11})"/);
  if (!m) return null;
  const watch = await page(`https://www.youtube.com/watch?v=${m[1]}`);
  return watch.includes('"isLiveNow":true') && watch.includes('"playableInEmbed":true') ? m[1] : null;
}

export default async function handler(req, res) {
  const entries = await Promise.all(
    Object.entries(CHANNELS).map(async ([name, id]) => {
      try { return [name, await liveVideo(id)]; } catch { return [name, null]; }
    })
  );
  const streams = Object.fromEntries(entries.filter(([, v]) => v));
  const found = Object.keys(streams).length;
  // Cache good answers for 30 min; cache an empty answer only briefly so it retries soon.
  res.setHeader("Cache-Control", found
    ? "public, s-maxage=1800, stale-while-revalidate=3600"
    : "public, s-maxage=120");
  res.setHeader("Content-Type", "application/json; charset=utf-8");
  res.status(200).send(JSON.stringify({ generated_utc: new Date().toISOString(), streams }));
}
