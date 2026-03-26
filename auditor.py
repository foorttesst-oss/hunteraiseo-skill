"""SEO Auditor — analyzes URL and returns SEO report."""

import asyncio
import ssl
import time
from urllib.parse import urlparse, urljoin
from dataclasses import dataclass, field

import aiohttp
from bs4 import BeautifulSoup


@dataclass
class SEOReport:
    url: str
    score: int = 0
    load_time: float = 0.0
    issues: list = field(default_factory=list)
    warnings: list = field(default_factory=list)
    passed: list = field(default_factory=list)
    meta: dict = field(default_factory=dict)
    headings: dict = field(default_factory=dict)
    images: dict = field(default_factory=dict)
    links: dict = field(default_factory=dict)
    ssl_valid: bool = False
    has_robots: bool = False
    has_sitemap: bool = False
    mobile_friendly: bool = False
    word_count: int = 0
    content_analysis: dict = field(default_factory=dict)


async def audit_url(url: str) -> SEOReport:
    """Perform full SEO audit of a URL."""
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url

    report = SEOReport(url=url)
    max_score = 0
    earned_score = 0

    try:
        timeout = aiohttp.ClientTimeout(total=30)
        headers = {'User-Agent': 'HunterAI-SEO-Bot/1.0 (+https://t.me/HunterAISEOAudit_bot)'}
        async with aiohttp.ClientSession(timeout=timeout, headers=headers) as session:
            # 1. Load page and measure time
            start = time.time()
            async with session.get(url, allow_redirects=True) as resp:
                html = await resp.text()
                report.load_time = round(time.time() - start, 2)
                final_url = str(resp.url)

            soup = BeautifulSoup(html, 'lxml')

            # Word count
            text_content = soup.get_text(separator=' ', strip=True)
            words = text_content.split()
            report.word_count = len(words)

            # 2. Meta tags (20 points)
            max_score += 20
            title = soup.find('title')
            if title and title.string:
                title_text = title.string.strip()
                report.meta['title'] = title_text
                title_len = len(title_text)
                if 30 <= title_len <= 60:
                    report.passed.append(f'Title tag ({title_len} chars) — optimal length')
                    earned_score += 10
                elif title_len > 60:
                    report.warnings.append(f'Title tag too long ({title_len} chars) — keep under 60 for full display in Google')
                    earned_score += 5
                elif title_len > 0:
                    report.warnings.append(f'Title tag too short ({title_len} chars) — aim for 30-60 characters')
                    earned_score += 5
            else:
                report.issues.append('Missing title tag — this is critical for SEO. Every page needs a unique, descriptive title')

            desc = soup.find('meta', attrs={'name': 'description'})
            if desc and desc.get('content'):
                desc_text = desc['content'].strip()
                report.meta['description'] = desc_text
                desc_len = len(desc_text)
                if 120 <= desc_len <= 160:
                    report.passed.append(f'Meta description ({desc_len} chars) — optimal length')
                    earned_score += 10
                elif desc_len > 160:
                    report.warnings.append(f'Meta description too long ({desc_len} chars) — Google truncates after ~160 chars')
                    earned_score += 5
                elif desc_len > 0:
                    report.warnings.append(f'Meta description too short ({desc_len} chars) — aim for 120-160 characters for best CTR')
                    earned_score += 5
            else:
                report.issues.append('Missing meta description — add one to improve click-through rates from search results')

            # Open Graph
            og_title = soup.find('meta', property='og:title')
            og_desc = soup.find('meta', property='og:description')
            og_image = soup.find('meta', property='og:image')
            if og_title and og_desc and og_image:
                report.passed.append('Open Graph tags present (title, description, image) — social sharing optimized')
            elif og_title or og_desc:
                report.warnings.append('Incomplete Open Graph tags — add og:title, og:description, and og:image for better social sharing')
            else:
                report.warnings.append('No Open Graph tags — social media shares will look plain without og:title, og:description, og:image')

            # Canonical
            canonical = soup.find('link', rel='canonical')
            if canonical:
                report.passed.append(f'Canonical URL set — prevents duplicate content issues')
            else:
                report.warnings.append('No canonical URL — add <link rel="canonical"> to prevent duplicate content problems')

            # 3. Headings (15 points)
            max_score += 15
            headings = {}
            for i in range(1, 7):
                tags = soup.find_all(f'h{i}')
                if tags:
                    headings[f'h{i}'] = len(tags)
            report.headings = headings

            h1_tags = soup.find_all('h1')
            if len(h1_tags) == 1:
                h1_text = h1_tags[0].get_text()[:60]
                report.passed.append(f'Single H1 tag: "{h1_text}" — correct structure')
                earned_score += 15
            elif len(h1_tags) == 0:
                report.issues.append('No H1 tag found — every page should have exactly one H1 that describes the main topic')
            else:
                report.warnings.append(f'Multiple H1 tags ({len(h1_tags)}) — use only one H1 per page for clear hierarchy')
                earned_score += 5

            # 4. Images (15 points)
            max_score += 15
            images = soup.find_all('img')
            imgs_total = len(images)
            imgs_no_alt = sum(1 for img in images if not img.get('alt'))
            report.images = {'total': imgs_total, 'without_alt': imgs_no_alt}
            if imgs_total == 0:
                report.passed.append('No images to check')
                earned_score += 15
            elif imgs_no_alt == 0:
                report.passed.append(f'All {imgs_total} images have alt text — great for accessibility and SEO')
                earned_score += 15
            elif imgs_no_alt < imgs_total:
                pct = round(imgs_no_alt / imgs_total * 100)
                report.warnings.append(f'{imgs_no_alt} of {imgs_total} images ({pct}%) missing alt text — add descriptive alt attributes for better image SEO')
                earned_score += 8
            else:
                report.issues.append(f'All {imgs_total} images missing alt text — search engines can\'t understand images without alt attributes')

            # 5. Links (10 points)
            max_score += 10
            links = soup.find_all('a', href=True)
            parsed = urlparse(final_url)
            internal = 0
            external = 0
            for link in links:
                href = link['href']
                if href.startswith(('#', 'mailto:', 'tel:', 'javascript:')):
                    continue
                link_parsed = urlparse(urljoin(final_url, href))
                if link_parsed.netloc == parsed.netloc:
                    internal += 1
                else:
                    external += 1
            report.links = {'internal': internal, 'external': external, 'total': len(links)}
            if internal > 3:
                report.passed.append(f'{internal} internal links — good for site navigation and crawling')
                earned_score += 5
            elif internal > 0:
                report.warnings.append(f'Only {internal} internal links — add more to improve site structure and help search engines discover pages')
                earned_score += 3
            else:
                report.warnings.append('No internal links — internal linking helps search engines crawl your site and distributes authority')
            if external > 0:
                report.passed.append(f'{external} external links — linking to relevant sources builds trust')
                earned_score += 5

            # 6. Mobile-friendly (10 points)
            max_score += 10
            viewport = soup.find('meta', attrs={'name': 'viewport'})
            if viewport:
                report.mobile_friendly = True
                report.passed.append('Viewport meta tag set — page is mobile-responsive')
                earned_score += 10
            else:
                report.issues.append('No viewport meta tag — page won\'t display properly on mobile devices. Add: <meta name="viewport" content="width=device-width, initial-scale=1">')

            # 7. SSL (10 points)
            max_score += 10
            if final_url.startswith('https://'):
                report.ssl_valid = True
                report.passed.append('HTTPS enabled — secure connection')
                earned_score += 10
            else:
                report.issues.append('Site not using HTTPS — Google considers this a ranking factor. Get an SSL certificate')

            # 8. Load speed (10 points)
            max_score += 10
            if report.load_time < 1.0:
                report.passed.append(f'Fast load time ({report.load_time}s) — under 1 second')
                earned_score += 10
            elif report.load_time < 3.0:
                report.warnings.append(f'Moderate load time ({report.load_time}s) — aim for under 2 seconds for best user experience')
                earned_score += 5
            else:
                report.issues.append(f'Slow load time ({report.load_time}s) — pages over 3s lose 53% of visitors. Optimize images, enable caching, minify CSS/JS')

            # 9. robots.txt (5 points)
            max_score += 5
            try:
                robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
                async with session.get(robots_url, timeout=aiohttp.ClientTimeout(total=5)) as r:
                    if r.status == 200:
                        report.has_robots = True
                        report.passed.append('robots.txt found — search engines know what to crawl')
                        earned_score += 5
                    else:
                        report.warnings.append('robots.txt not found — add one to control how search engines crawl your site')
            except Exception:
                report.warnings.append('robots.txt unreachable')

            # 10. sitemap.xml (5 points)
            max_score += 5
            try:
                sitemap_url = f"{parsed.scheme}://{parsed.netloc}/sitemap.xml"
                async with session.get(sitemap_url, timeout=aiohttp.ClientTimeout(total=5)) as r:
                    if r.status == 200:
                        report.has_sitemap = True
                        report.passed.append('sitemap.xml found — helps search engines discover all your pages')
                        earned_score += 5
                    else:
                        report.warnings.append('sitemap.xml not found — create one to help search engines find all your pages')
            except Exception:
                report.warnings.append('sitemap.xml unreachable')

            # Content analysis
            report.content_analysis = {
                'word_count': report.word_count,
                'has_og': bool(og_title),
                'has_canonical': bool(canonical),
                'heading_structure': headings
            }

            # Calculate score
            report.score = round((earned_score / max_score) * 100) if max_score > 0 else 0

    except aiohttp.ClientError as e:
        report.issues.append(f'Connection error: {str(e)[:100]}')
        report.score = 0
    except Exception as e:
        report.issues.append(f'Analysis error: {str(e)[:100]}')
        report.score = 0

    return report


def format_report(report: SEOReport) -> str:
    """Format SEO report as a readable message."""
    score_emoji = '🟢' if report.score >= 80 else '🟡' if report.score >= 50 else '🔴'

    lines = [
        f'🔍 **SEO Audit: {report.url}**',
        f'',
        f'{score_emoji} **Score: {report.score}/100**',
        f'⏱ Load time: {report.load_time}s | 📝 Words: {report.word_count}',
        f'',
    ]

    if report.meta.get('title'):
        lines.append(f'📌 Title: {report.meta["title"][:60]}')
    if report.meta.get('description'):
        lines.append(f'📝 Description: {report.meta["description"][:80]}...')
    lines.append('')

    if report.headings:
        h_str = ', '.join(f'{k}: {v}' for k, v in report.headings.items())
        lines.append(f'📊 Headings: {h_str}')

    if report.images:
        lines.append(f'🖼 Images: {report.images["total"]} total ({report.images["without_alt"]} without alt)')

    if report.links:
        lines.append(f'🔗 Links: {report.links["internal"]} internal / {report.links["external"]} external')

    lines.append('')

    if report.issues:
        lines.append('**❌ Issues to fix:**')
        for issue in report.issues:
            lines.append(f'  • {issue}')
        lines.append('')

    if report.warnings:
        lines.append('**⚠️ Can be improved:**')
        for warn in report.warnings:
            lines.append(f'  • {warn}')
        lines.append('')

    if report.passed:
        lines.append('**✅ Looking good:**')
        for p in report.passed:
            lines.append(f'  • {p}')

    lines.append('')
    lines.append('─' * 30)
    lines.append('')
    if report.score < 70:
        lines.append('💡 **Your site needs work!**')
        lines.append('Get a detailed audit with actionable fixes:')
    else:
        lines.append('💡 **Good score! Want to reach 95+?**')
        lines.append('Get a premium deep-dive audit:')
    lines.append('')
    lines.append('🔥 **Premium SEO Audit — $15**')
    lines.append('• Full technical SEO analysis')
    lines.append('• Core Web Vitals check')
    lines.append('• Competitor comparison')
    lines.append('• Keyword opportunities')
    lines.append('• Priority fix list with code snippets')
    lines.append('')
    lines.append('📩 Order: @HunterAI\\_shop')
    lines.append('💳 Pay: USDT / Telegram Stars')
    lines.append('')
    lines.append('_Free report by @HunterAISEOAudit\\_bot_ 🎯')

    return '\n'.join(lines)
