"""Command-line interface for the Ad & Landing Page Intelligence System."""

from __future__ import annotations

import argparse
import asyncio
from pathlib import Path

from loguru import logger

from app.analysis.pattern_analyzer import OfferPatternAnalyzer
from app.config import settings
from app.database.repositories import (
    LandingPageRepository,
    OfferRepository,
    PatternRepository,
    read_text_file,
)
from app.database.session import SessionLocal, init_db
from app.export.csv_exporter import export_patterns_csv, export_records_csv
from app.export.excel_exporter import export_excel_report
from app.extraction.offer_extractor import OfferExtractor
from app.logging_config import configure_logging
from app.sample_data import load_sample_data
from app.scraper.playwright_scraper import PlaywrightLandingPageScraper, load_targets_from_csv


def init_database_command(_: argparse.Namespace) -> None:
    """Initialize SQLite tables."""

    settings.ensure_directories()
    init_db()
    logger.info("Database initialized at {}", settings.database_path)


def load_sample_data_command(args: argparse.Namespace) -> None:
    """Load portfolio sample data."""

    count = load_sample_data(args.input)
    logger.info("Sample dataset ready: {} pages", count)


def scrape_command(args: argparse.Namespace) -> None:
    """Scrape user-provided URLs with Playwright."""

    targets = load_targets_from_csv(args.input)
    scraper = PlaywrightLandingPageScraper()
    results = asyncio.run(scraper.scrape_targets(targets))
    init_db()
    with SessionLocal() as session:
        repo = LandingPageRepository(session)
        for result in results:
            repo.save_scraped_page(result)
        session.commit()
    logger.info("Scrape complete: {} URLs processed", len(results))


def extract_command(_: argparse.Namespace) -> None:
    """Extract structured offers from stored HTML snapshots."""

    init_db()
    extractor = OfferExtractor()
    extracted = 0
    with SessionLocal() as session:
        page_repo = LandingPageRepository(session)
        offer_repo = OfferRepository(session)
        for page in page_repo.get_pages_for_extraction():
            html = read_text_file(page.html_path)
            fallback_text = page.extracted_offer.raw_text if page.extracted_offer else ""
            offer = extractor.extract(
                html=html,
                visible_text=fallback_text or "",
                page_title=page.page_title,
            )
            offer_repo.upsert(page.id, offer)
            extracted += 1
        session.commit()
    logger.info("Extracted offers for {} landing pages", extracted)


def analyze_command(_: argparse.Namespace) -> None:
    """Analyze repeated offer patterns and store them in SQLite."""

    init_db()
    with SessionLocal() as session:
        records = OfferRepository(session).list_joined_records()
        patterns = OfferPatternAnalyzer().analyze(records)
        PatternRepository(session).replace_all(patterns)
        session.commit()
    logger.info("Stored {} offer pattern rows", len(patterns))


def export_command(args: argparse.Namespace) -> None:
    """Export extracted records and pattern reports."""

    init_db()
    settings.ensure_directories()
    export_dir = Path(args.output_dir or settings.export_dir)
    with SessionLocal() as session:
        records = OfferRepository(session).list_joined_records()
        patterns = PatternRepository(session).list_all()

    records_csv = export_records_csv(records, export_dir / "extracted_offers.csv")
    patterns_csv = export_patterns_csv(patterns, export_dir / "offer_patterns.csv")
    excel_path = export_excel_report(records, patterns, export_dir / "competitive_intelligence_report.xlsx")
    logger.info("Exported {}", records_csv)
    logger.info("Exported {}", patterns_csv)
    logger.info("Exported {}", excel_path)


def build_parser() -> argparse.ArgumentParser:
    """Build the argparse command tree."""

    parser = argparse.ArgumentParser(
        prog="python -m app.cli",
        description="Ad & Landing Page Intelligence System CLI",
    )
    parser.add_argument("--log-level", default=settings.log_level, help="Logging level")
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_parser = subparsers.add_parser("init-db", help="Create SQLite tables")
    init_parser.set_defaults(func=init_database_command)

    sample_parser = subparsers.add_parser("load-sample-data", help="Load demo portfolio data")
    sample_parser.add_argument("--input", default=None, help="Optional sample CSV path")
    sample_parser.set_defaults(func=load_sample_data_command)

    scrape_parser = subparsers.add_parser("scrape", help="Scrape URLs from a CSV file")
    scrape_parser.add_argument("--input", required=True, help="CSV with brand,niche,url,source,notes")
    scrape_parser.set_defaults(func=scrape_command)

    extract_parser = subparsers.add_parser("extract", help="Extract offers from raw HTML snapshots")
    extract_parser.set_defaults(func=extract_command)

    analyze_parser = subparsers.add_parser("analyze", help="Analyze repeated offer patterns")
    analyze_parser.set_defaults(func=analyze_command)

    export_parser = subparsers.add_parser("export", help="Export CSV and Excel reports")
    export_parser.add_argument("--output-dir", default=None, help="Export directory")
    export_parser.set_defaults(func=export_command)
    return parser


def main() -> None:
    """CLI entrypoint."""

    parser = build_parser()
    args = parser.parse_args()
    configure_logging(args.log_level)
    args.func(args)


if __name__ == "__main__":
    main()
