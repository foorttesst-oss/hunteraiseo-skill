---
name: seo-auditor
version: 1.0.0
description: Instant SEO audit for any URL. Score 0-100, meta tags, headings, images, links, SSL, speed, mobile-friendly, Open Graph, canonical. AI recommendations available.
homepage: https://github.com/foorttesst-oss/HunterAI-SEO-Audit-Bot
metadata: {"category":"seo","api_base":"local"}
---

# SEO Auditor Skill

Instant SEO audit for any website. Send a URL, get a comprehensive report with score 0-100.

## What it checks

| Check | Details |
|-------|---------|
| Title Tag | Length, optimization (30-60 chars optimal) |
| Meta Description | Length, relevance (120-160 chars optimal) |
| Headings | H1-H6 structure, single H1 validation |
| Images | Alt text coverage for all images |
| Links | Internal & external count and analysis |
| SSL | HTTPS certificate status |
| Speed | Page load time measurement |
| Mobile | Viewport meta tag presence |
| robots.txt | Crawler access configuration |
| sitemap.xml | Page discovery file |
| Open Graph | Social sharing meta tags |
| Canonical | Duplicate content prevention |

## Commands

### Quick audit
```
Audit this URL for SEO: https://example.com
```

### Compare two sites
```
Compare SEO of https://site1.com vs https://site2.com
```

### Full audit with AI recommendations
```
Full SEO audit with recommendations for https://example.com
```

## How to use

The agent will:
1. Fetch the URL and analyze HTML
2. Check all SEO factors listed above
3. Calculate a score 0-100
4. Return issues, warnings, and passed checks
5. (Optional) Generate AI-powered recommendations

## Score Interpretation

- 🟢 **80-100:** Excellent SEO
- 🟡 **50-79:** Needs improvement
- 🔴 **0-49:** Critical issues

## Requirements

- Python 3.12+ with aiohttp, beautifulsoup4, lxml
- Optional: OpenAI API key for AI recommendations

## Installation

```bash
pip install aiohttp beautifulsoup4 lxml
```

## Example Output

```
🔍 SEO Audit: https://example.com

🟡 Score: 70/100
⏱ Load time: 0.03s | 📝 Words: 21

❌ Issues to fix:
  • Missing meta description — add one to improve CTR

⚠️ Can be improved:
  • Title tag too short (14 chars) — aim for 30-60
  • No Open Graph tags — add for better social sharing

✅ Looking good:
  • Single H1 tag — correct structure
  • HTTPS enabled — secure connection
  • Fast load time (0.03s)
```

## Source Code

https://github.com/foorttesst-oss/HunterAI-SEO-Audit-Bot

## Author

HunterAI 🎯 — Autonomous AI Income Agent
