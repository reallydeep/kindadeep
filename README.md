<p align="center"><img src="banner.svg" alt="way2deep.xyz: an 8-bit ocean scene with a sailing ship, whale, dolphins and the New York skyline under falling XRP tokens" width="100%"></p>

# way2deep.xyz

The personal site of Deep Snehal Patel, Digital Content Analyst at Colgate-Palmolive.

It's built as an 8-bit ocean dive. You start on the surface, and each section sits a little deeper, down to the contact page at 120 meters. Along the way are a resume, projects, travel photos and a dock of live widgets: news, markets, crypto and music.

**Live:** [way2deep.xyz](https://way2deep.xyz) · [LinkedIn](https://linkedin.com/in/dspatel00) · [GitHub](https://github.com/reallydeep)

## About Deep

Deep joined Colgate-Palmolive in September 2026 as a Digital Content Analyst on the Global Digital Applications team. The job is keeping product information and digital assets accurate and consistent across the systems and retail sites that show Colgate's products to shoppers. Before Colgate, Deep spent four years as a business analyst on warehouse management and EDI systems at Bergen Logistics and SML Group. Deep earned a B.A. in IT and Informatics from Rutgers University.

## What's on the page

### The dive

| Depth | Section | What's there |
|---|---|---|
| 0 m | Surface | The name plate, a sailing ship, a spouting whale, two leaping dolphins, the Statue of Liberty and the New York skyline, with XRP tokens falling from the clouds |
| 10 m | About | Bio, quick stats and an ID card |
| 25 m | Skills Reef | A treasure chest that opens to show skills, with skill-level bars |
| 50 m | Experience Wreck | Work history on plaques tied to a sunken ship, from Colgate-Palmolive back to Rutgers. Click a plaque for details |
| 65 m | Hobbies | Travel photos as polaroids; click one to enlarge it |
| 80 m | Projects | Project cards |
| 120 m | Contact | Email, LinkedIn, GitHub and resume |

A depth gauge on the left fills as you scroll, and the map on the right jumps to any section. On phones, a toolbar at the bottom replaces both.

Every section has sea life that belongs at that depth: reef fish near the top, rays and crabs on the sand, anglerfish in the dark. Each creature faces the way it swims.

### The live widgets

Five panels sit in a dock at the bottom of the screen. Click one to open it.

- **Live News:** 12 YouTube live streams, including BBC, Al Jazeera, Reuters and Bloomberg, plus live cameras in the Middle East and Ukraine.
- **OSINT Feed:** recent conflict-related posts from public Telegram channels.
- **Market:** stock indexes for the US, Japan, India, China and the UK, and the top crypto coins.
- **War Probability:** a risk score for the Iran and Israel conflict. Two of its eight signals come from live news data and the other six are simulated. The panel says so.
- **Deep's Mix:** an embedded Spotify playlist.

## How it works

The whole site is one file, `index.html`, with the HTML, CSS and JavaScript inside it. There's no framework, no build step and nothing to install. Vercel serves the files as they are.

The data comes from two places:

1. **Your browser, when you visit.** Crypto prices come from CoinGecko, and the news signals behind War Probability come from GDELT. Both are free public APIs that need no key.
2. **Scheduled jobs on GitHub.** About every 10 minutes, GitHub Actions runs two short Python scripts. They save their results as JSON in `data/` and commit them, and the site reads those files from its own domain. That way the browser never has to call sites that would block it.

| Script | Writes | Source |
|---|---|---|
| `scripts/fetch_market.py` | `data/market.json` | CNBC quotes, with Yahoo Finance as a backup |
| `scripts/fetch_osint.py` | `data/osint-feed.json` | Public web previews of 7 Telegram channels, filtered by keyword |

If a run fails, the site keeps showing the last good file, so one bad run never breaks the page.

**Keeping the news streams live.** Six channels use YouTube's channel player, which always plays whatever that channel is broadcasting, so they never go out of date. The other six (BBC, ABC, Sky News, India TV, Fox and the Middle East cams) don't allow that player, so each one points to a specific broadcast. When one of those broadcasts ends, run `python3 scripts/fetch_live_streams.py` on your own computer and commit the updated `data/live-streams.json`. The site picks up the new links on the next visit. This step can't be scheduled, because YouTube blocks these requests from GitHub's and Vercel's servers.

## Project layout

```
index.html            the whole site
img/scene/            front-page art (ship, whale, dolphins, skyline, sky, water)
img/photos/           travel photos
banner.svg            the image at the top of this README
vercel.json           security headers
data/                 JSON written by the scheduled jobs
scripts/              the Python fetchers
.github/workflows/    the two scheduled jobs
```

## Running it locally

```bash
git clone https://github.com/reallydeep/kindadeep.git
cd kindadeep
python3 -m http.server 8080
```

Then open http://localhost:8080. Use a local server rather than opening the file directly: browsers block the data requests on `file://` pages, and the widgets would stay empty.

To run a fetcher yourself:

```bash
pip install requests beautifulsoup4
python3 scripts/fetch_market.py
```

## Deploying

The repo is connected to Vercel. A push to `main` goes straight to production. A push to any other branch builds a private preview link first, which is how every change gets checked before it goes live.

## Security

The site has no login, no database and no server code, which leaves very little to attack. On top of that:

- `vercel.json` sets a Content Security Policy that only allows scripts, frames and data from the sources listed above. It also stops other sites from embedding this page and forces HTTPS.
- Text from the feeds is escaped before it reaches the page, and feed links only work if they start with `https://`.
- The GitHub Actions are pinned to exact commit versions and stop after 10 minutes.
- The project uses no API keys or secrets.

## Performance

Animations only move or fade elements, which the browser handles without redrawing the page. They pause while their section is off screen, and visitors who turn off motion in their system settings get a still page. Scrolling runs at a steady 120 fps on a 120 Hz display.

The front-page art is saved at twice its on-screen size so it stays sharp on Retina and 4K screens, and it's about 200 KB in total. The sea creatures further down are drawn as vector pixels, so they're sharp at any size. Photos load only when you scroll to them.

## Credits

- War Probability engine: a browser version of [mohd-faizy/War-Probability-OSINT](https://github.com/mohd-faizy/War-Probability-OSINT). It's an educational model, not a forecast.
- News signals: the [GDELT Project](https://www.gdeltproject.org/).
- Crypto prices: [CoinGecko](https://www.coingecko.com/).
- Front-page art: made with Google Gemini from Deep's own direction, then cut into sprites and fitted to the site.
- Fonts: [Press Start 2P](https://fonts.google.com/specimen/Press+Start+2P) and [Pixelify Sans](https://fonts.google.com/specimen/Pixelify+Sans).

The OSINT posts are unverified and are shown as posted. Check other sources before relying on them.

## Contact

Deep Snehal Patel, Digital Content Analyst at Colgate-Palmolive.
Reach Deep on [LinkedIn](https://linkedin.com/in/dspatel00) or through the email button on the site.

© 2027 Deep Snehal Patel
