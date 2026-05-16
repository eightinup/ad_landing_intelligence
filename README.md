# Ad & Landing Page Intelligence System

A portfolio-grade Competitive Intelligence system for collecting, extracting, analyzing, and visualizing public competitor landing pages and advertising offers.

This project is designed for marketers, agencies, media buyers, affiliate teams, and info-business owners who need to understand competitor pricing, CTA strategy, pain-point positioning, lead magnets, guarantees, bonuses, and landing page structures without manually reviewing dozens of pages.

## Business Problem

Competitive offer research is usually slow and messy. Teams open landing pages one by one, copy screenshots into folders, paste CTA text into spreadsheets, and lose the larger pattern: which offers repeat, which CTAs dominate, which guarantees are common, and what page structures competitors use most often.

This system turns public landing pages into a structured local intelligence database with a dashboard and exportable reports.

## Target Users

- Performance marketers and media buyers
- Digital marketing agencies
- Affiliate marketers
- SaaS growth teams
- Info-product and course creators
- Ecommerce operators
- Competitive intelligence analysts

## Features

- CSV-based competitor URL input
- Playwright Chromium scraping for public landing pages
- Full-page screenshot capture
- HTML snapshot storage
- Visible text, title, meta description, buttons, and links extraction
- Heuristic offer extraction for headlines, subheadlines, prices, discounts, CTAs, bonuses, guarantees, lead magnets, pain points, benefits, social proof, urgency, scarcity, and page sections
- Optional OCR adapter layer for image-heavy pages
- Optional LLM adapter stub for future OpenAI, Claude, Gemini, or local model integration
- SQLite database with SQLAlchemy models
- Portfolio sample dataset with 10 realistic demo competitors
- Streamlit dashboard with overview, landing page table, CTA intelligence, offer intelligence, pain-point intelligence, screenshot gallery, and page structure patterns
- CSV and Excel report exports
- Pytest coverage for extraction and analysis logic
- Ethical scraping defaults with robots.txt checks and polite rate limits

## Why This Project Matters

Companies spend real money to understand:

- Competitor pricing
- Repeated landing page structures
- Offer positioning
- CTA strategies
- Pain points used in advertising
- Lead magnet strategies
- Guarantee and discount patterns

This system helps marketers quickly analyze public competitor pages instead of manually checking dozens of URLs. It demonstrates web scraping, browser automation, data extraction, local database design, feature engineering, analysis, and dashboarding in one cohesive product.

## Tech Stack

- Python 3.11+
- Playwright
- BeautifulSoup and selectolax-ready parsing
- pandas
- SQLite
- SQLAlchemy
- Streamlit
- Plotly and matplotlib
- Pydantic
- python-dotenv
- Loguru
- Optional pytesseract OCR adapter
- Pytest

## Architecture

```mermaid
flowchart LR
    A["CSV URL Input"] --> B["Playwright Scraper"]
    B --> C["HTML Snapshots"]
    B --> D["Screenshots"]
    C --> E["HTML/Text Extractor"]
    D --> F["Optional OCR Adapter"]
    E --> G["Offer Extractor"]
    F --> G
    G --> H["SQLite + SQLAlchemy"]
    H --> I["Pattern Analyzer"]
    I --> H
    H --> J["Streamlit Dashboard"]
    H --> K["CSV/Excel Exports"]
    G --> L["Optional LLM Adapter Stub"]
```

## Installation

```bash
cd ad_landing_intelligence
python -m pip install -r requirements.txt
playwright install
```

Copy the environment template if you want to customize scraper behavior:

```bash
cp .env.example .env
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

## Quick Start With Demo Data

```bash
python -m app.cli init-db
python -m app.cli load-sample-data
python -m app.cli analyze
streamlit run dashboard/Home.py
```

The dashboard will also auto-seed the demo dataset if the database is empty.

## CLI Commands

Scrape user-provided URLs:

```bash
python -m app.cli scrape --input data/input/competitor_urls.csv
```

Extract offers from saved HTML:

```bash
python -m app.cli extract
```

Analyze repeated patterns:

```bash
python -m app.cli analyze
```

Export reports:

```bash
python -m app.cli export
```

Run the dashboard:

```bash
streamlit run dashboard/Home.py
```

## Input CSV Format

`data/input/competitor_urls.csv`

```csv
brand,niche,url,source,notes
CourseCraft Academy,online course,https://demo.example.com/coursecraft-growth-masterclass,manual-demo,Sample target
```

The scraper only processes URLs the user provides.

## Sample Dashboard Outputs

The demo dataset includes 10 realistic competitor examples across:

- Online course
- SaaS
- Fitness coaching
- Real estate webinar
- Trading education
- Marketing agency
- Language school
- Beauty clinic
- Info product
- Ecommerce product

Example placeholder screenshots are stored in `data/screenshots/`:

![CourseCraft screenshot](data/screenshots/sample_coursecraft.svg)

## Database Schema

### landing_pages

- `id`
- `brand`
- `niche`
- `url`
- `final_url`
- `source`
- `page_title`
- `meta_description`
- `screenshot_path`
- `html_path`
- `scraped_at`
- `status_code`
- `error_message`

### extracted_offers

- `id`
- `landing_page_id`
- `headline`
- `subheadline`
- `product_name`
- `price`
- `old_price`
- `discount`
- `cta_buttons`
- `bonuses`
- `guarantees`
- `pain_points`
- `benefits`
- `urgency_triggers`
- `scarcity_triggers`
- `lead_magnets`
- `social_proof`
- `page_sections`
- `raw_text`
- `extracted_at`

### offer_patterns

- `id`
- `niche`
- `pattern_type`
- `pattern_value`
- `frequency`
- `example_urls`
- `created_at`

## Ethical Scraping Rules

This is a public landing page Competitive Intelligence tool. It is not built for abuse.

- Works only with user-provided URLs
- Checks robots.txt by default where reasonable
- Uses polite rate limits
- Does not bypass login pages, paywalls, CAPTCHAs, or anti-bot protections
- Does not scrape private data
- Does not scrape personal data intentionally
- Does not attack, overload, or stress websites
- Stores local research artifacts for portfolio and internal analysis use

## Extraction Approach

The project intentionally works without OCR or paid LLM APIs. Extraction is based on:

- HTML headings and metadata
- Visible button/link text
- Keyword dictionaries
- Regex price detection
- Phrase-level heuristics
- Page section inference
- Adapter interfaces for future OCR and LLM enhancement

Supported CTA examples include English and Russian phrases such as `buy now`, `get started`, `book a call`, `download now`, `получить доступ`, `купить`, `записаться`, `начать`, and `зарегистрироваться`.

Supported price formats include `$49`, `49$`, `49 USD`, `19 900 KZT`, `9900 ₸`, `€149`, and `19900` when price context is present.

## Exports

After running:

```bash
python -m app.cli export
```

Reports are saved to `data/exports/`:

- `extracted_offers.csv`
- `offer_patterns.csv`
- `competitive_intelligence_report.xlsx`

## Tests

```bash
python -m pytest
```

Test coverage focuses on:

- Price extraction
- CTA extraction and classification
- Offer extraction from sample HTML
- Pattern analysis

## Docker

```bash
docker compose up
```

The Compose service installs dependencies, installs Playwright Chromium, initializes the database, loads demo data, analyzes patterns, and launches Streamlit on port `8501`.

## Project Structure

```text
ad_landing_intelligence/
├── app/
├── dashboard/
├── data/
├── notebooks/
├── tests/
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
└── docker-compose.yml
```

## Future Improvements

- LLM-based offer classification
- OCR for image-heavy landing pages
- Scheduled daily monitoring
- Competitor change detection
- Telegram and Slack alerts
- Ad library integration
- Multi-language extraction expansion
- PostgreSQL support
- Docker deployment hardening
- Login-free browser extension
- Automatic landing page clustering

## Portfolio Positioning

This project demonstrates a realistic $2000+ client-style build because it combines production-like scraping, data modeling, extraction logic, analytics, dashboarding, exports, tests, documentation, and ethical safeguards. It can be presented as a working prototype for agencies or growth teams that want a local competitive intelligence workflow before investing in more advanced LLM, OCR, scheduling, or cloud deployment features.
