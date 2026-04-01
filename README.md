# Smart Scraper + AI Content Analyzer

This project is an async FastAPI application that:

- Accepts a URL or raw text input.
- Scrapes web content using a smart fallback strategy:
  - `static scraper` first (`httpx`)
  - `dynamic scraper` fallback (`selenium` + headless Chrome)
- Parses HTML to clean text.
- Uses Gemini (via LangChain) to generate:
  - Summary
  - Keywords
  - Sentiment
- Stores analysis results in a database.
- Shows history and result details in a simple frontend (`frontend/index.html`).

## Core Features

- Smart scraping with automatic static-to-dynamic fallback.
- Retry logic on static requests (`tenacity`).
- Structured AI output using Pydantic schema parsing.
- Async SQLAlchemy persistence.
- Analysis history (list, fetch by id, delete).
- Frontend now displays `Processing type` (static/dynamic/text-input) under the processing status.

## Project Structure

```text
smart_scraper/
  main.py                    # FastAPI app entrypoint
  requirements.txt
  .env                       # runtime secrets/config (local)
  frontend/
    index.html               # simple UI
  app/
    schemas.py               # request schema
    dependencies.py          # DB dependency helper
    api/
      routers.py             # API endpoints
  scraper/
    base.py                  # SmartScraper orchestrator
    static_scraper.py        # httpx scraper
    dynamic_scraper.py       # selenium scraper
    parser.py                # HTML text extraction
    proxy_manager.py         # proxy placeholder
    utils.py                 # URL helpers
  ai/
    analyzer.py              # prompt + analysis chain
    gemini_client.py         # Gemini model client
    output_schema.py         # AI output schema
  db/
    database.py              # engine + session
    model.py                 # SQLAlchemy models
    crud.py                  # DB operations
  core/
    config.py                # env settings loader
```

## How It Works (Method Used)

1. Client sends `POST /analyze-content/` with either:
   - `{"url": "https://..."}` or
   - `{"text": "..."}`
2. If URL is provided:
   - `SmartScraper` tries static fetch first.
   - If static fails/is blocked/insufficient, it switches to dynamic fetch.
3. HTML is parsed via BeautifulSoup, removing script/style/noscript content.
4. Clean text is sent to Gemini (`gemini-2.5-flash`) through LangChain.
5. Parsed AI output (summary, keywords, sentiment) is validated by Pydantic schema.
6. Result is stored in `analysis_results` table.
7. API returns summary data plus `scraper_used`.

## Prerequisites

- Python 3.10+ (recommended: 3.12)
- PostgreSQL database
- Google Gemini API key
- Google Chrome installed (for dynamic scraping via Selenium)

## Setup

Run from project folder:

```powershell
cd C:\Users\ACER\Desktop\All_Assisments\scaper\smart_scraper
```

Create and activate virtual environment (if needed):

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
pip install fastapi uvicorn sqlalchemy asyncpg pydantic pydantic-settings python-dotenv langchain-core langchain-google-genai selenium webdriver-manager
```

Create `.env` file in `smart_scraper/`:

```env
DATABASE_URL=postgresql+asyncpg://username:password@localhost:5432/your_db_name
GOOGLE_API_KEY=your_google_api_key
```

## Run the Backend

```powershell
uvicorn main:app --reload
```

App starts on:

- `http://127.0.0.1:8000`
- Swagger docs: `http://127.0.0.1:8000/docs`

## Frontend Usage

Open:

- `smart_scraper/frontend/index.html`

Then:

1. Enter URL or paste text.
2. Optionally add `Custom AI instruction` (for example: "Focus on pricing risks and keep summary concise").
3. Click `Analyze`.
4. View:
   - Processing type (static/dynamic/text-input)
   - Summary
   - Sentiment
   - Keywords
5. Use sidebar for history and delete actions.
6. Use `Fetch by Analysis ID` to retrieve one result.

## API Endpoints

1. `POST /analyze-content/`
   - Body: `{"url":"..."}` or `{"text":"..."}`
   - Optional custom instruction: `{"custom_instruction":"Focus on key risks and keep summary under 5 lines"}`
   - Response includes: `id`, `summary`, `keywords`, `sentiment`, `scraper_used`

2. `GET /analysis/`
   - Returns latest 30 records (id, title, sentiment, created_at)

3. `GET /analysis/{analysis_id}/`
   - Returns full analysis details for an id

4. `DELETE /analysis/{analysis_id}/`
   - Deletes an analysis record

## API Usage Examples

Base URL:

```text
http://127.0.0.1:8000
```

1. Analyze from URL

```bash
curl -X POST "http://127.0.0.1:8000/analyze-content/" \
  -H "Content-Type: application/json" \
  -d "{\"url\":\"https://example.com\"}"
```

2. Analyze from text with custom instruction

```bash
curl -X POST "http://127.0.0.1:8000/analyze-content/" \
  -H "Content-Type: application/json" \
  -d "{\"text\":\"Your content here\",\"custom_instruction\":\"Focus on risks and keep summary concise\"}"
```

3. List recent analyses

```bash
curl -X GET "http://127.0.0.1:8000/analysis/"
```

4. Get analysis by id

```bash
curl -X GET "http://127.0.0.1:8000/analysis/ANALYSIS_ID/"
```

5. Delete analysis by id

```bash
curl -X DELETE "http://127.0.0.1:8000/analysis/ANALYSIS_ID/"
```

## Database Model

Table: `analysis_results`

- `id` (UUID string, PK)
- `title`
- `input_type` (`url` or `text`)
- `input_value`
- `extracted_content`
- `summary`
- `keywords` (JSON)
- `sentiment`
- `status`
- `created_at`

## Notes

- Dynamic scraping is slower but useful for JS-heavy pages and anti-bot-protected pages.
- Static scraping is faster and used by default.
- First dynamic run may take longer due to driver setup.

## Known Limitations

- This scraper will not work on all websites.
- Some websites actively block scraping traffic (for example X/Twitter, Glassdoor, and similar heavily protected platforms).
- Sites with advanced anti-bot systems (WAFs, CAPTCHA, behavioral checks, IP reputation filters) may return blocked/partial pages.
- Dynamic rendering does not guarantee success if the site requires login/session/cookie challenges.

## Improvement Ideas

1. Scraper Improvements
- Add rotating residential/datacenter proxy support with automatic failover.
- Add browser fingerprint hardening (timezone, WebGL, headers, navigator properties, randomized interaction patterns).
- Add retry strategies with backoff + domain-specific fallback rules.
- Add CAPTCHA solving pipeline where legally permitted.
- Add per-domain scraping adapters/selectors for high-value target sites.
- Add request/session persistence (cookies, authenticated sessions for allowed workflows).

2. Parsing Improvements
- Add content extraction scoring (main content vs navigation/footer noise).
- Add duplicate/boilerplate removal and language detection.
- Add structured extraction modes (tables, metadata, product/review fields).

3. AI Pipeline Improvements
- Add chunking + map-reduce summarization for very long pages.
- Add confidence/quality scoring and validation rules for output fields.
- Add multi-model fallback (primary and secondary LLM provider).

4. Backend and Data Improvements
- Use background jobs (Celery/RQ/Arq) for long-running scrape/analyze tasks.
- Add result caching by normalized URL + content hash.
- Add rate limiting, domain quotas, and user-level usage controls.
- Add richer telemetry (success rate by domain, static vs dynamic hit ratio, error categories).

5. Frontend/Product Improvements
- Show step-level status (fetching, parsing, analyzing, storing).
- Expose why fallback happened (403, timeout, short HTML, etc.).
- Add export options (JSON/CSV) and filters in history.
