"""Playwright browser automation for public landing pages."""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd
from loguru import logger
from playwright.async_api import TimeoutError as PlaywrightTimeoutError
from playwright.async_api import async_playwright

from app.config import Settings, settings
from app.extraction.html_extractor import HtmlLandingPageExtractor
from app.schemas.offer_schema import ScrapedPageData, ScrapeTarget
from app.scraper.robots import is_allowed_by_robots
from app.scraper.screenshot import build_snapshot_paths


class PlaywrightLandingPageScraper:
    """Polite Playwright scraper for user-provided public landing page URLs."""

    def __init__(self, config: Settings = settings) -> None:
        self.config = config
        self.html_extractor = HtmlLandingPageExtractor()

    async def scrape_targets(self, targets: list[ScrapeTarget]) -> list[ScrapedPageData]:
        """Scrape a list of landing page targets in a single browser session."""

        self.config.ensure_directories()
        results: list[ScrapedPageData] = []
        async with async_playwright() as playwright:
            browser = await playwright.chromium.launch(headless=self.config.headless)
            context = await browser.new_context(
                user_agent=self.config.user_agent,
                viewport={"width": 1440, "height": 1200},
            )
            try:
                for target in targets:
                    results.append(await self._scrape_with_retries(context, target))
                    await asyncio.sleep(self.config.rate_limit_seconds)
            finally:
                await context.close()
                await browser.close()
        return results

    async def _scrape_with_retries(self, context: object, target: ScrapeTarget) -> ScrapedPageData:
        """Scrape a URL with bounded retry logic and clear error capture."""

        last_error: str | None = None
        for attempt in range(self.config.scrape_retries + 1):
            try:
                return await self._scrape_one(context, target)
            except Exception as exc:  # noqa: BLE001 - we preserve errors in DB
                last_error = str(exc)
                logger.warning("Scrape attempt {} failed for {}: {}", attempt + 1, target.url, last_error)
                await asyncio.sleep(min(2 + attempt, 6))

        return ScrapedPageData(
            brand=target.brand,
            niche=target.niche,
            url=target.url,
            source=target.source,
            notes=target.notes,
            scraped_at=datetime.now(UTC),
            error_message=last_error or "Unknown scrape error",
        )

    async def _scrape_one(self, context: object, target: ScrapeTarget) -> ScrapedPageData:
        """Scrape a single landing page target."""

        url = str(target.url)
        scraped_at = datetime.now(UTC)
        if not is_allowed_by_robots(
            url,
            self.config.user_agent,
            enabled=self.config.respect_robots_txt,
        ):
            return ScrapedPageData(
                brand=target.brand,
                niche=target.niche,
                url=target.url,
                source=target.source,
                notes=target.notes,
                scraped_at=scraped_at,
                error_message="Blocked by robots.txt policy",
            )

        page = await context.new_page()  # type: ignore[attr-defined]
        html_path, screenshot_path = build_snapshot_paths(
            brand=target.brand,
            url=url,
            html_dir=self.config.raw_html_dir,
            screenshot_dir=self.config.screenshot_dir,
            timestamp=scraped_at,
        )
        try:
            response = await page.goto(
                url,
                wait_until="domcontentloaded",
                timeout=self.config.browser_timeout_ms,
            )
            try:
                await page.wait_for_load_state("networkidle", timeout=8000)
            except PlaywrightTimeoutError:
                logger.info("Network idle timed out for {}; continuing with DOM content.", url)
            await page.wait_for_timeout(self.config.page_load_wait_ms)

            html = await page.content()
            final_url = page.url
            title = await page.title()
            html_path.write_text(html, encoding="utf-8")
            await page.screenshot(path=str(screenshot_path), full_page=True)

            parsed = self.html_extractor.parse(html)
            return ScrapedPageData(
                brand=target.brand,
                niche=target.niche,
                url=target.url,
                final_url=final_url,
                source=target.source,
                notes=target.notes,
                page_title=title or parsed.title,
                meta_description=parsed.meta_description,
                html_path=html_path,
                screenshot_path=screenshot_path,
                visible_text=parsed.visible_text,
                buttons=parsed.buttons,
                links=parsed.links,
                scraped_at=scraped_at,
                status_code=response.status if response else None,
            )
        finally:
            await page.close()


def load_targets_from_csv(path: str | Path) -> list[ScrapeTarget]:
    """Load user-provided scrape targets from a CSV file."""

    frame = pd.read_csv(path).fillna("")
    required = {"brand", "niche", "url"}
    missing = required - set(frame.columns)
    if missing:
        raise ValueError(f"Input CSV is missing required columns: {', '.join(sorted(missing))}")
    targets: list[ScrapeTarget] = []
    for row in frame.to_dict(orient="records"):
        targets.append(
            ScrapeTarget(
                brand=str(row["brand"]).strip(),
                niche=str(row["niche"]).strip(),
                url=str(row["url"]).strip(),
                source=str(row.get("source", "")).strip() or None,
                notes=str(row.get("notes", "")).strip() or None,
            )
        )
    return targets
