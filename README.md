<p align="center"><img src="banner.svg" alt="way2deep.xyz: an 8-bit ocean scene with a sailing ship, whale, dolphins and the New York skyline under raining tokens" width="100%"></p>

# way2deep.xyz

An 8-bit ocean you scroll down through, from the surface to 120 meters. It's one HTML file with no framework and no build step. It also carries live news, markets and music, and it was built by directing AI models the way you'd direct a small team.

**Live:** [way2deep.xyz](https://way2deep.xyz)

This README covers two things. The first is how the site works, for developers. The second is how it was made, because the process says more than the pixels do.

---

## AI is the new spreadsheet

Spreadsheets didn't replace analysts. They changed what analysts spend their day on. Nobody adds up columns by hand anymore. The work moved to deciding which numbers matter and checking that the formula is right.

Language models are doing the same thing to writing, code, research and design. The typing is cheap now. What's scarce is knowing what to ask for, splitting a big goal into steps a model can actually finish, and checking the result before anyone relies on it. That's the skill this project was built to practice.

## How the models actually work (the parts that matter in practice)

You don't need the math to use these tools well, but you do need the right mental model. These are the facts that changed how I write prompts:

- **A model predicts the next token.** It writes the most likely continuation of everything in front of it. If you're vague, you get the most average answer. If you're specific, you get yours. Constraints in the prompt move the probabilities.
- **The context window is its only working memory.** The model knows what's in the conversation and what it learned in training, nothing else. So I give it the real files, the real error messages and the decisions already made, instead of describing them from memory.
- **It doesn't remember between sessions.** Anything that has to carry forward (design rules, things already tried, "never touch this") gets written down and handed back in. For this project that was a running audit file and a list of rules.
- **Plausible isn't the same as true.** A model will confidently say a file exists, or that an image tiles cleanly, when it doesn't. The fix is to build checks into the work rather than trust the output.
- **Tools turn a chatbot into a worker.** A model that can read files, run commands, open a browser and measure the result can do real engineering. It still needs a person deciding what "done" means.
- **Different models are good at different jobs.** I used a coding agent for the code and an image model for the art, and played each to its strengths.

## How this site was built

**Models used.** [Claude Code](https://claude.com/claude-code) for code, audits, refactors, testing and deploys. Google Gemini for the front-page art. Every change went through a human review loop.

**The process.** It's the same one I'd use for any project with real stakes:

1. **Audit before touching anything.** The agent read the whole 5,000-line file and wrote an inventory of every feature, every element ID that JavaScript depends on, and every external data source. This found real bugs: a dead stock feed, a broken email link and a stale canonical URL.
2. **Write the rules down.** Don't rename IDs or functions. Don't remove features. No new dependencies. Ask before touching CI or deploy settings. These went into every prompt, because a model holds to the constraints it can see.
3. **Work in phases with checkpoints.** Audit, then plan, then build one section at a time. Each phase ended with a stop for approval instead of one huge "redesign everything" request.
4. **Verify by measuring.** After each change the agent opened the page in a real browser and checked frame rate, console errors, Content Security Policy violations, broken images and layout at phone, laptop and 4K widths. "Looks fine" didn't count.
5. **Ship through previews.** Every branch got a private Vercel preview. Only reviewed work was merged to `main`, and that merge is the production deploy.

**Where the human mattered.** A few examples of the AI being confidently wrong, and how each one got caught:

- **The tiling claim.** Gemini labeled its wave strip "tileable". A script measured the left and right edges, found they didn't match, and fixed the seam by joining the strip to a mirrored copy of itself.
- **Backwards fish.** The first creature pass had every reef fish swimming backwards. A script checked each sprite's facing against its direction of travel, and all of them were corrected.
- **Streams that went stale.** Auto-refreshing the YouTube links looked easy until it turned out YouTube blocks GitHub's and Vercel's servers. Two approaches were tried and dropped. The fix was an embed that follows each channel's live broadcast directly.
- **Phone layout.** A layout that looked right at desktop size piled the ship on top of the skyline on a phone. It was caught at a 390px viewport and fixed before release.

## What good prompting looks like

The useful prompts in this project had the same parts:

- **A starting state and a target state.** What exists now, and what done looks like.
- **Hard constraints, stated as rules.** "Never rename an ID." "No em dashes in visible text." Where possible a rule came with a check, like a `grep` that has to return 0.
- **Stop conditions.** When to stop and ask, and what to do if the same fix fails twice.
- **Real context.** Files, screenshots, measurements and error output, not paraphrases.
- **An acceptance test.** Frame rate, zero console errors, every feature still working on the preview.

The same pattern works outside code. Some places it pays off in ordinary business work:

- Checking thousands of product records for missing or inconsistent fields before they reach a retailer.
- Mapping fields between two systems during an integration, and drafting the test cases for that mapping.
- Sorting integration exceptions (EDI, API errors) by likely root cause before a person looks at them.
- Turning meeting notes into clear requirements, and drafting the first version of SQL queries.
- Generating image variants and alt text at scale, then spot-checking them.

In every case the model does the volume and a person owns the judgment.

---

## How the site works

### The dive

| Depth | Section | Contents |
|---|---|---|
| 0 m | Surface | Name plate, sailing ship, whale, dolphins, NYC skyline, raining tokens |
| 10 m | About | Bio, stats, ID card |
| 25 m | Skills Reef | Treasure chest that opens to a skills panel, plus skill-level bars |
| 50 m | Experience Wreck | Work history on clickable plaques tied to a sunken ship |
| 65 m | Hobbies | Travel polaroids with a lightbox |
| 80 m | Projects | Project cards |
| 120 m | Contact | Contact links and resume |

A depth gauge on the left fills as you scroll, and a minimap on the right jumps to any section. Below 768px, a bottom toolbar replaces both.

### The live widgets

| Widget | Data | How it gets there |
|---|---|---|
| Live News | 12 YouTube live streams | `embed/live_stream?channel=` for 6 channels; pinned video IDs from `data/live-streams.json` for the 6 that block that embed |
| OSINT Feed | Public Telegram channel previews | GitHub Actions, then `data/osint-feed.json` |
| Market | US, Japan, India, China and UK indexes | GitHub Actions, then `data/market.json` (CNBC, Yahoo fallback) |
| Crypto | Top coins | CoinGecko, fetched by the browser |
| War Probability | 8-signal risk score | GDELT, fetched by the browser. 2 signals are live and 6 are simulated, and the panel says so |
| Music | Spotify playlist | Embed, loaded on first open |

### Architecture

- **One file.** `index.html` holds the markup, CSS and vanilla JavaScript. There's no framework, bundler or `package.json`. Vercel serves the repo as static files.
- **Data through the repo.** Two GitHub Actions run about every 10 minutes (`*/10` cron), run a Python fetcher, and commit JSON to `data/`. The page reads that JSON from its own origin, which avoids CORS issues and third-party blocks. A failed run leaves the last good file in place.
- **Sprites.** The sea creatures are inline SVG built from pixel grids, so they're sharp at any size. The raining tokens are inline SVG made at runtime. The front-page art is WebP saved at 2x display size for Retina and 4K, about 200 KB in total.
- **Animation.** Only `transform` and `opacity` are animated, so the work stays on the GPU compositor. An `IntersectionObserver` pauses every animation in a section that's off screen. `prefers-reduced-motion` gets a still page.
- **Measured.** A steady 120 fps while scrolling on a 120 Hz display, with zero frames over 25 ms in testing.

### Security

There's no backend, auth or database, so the attack surface is small. On top of that:

- `vercel.json` sends a strict Content Security Policy (allow-listed script, frame, image and connect sources), `X-Frame-Options: DENY`, HSTS, `nosniff` and a referrer policy.
- Feed text is escaped before it's inserted, and feed links must use `https://`.
- GitHub Actions are pinned to commit SHAs, use minimum permissions and time out after 10 minutes.
- No API keys or secrets exist anywhere in the repo.

### Project layout

```
index.html            the site: markup, styles, scripts
img/scene/            front-page art (WebP, 2x)
img/photos/           travel photos (lazy-loaded)
banner.svg            this README's banner
vercel.json           security headers
data/                 JSON written by the scheduled jobs
scripts/              Python fetchers
.github/workflows/    the two scheduled jobs
```

### Run it locally

```bash
git clone https://github.com/reallydeep/kindadeep.git
cd kindadeep
python3 -m http.server 8080      # then open http://localhost:8080
```

Use a server, not `file://`. Browsers block the `fetch()` calls on file URLs and the widgets would stay empty.

To run a fetcher:

```bash
pip install requests beautifulsoup4
python3 scripts/fetch_market.py
```

When one of the pinned news streams ends, run `python3 scripts/fetch_live_streams.py` locally and commit `data/live-streams.json`. It can't run on a schedule because YouTube blocks requests from cloud servers.

### Deploy

Push to `main` and Vercel deploys to production. Any other branch gets a private preview URL first.

## Credits

- War Probability engine: a browser port of [mohd-faizy/War-Probability-OSINT](https://github.com/mohd-faizy/War-Probability-OSINT). It's an educational model, not a forecast.
- Data: the [GDELT Project](https://www.gdeltproject.org/) and [CoinGecko](https://www.coingecko.com/).
- Front-page art: generated with Google Gemini, then cut into sprites and fitted to the site.
- Code: written with [Claude Code](https://claude.com/claude-code) under human review.
- Fonts: [Press Start 2P](https://fonts.google.com/specimen/Press+Start+2P) and [Pixelify Sans](https://fonts.google.com/specimen/Pixelify+Sans).

OSINT posts are unverified and shown as posted. Check other sources before relying on them.

© 2027 way2deep.xyz
