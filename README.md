# कमल योजना मार्गदर्शिका (Kamal Yojana Guide) — Bilingual Static Site

An independent, non-government **Hindi (primary) + English** informational website for **CM Kamal Yojana (मुख्यमंत्री कर्मशील आत्मनिर्भर महिला लाभ योजना), Uttar Pradesh**, engineered for Tier-2 and Tier-3 UP mobile users, search engines (Google Helpful Content & Spam Policies), LLM crawlers (`llms.txt`), and **Google AdSense**.

## Important Domain Note
You requested `cm-kamal-yojana-up.gov-vercel.app`. Two practical notes:
1. Free Vercel projects are hosted under `*.vercel.app` (for example: **`cm-kamal-yojana-up.vercel.app`**).
2. Avoid putting `.gov` in the project name/domain of a non-government guide — Google's spam/misrepresentation policies and Google AdSense review teams strictly penalize or reject sites that appear to impersonate government portals.

## Local Build & Preview
```bash
python3 build.py
python3 -m http.server 8080 --directory dist
```
Open `http://localhost:8080/` (Hindi) and `http://localhost:8080/en/` (English).

## Before Deploying to Vercel
Update [`src/site_config.json`](src/site_config.json):
1. Set `"site_url"` to your live Vercel URL (e.g. `https://cm-kamal-yojana-up.vercel.app`) so canonicals, `hreflang`, `sitemap.xml`, and `llms.txt` match.
2. Replace `editorial@example.com` in `src/site_config.json`, `src/content/pages_trust_hi.py`, and `src/content/pages_trust_en.py` with your real editorial email.
3. Re-run `python3 build.py`.

## Deploy to Vercel
- **Via Vercel Dashboard:** Push this folder to GitHub, import into Vercel, name the project `cm-kamal-yojana-up`, and deploy (Vercel reads `vercel.json` and serves `dist/` automatically — no Node build step needed).
- **Via CLI:** `vercel --prod` from this directory.

## Enabling Google AdSense (After Approval)
In [`src/site_config.json`](src/site_config.json):
1. Set `"enabled": true`
2. Paste your real `"client_id": "ca-pub-XXXXXXXXXXXXXXXX"`
3. Paste your real ad slot IDs under `"slots"`
4. Set `"show_preview_placeholders": false`
5. Re-run `python3 build.py` — this automatically injects the AdSense script, activates the labelled ad units, and writes `dist/ads.txt`.
