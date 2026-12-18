<p align="center"><img src="banner.svg" alt="way2deep: an 8-bit dive from the ocean surface to the abyss" width="100%"></p>

# way2deep.xyz

This is the personal site of Deep Snehal Patel, a Digital Content Analyst at Colgate-Palmolive. Before that, Deep spent four years as a business analyst on warehouse management and EDI systems. The site is built as an 8-bit ocean dive. You start on the surface, and each section you scroll to sits a little deeper, until you reach the contact page at 120 meters.

**Live:** [way2deep.xyz](https://way2deep.xyz) · [LinkedIn](https://linkedin.com/in/dspatel00) · [GitHub](https://github.com/reallydeep)

## What's on the page

**The dive itself.** Seven sections, each at its own depth:

| Depth | Section | What you'll find |
|---|---|---|
| 0 m | Surface | Name plate, sailboat, skyline, seagulls, leaping dolphins, XRP tokens raining from the clouds |
| 10 m | About | Bio, stats and an ID card, with sardine schools and a sea turtle passing by |
| 25 m | Skills Reef | A treasure chest that opens to show skills, plus power-level bars and the reef fish you'd expect at that depth |
| 50 m | Experience Wreck | Work history pinned to a sunken ship, from Colgate-Palmolive back to Rutgers. Click a plaque for details |
| 65 m | Hobbies | Travel polaroids (click to enlarge), a sand floor with stingrays and hermit crabs |
| 80 m | Projects | Project cards in the twilight zone, with a manta ray and squid |
| 120 m | Contact | Email, LinkedIn, GitHub and resume, with anglerfish in the dark |

A depth gauge on the left fills as you scroll, and the minimap on the right jumps to any section. On phones, a bottom toolbar replaces both.

All the creatures are hand-built pixel art. Each one lives at a depth where it would actually be found, and every swimmer faces the direction it moves.

**Live widgets.** The dock at the bottom of the screen holds five panels that open and close on click:

- **Live News**: 10 live news channels (BBC, Al Jazeera, Reuters, Bloomberg and others) plus Middle East and Ukraine live cams, all streamed through YouTube.
- **OSINT Feed**: recent conflict-related posts gathered from public Telegram channels.
- **Market**: stock indices for the US, Japan, India, China and the UK, plus the top crypto coins.
- **War Probability**: a risk score for the Iran and Israel conflict. Two of its eight signals are live news data; the other six are simulated, and the panel says so.
- **Deep's Mix**: an embedded Spotify playlist.

## How it works

The whole site is one file, `index.html`, with its HTML, CSS and JavaScript inline. There is no framework, no build step and nothing to install. Vercel serves the file as-is.

Two kinds of data come in:

1. **Fetched by your browser when you visit.** Crypto prices come from CoinGecko, and the news signals for War Probability come from GDELT. Both are free, public APIs with no key.
2. **Collected ahead of time by GitHub Actions.** Every 10 minutes, two small Python scripts run on GitHub's servers, save their results to `data/`, and commit them. The site then reads those JSON files from its own domain. This keeps the browser from calling sites that would block it.

| Script | Writes | Source |
|---|---|---|
| `scripts/fetch_market.py` | `data/market.json` | CNBC quotes, with Yahoo Finance as a fallback |
| `scripts/fetch_osint.py` | `data/osint-feed.json` | Public web previews of 7 Telegram OSINT channels, filtered by keyword |

If a run fails, the site keeps showing the last good file, so a bad run never breaks the page.

**Live News links.** Six channels use YouTube's channel-live player, which always plays whatever that channel is streaming, so they never go stale. The other six (BBC, ABC, Sky, India TV, Fox, ME Cams) block that player, so they point to a specific broadcast. When one of those ends, run `python3 scripts/fetch_live_streams.py` on your own computer and commit `data/live-streams.json`. The site picks up the new links on the next visit. This can't run on a schedule because YouTube blocks requests from GitHub's and Vercel's servers.

## Project layout

```
index.html                 the whole site
banner.svg                 the image at the top of this README
vercel.json                security headers
data/                      JSON written by the scheduled jobs
scripts/                   the Python fetchers
.github/workflows/         the two 10-minute schedules
```

## Running it locally

```bash
git clone https://github.com/reallydeep/kindadeep.git
cd kindadeep
python3 -m http.server 8080
```

Then open http://localhost:8080. Use a local server instead of opening the file directly. Browsers block the data requests on `file://` pages, so the widgets would stay empty.

To run a fetcher yourself:

```bash
pip install requests beautifulsoup4
python3 scripts/fetch_market.py
```

## Deploying

The repo is connected to Vercel. Pushing to `main` deploys to production. Pushing any other branch gives you a private preview link first, which is the safe way to check a change.

## Security

The site has no login, no database and no server code, so there is little to attack. What is in place:

- `vercel.json` sets a Content Security Policy that only allows scripts, frames and data from the sources listed above. It also blocks other sites from embedding this page, and forces HTTPS.
- Text from the feeds is escaped before it goes on the page, and feed links only work if they start with `https://`.
- The GitHub Actions are pinned to exact commit versions and time out after 10 minutes.
- No API keys or secrets are used anywhere in the project.

## Performance

Every animation moves elements or fades them in and out. None of them make the browser redraw the page. Animations stop while their section is off screen, and visitors who turn off motion in their system settings get a still page. Scrolling holds a steady 120 fps on a 120 Hz display. The pixel art is drawn as vector shapes, so it stays sharp at any resolution, 4K included.

## Credits

- War Probability engine: a browser port of [mohd-faizy/War-Probability-OSINT](https://github.com/mohd-faizy/War-Probability-OSINT). It is an educational model, not a prediction.
- News signals: the [GDELT Project](https://www.gdeltproject.org/).
- Crypto prices: [CoinGecko](https://www.coingecko.com/).
- Fonts: [Press Start 2P](https://fonts.google.com/specimen/Press+Start+2P) and [Pixelify Sans](https://fonts.google.com/specimen/Pixelify+Sans).

The OSINT posts are unverified and are shown as they were posted. Check other sources before relying on them.

## Contact

Deep Snehal Patel, Digital Content Analyst at Colgate-Palmolive.
Reach me on [LinkedIn](https://linkedin.com/in/dspatel00) or through the email button on the site.
