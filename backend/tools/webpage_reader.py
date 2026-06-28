from langchain_core.tools import tool
from playwright.sync_api import sync_playwright
from markdownify import markdownify as html_to_markdown

@tool
def webpage_reader(url: str) -> str:
    """Read the full content of a specific webpage from a URL and return the main page content in Markdown."""
    
    if not isinstance(url, str) or not url.strip():
        raise ValueError("URL must be a non-empty string.")

    if sync_playwright is None:
        raise ImportError(
            "Playwright is not installed. Install it with `pip install playwright` "
            "and run `playwright install chromium` before using this tool."
        )

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--no-sandbox',
                '--disable-setuid-sandbox',
            ],
        )
        context = browser.new_context(
            user_agent=(
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                'AppleWebKit/537.36 (KHTML, like Gecko) '
                'Chrome/126.0.0.0 Safari/537.36'
            ),
            viewport={'width': 1280, 'height': 800},
            locale='en-US',
            java_script_enabled=True,
            accept_downloads=False,
            extra_http_headers={
                'accept-language': 'en-US,en;q=0.9',
            },
        )
        context.set_default_navigation_timeout(120000)
        context.set_default_timeout(120000)
        page = context.new_page()
        page.add_init_script(
            """
            () => {
                Object.defineProperty(navigator, 'webdriver', { get: () => false });
                Object.defineProperty(navigator, 'languages', { get: () => ['en-US', 'en'] });
                Object.defineProperty(navigator, 'plugins', { get: () => [1, 2, 3, 4, 5] });
                window.chrome = { runtime: {} };
                const originalQuery = window.navigator.permissions.query;
                window.navigator.permissions.__proto__.query = (parameters) =>
                    parameters.name === 'notifications'
                        ? Promise.resolve({ state: Notification.permission })
                        : originalQuery(parameters);
            }
            """
        )

        try:
            page.goto(url, wait_until='domcontentloaded', timeout=60000)
        except Exception as exc:
            try:
                page.goto(url, wait_until='load', timeout=60000)
            except Exception as exc2:
                context.close()
                browser.close()
                raise RuntimeError(
                    f"Failed to load URL {url}: {exc2}. "
                    "Try increasing the timeout, adding a proxy, or checking network access."
                ) from exc2

        # Wait for the page to settle and for main content to become available.
        try:
            page.wait_for_selector('article, main, [role="main"], body', timeout=30000)
        except Exception:
            pass

        page.wait_for_timeout(3000)

        html = page.evaluate(r"""
            () => {
                const removeSelectors = [
                    'nav',
                    'header',
                    'footer',
                    'aside',
                    'form',
                    'iframe',
                    'svg',
                    'canvas',
                    'video',
                    'audio',
                    'picture',
                    'noscript',
                    'style',
                    'script',
                    'button',
                    'input',
                    'select',
                    'textarea',
                    '[role="banner"]',
                    '[role="navigation"]',
                    '[role="contentinfo"]',
                    '[role="complementary"]',
                    '[role="search"]',
                    '[aria-label*="cookie" i]',
                    '[class*="cookie"]',
                    '[id*="cookie"]',
                    '[class*="consent"]',
                    '[id*="consent"]',
                    '[class*="popup"]',
                    '[id*="popup"]',
                    '[class*="modal"]',
                    '[id*="modal"]',
                    '[class*="subscribe"]',
                    '[id*="subscribe"]',
                    '[class*="newsletter"]',
                    '[id*="newsletter"]',
                    '[class*="advert"]',
                    '[id*="advert"]',
                    '[class*="ad-"]',
                    '[id*="ad-"]',
                    '[class*="promo"]',
                    '[id*="promo"]',
                    '[class*="marketing"]',
                    '[id*="marketing"]',
                    '[class*="social"]',
                    '[id*="social"]',
                    '[class*="related"]',
                    '[id*="related"]',
                    '[class*="recommended"]',
                    '[id*="recommended"]',
                    '[class*="breadcrumbs"]',
                    '[id*="breadcrumbs"]',
                    '[class*="share"]',
                    '[id*="share"]',
                ];

                removeSelectors.forEach((selector) => {
                    document.querySelectorAll(selector).forEach((el) => el.remove());
                });

                const candidates = Array.from(
                    document.querySelectorAll(
                        'article, main, [role="main"], [itemprop="articleBody"], .post-content, .entry-content, .article-content, .content, .post, .entry'
                    )
                );

                const significantCandidates = candidates.filter((el) => {
                    const text = (el.innerText || '').trim();
                    const words = text.split(/\s+/).filter(Boolean).length;
                    return text.length > 400 && words > 40;
                });

                let root = document.body;
                if (significantCandidates.length > 0) {
                    root = significantCandidates.reduce((a, b) => {
                        const aText = (a.innerText || '').trim();
                        const bText = (b.innerText || '').trim();
                        return aText.length > bText.length ? a : b;
                    });
                } else {
                    const children = Array.from(document.body.children).filter((el) => {
                        const text = (el.innerText || '').trim();
                        const words = text.split(/\s+/).filter(Boolean).length;
                        return text.length > 400 && words > 40;
                    });
                    if (children.length > 0) {
                        root = children.reduce((a, b) => {
                            const aText = (a.innerText || '').trim();
                            const bText = (b.innerText || '').trim();
                            return aText.length > bText.length ? a : b;
                        });
                    }
                }

                return root.outerHTML;
            }
            """
        )
        browser.close()

    if not html:
        return f"No extractable content found for {url}."
    
    return html_to_markdown(html, heading_style="ATX").strip()


# print(webpage_reader("https://pitchbook.com/profiles/company/495882-55#overview"))