# 2slides API Reference

Complete API documentation for 2slides slide generation service.

## Base URL

```
https://2slides.com/api/v1
```

## Authentication

All API requests require authentication using a Bearer token in the Authorization header:

```
Authorization: Bearer YOUR_API_KEY
```

Get your API key from: https://2slides.com/api

Store the API key in environment variable: `SLIDES_2SLIDES_API_KEY`

## Endpoints

### 1. Generate Slides

Generate slides from user input with optional theme selection.

**Endpoint:** `POST /slides/generate`

**Headers:**
```
Authorization: Bearer YOUR_API_KEY
Content-Type: application/json
```

**Request Body:**
```json
{
  "userInput": "string (required) - Content to convert into slides",
  "themeId": "string (required) - Theme ID from themes/search",
  "responseLanguage": "string (optional, default: 'Auto') - Language code",
  "mode": "string (optional, default: 'sync') - 'sync' or 'async'"
}
```

**Supported Languages:**
Auto, English, Simplified Chinese (简体中文), Traditional Chinese (繁體中文), Spanish, Arabic, Portuguese, Indonesian, Japanese, Russian, Hindi, French, German, Vietnamese, Turkish, Polish, Italian, Korean

**Response (sync mode):**
```json
{
  "slideUrl": "https://2slides.com/slides/...",
  "pdfUrl": "https://2slides.com/slides/.../download",
  "status": "completed"
}
```

**Response (async mode):**
```json
{
  "jobId": "abc123...",
  "status": "pending"
}
```

**Notes:**
- **Sync mode**: Waits for generation to complete and returns the result directly (may take 30-60 seconds)
- **Async mode**: Returns immediately with a jobId to poll for results using `/jobs/{jobId}`

---

### 2. Create Like This (Reference Image)

Generate slides matching a reference image style (Nano Banana Pro mode).

**Endpoint:** `POST /slides/create-like-this`

**Headers:**
```
Authorization: Bearer YOUR_API_KEY
Content-Type: application/json
```

**Request Body:**
```json
{
  "userInput": "string (required) - Content for slides",
  "referenceImageUrl": "string (required) - URL or base64 of reference image",
  "responseLanguage": "string (optional, default: 'Auto')",
  "aspectRatio": "string (optional, default: '16:9') - width:height format",
  "resolution": "string (optional, default: '2K') - '1K', '2K', or '4K'",
  "page": "number (optional, default: 1) - 0 for auto-detection, max 100",
  "contentDetail": "string (optional, default: 'concise') - 'concise' or 'standard'"
}
```

**Resolution Options:**
- **1K**: Standard quality
- **2K**: High quality (default)
- **4K**: Ultra high quality

**Content Detail Options:**
- **concise**: Brief, keyword-focused content
- **standard**: Comprehensive, detailed content

**Page Parameter:**
- Set to `0` to enable automatic slide count detection
- Set to specific number (1-100) for exact slide count

**Response:**
```json
{
  "success": true,
  "data": {
    "jobId": "608f8997-5207-480c-9ff2-d2475cba6b9d",
    "status": "success",
    "message": "Successfully generated N slides",
    "downloadUrl": "https://...pdf...",
    "jobUrl": "https://2slides.com/workspace?jobId=...",
    "createdAt": 1770108913384,
    "updatedAt": 1770108934015,
    "slidePageCount": 3,
    "successCount": 3,
    "failedCount": 0
  }
}
```

**Response Fields:**
- `success`: Boolean indicating if request succeeded
- `data.jobId`: Unique job identifier
- `data.status`: Generation status ("success" or "failed")
- `data.message`: Human-readable status message
- `data.downloadUrl`: Direct PDF download URL (temporary, expires in 1 hour)
- `data.jobUrl`: View slides in 2slides workspace
- `data.slidePageCount`: Number of slides generated
- `data.successCount`: Number of successfully generated slides
- `data.failedCount`: Number of failed slides

**Notes:**
- This endpoint always runs synchronously
- Processing time: ~30 seconds per page
- Typical response time: 30-60 seconds for 1-2 pages
- Automatically generates PDF
- Matches the style and design of the reference image
- **Timeout recommendation**: Set timeout to `max(120, pages * 40)` seconds

---

### 3. Create PDF Slides

Generate custom-designed slides from text with optional design specifications.

**Endpoint:** `POST /slides/create-pdf-slides`

**Headers:**
```
Authorization: Bearer YOUR_API_KEY
Content-Type: application/json
```

**Request Body:**
```json
{
  "userInput": "string (required) - Content for slides",
  "responseLanguage": "string (optional, default: 'Auto')",
  "aspectRatio": "string (optional, default: '16:9') - width:height format",
  "resolution": "string (optional, default: '2K') - '1K', '2K', or '4K'",
  "page": "number (optional, default: 1) - 0 for auto-detection, max 100",
  "contentDetail": "string (optional, default: 'concise') - 'concise' or 'standard'",
  "designStyle": "string (optional) - Design style instructions (e.g., 'modern minimalist')"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "jobId": "608f8997-5207-480c-9ff2-d2475cba6b9d",
    "status": "success",
    "message": "Successfully generated N slides",
    "downloadUrl": "https://...pdf...",
    "jobUrl": "https://2slides.com/workspace?jobId=...",
    "slidePageCount": 3,
    "successCount": 3,
    "failedCount": 0
  }
}
```

**Notes:**
- Similar to create-like-this but without reference image
- Uses AI to generate custom design based on content and design specs
- Same credit costs: 100 credits/page (1K/2K), 200 credits/page (4K)
- Processing time: ~30 seconds per page
- Always runs synchronously

---

### 4. Generate Narration

Add AI voice narration to slides in single or multi-speaker mode.

**Endpoint:** `POST /slides/generate-narration`

**Headers:**
```
Authorization: Bearer YOUR_API_KEY
Content-Type: application/json
```

**Request Body:**
```json
{
  "jobId": "string (required) - Completed Nano Banana job ID (UUID)",
  "mode": "'single' | 'multi' (optional, default: 'single')",
  "speakerName": "string (optional, single mode) - Enables the spoken intro",
  "voice": "string (optional, single mode, default: 'Puck')",
  "speaker1Name": "string (required in multi mode)",
  "speaker2Name": "string (required in multi mode)",
  "speaker1Voice": "string (optional, multi mode, default: 'Puck')",
  "speaker2Voice": "string (optional, multi mode, default: 'Aoede')",
  "contentMode": "'concise' | 'standard' (optional, default: 'standard')",
  "includeIntro": "boolean (optional, default: true; ignored without speakerName)"
}
```

**Available Voices (30 total):**
See `NARRATION_VOICES` in `scripts/api_constants.py` or run `python scripts/generate_narration.py --list-voices` (Puck, Aoede, Charon, Kore, Fenrir, Zephyr, Leda, Orus, ...).

**Response:**
```json
{
  "success": true,
  "jobId": "abc123...",
  "status": "pending",
  "message": "Narration generation started"
}
```

**Notes:**
- Job must be completed before adding narration
- Job ID must be UUID format for Nano Banana jobs
- Cost: 210 credits per page (10 for text, 200 for audio)
- Runs asynchronously - poll with /jobs/{jobId}
- Multi-speaker mode uses two named speakers with their own voices
- Narration follows the language of the slides

---

### 5. Download Slides Pages and Voices

Export slides as PNG files and voice narrations as WAV files in a ZIP archive.

**Endpoint:** `POST /slides/download-slides-pages-voices`

**Headers:**
```
Authorization: Bearer YOUR_API_KEY
Content-Type: application/json
```

**Request Body:**
```json
{
  "jobId": "string (required) - Job ID from slide generation"
}
```

**Response:**
```json
{
  "success": true,
  "downloadUrl": "https://...zip...",
  "message": "Download ready"
}
```

**Archive Contents:**
- Pages: PNG files for each slide
- Voices: WAV audio files (if narration generated)
- Transcripts: Text files with narration transcripts

**Notes:**
- **Cost: Completely FREE** (no credits used)
- Download URL valid for **1 hour only**
- High quality PNG export
- WAV format for audio
- Includes all slides and voice files

---

### 6. Search Themes

Search for available presentation themes.

**Endpoint:** `GET /themes/search`

**Headers:**
```
Authorization: Bearer YOUR_API_KEY
```

**Query Parameters:**
```
query: string (required) - Search keyword
limit: number (optional, default: 20, max: 100)
```

**Response:**
```json
{
  "themes": [
    {
      "id": "theme_id_123",
      "name": "Professional Blue",
      "description": "Clean professional theme with blue accents",
      "previewUrl": "https://..."
    }
  ],
  "count": 1
}
```

---

### 7. Get Job Status

Retrieve the status and results of an async generation job.

**Endpoint:** `GET /jobs/{jobId}`

**Headers:**
```
Authorization: Bearer YOUR_API_KEY
```

**Path Parameters:**
```
jobId: string (required) - Job ID from async generation
```

**Response:**
```json
{
  "jobId": "abc123",
  "status": "completed|pending|failed",
  "slideUrl": "https://2slides.com/slides/...",
  "pdfUrl": "https://2slides.com/slides/.../download",
  "narrationStatus": "completed|pending|not_started",
  "error": "error message if failed"
}
```

**Status Values:**
- `pending`: Job is still processing
- `completed`: Slides are ready
- `failed`: Generation failed (see error field)

**Narration Status Values:**
- `not_started`: No narration requested
- `pending`: Narration is being generated
- `completed`: Narration is ready

**Polling Recommendation:**
Poll every 20-30 seconds to avoid server strain

---

### 8. Search Slide References

Search real, reviewed slides from published decks to use as structure and layout references (20,000+ slides from 500+ decks; at most two slides per deck). MCP twin: `slide_references_search`.

**Access:** active 2Slides **Pro subscription** required; **0 credits**. Without one: `403 {"success": false, "code": "SUBSCRIPTION_REQUIRED", "upgradeUrl": "https://2slides.com/pricing"}`.

**Endpoint:** `GET /slide-references/search`

**Query Parameters (all optional):**
- `slideType`: one of 33 slide types, e.g. cover, agenda, kpi_cards, hero_stat, trend_chart, comparison_chart, waterfall_bridge, mix_breakdown, financial_table, reconciliation_table, guidance_outlook, timeline_roadmap, process_flow, case_study (an invalid value returns the full list)
- `narrativeRole`: opening, overview, results, drivers, strategy, outlook, evidence, governance_risk, appendix, closing
- `deckType`: earnings_results, investor_day_strategy, research_report, company_overview, sustainability_esg, consulting_thought_leadership, product_pitch
- `chartType`: chart form the slide must contain (bar, line, waterfall, pie_donut, table, map, ...)
- `layoutPattern`: title_single_visual, two_column, three_column, grid_4plus, sidebar_main, ...
- `query`: free text ranked against captions, titles, layout descriptions and deck names
- `limit`: default 8, max 20

**Response:**
```json
{
  "success": true,
  "data": {
    "results": [
      {
        "deck": { "slug": "rolls-royce-full-year-results-2024-ppt", "name": "...", "deckType": "earnings_results", "url": "https://2slides.com/gallery/..." },
        "page": 9,
        "title": "Continued strong delivery in 2025",
        "slideType": "guidance_outlook",
        "narrativeRole": "outlook",
        "layoutPattern": "two_column",
        "chartTypes": ["bar"],
        "caption": "2025 financial guidance bar charts with operational driver table",
        "layoutSummary": { "type_scale_pt": [28, 18, 12], "palette": ["#10069F"] },
        "previewImageUrl": "https://2slides.com/api/preview-image/..."
      }
    ],
    "total": 1
  }
}
```

---

### 9. Get Reference Deck Structure

Sections with page ranges, and every page's slide type, narrative role, layout and caption. MCP twin: `deck_structure_get`.

**Endpoint:** `GET /slide-references/decks/{slug}`

**Access:** Pro subscription, 0 credits. Unknown or unreviewed deck: `404`.

**Response (abridged):**
```json
{
  "success": true,
  "data": {
    "deck": { "slug": "...", "name": "...", "deckType": "earnings_results", "pageCount": 27 },
    "sections": [{ "name": "Guidance and Mid-term Targets", "role": "outlook", "first_page": 9, "last_page": 11 }],
    "pages": [{ "page": 9, "title": "...", "slideType": "guidance_outlook", "narrativeRole": "outlook", "layoutPattern": "two_column", "chartTypes": ["bar"], "caption": "..." }]
  }
}
```

---

### 10. Get Reference Slide

Everything known about one reference slide: title, content and layout description, key visual elements, slide type with its definition, narrative role, chart types and the layout spec measured from the deck's PPTX (element boxes normalised 0..1, font sizes in pt, colours, type scale, palette; null when the deck has no PPTX). MCP twin: `slide_reference_get`.

**Endpoint:** `GET /slide-references/decks/{slug}/pages/{page}`

**Query Parameters:**
- `includeImage` (optional): `true` also returns the slide image inline as `{ "mimeType", "data" }` (base64). `previewImageUrl` is always returned.

**Access:** Pro subscription, 0 credits. Use references for structure and layout only; write your own content.

---

## Error Handling

All endpoints return standard HTTP status codes:

- `200 OK`: Request succeeded
- `400 Bad Request`: Invalid parameters
- `401 Unauthorized`: Missing or invalid API key
- `403 Forbidden`: Feature needs a subscription (`SUBSCRIPTION_REQUIRED`, Slide References)
- `404 Not Found`: Resource not found
- `429 Too Many Requests`: Rate limit exceeded
- `500 Internal Server Error`: Server error

**Error Response Format:**
```json
{
  "error": "Error message",
  "code": "ERROR_CODE"
}
```

**Common Error Codes:**
- `INSUFFICIENT_CREDITS`: Account has insufficient credits
- `SUBSCRIPTION_REQUIRED`: Slide References needs an active Pro subscription (response includes `upgradeUrl`)
- `INVALID_JOB_ID`: Job ID not found or invalid format
- `RATE_LIMIT_EXCEEDED`: Too many requests (see rate limits below)
- `JOB_NOT_COMPLETED`: Job must complete before adding narration
- `INVALID_UUID`: Job ID must be UUID format (for Nano Banana jobs)

---

## Credit Costs

- **Fast PPT (generate endpoint)**: 10 credits per page
- **Nano Banana 1K/2K (create-like-this, create-pdf-slides)**: 100 credits per page
- **Nano Banana 4K**: 200 credits per page
- **Voice Narration**: 210 credits per page (10 for text, 200 for audio)
- **Download Export**: FREE (no credits)
- **Theme Search, Job Status**: FREE
- **Slide References**: Pro subscription only, 0 credits

## Pro Subscription and Credits

**Pro subscription:** $12.50/month, or $132/year ($11.00/month). 10,000 credits every month (used first, no roll-over) and Slide References at 0 credits.

**Credit Packages** (one-time) (Current promotion: up to 20% off):

| Credits | Price | Cost per 1,000 | Savings |
|---------|-------|---------------|---------|
| 2,000 | $5.00 | $2.50 | — |
| 4,000 | $9.50 | $2.38 | 5% |
| 10,000 | $22.50 | $2.25 | 10% |
| 20,000 | $42.50 | $2.13 | 15% |
| 40,000 | $80.00 | $2.00 | 20% |

**Key Benefits:**
- New users get **500 free credits** (~50 Fast PPT pages)
- **Purchased credits never expire**
- Subscription optional
- 3-day refund window
- Purchase at: https://2slides.com/pricing

**Example Costs:**
- 10-slide Fast PPT presentation: 100 credits ($0.20 with largest package)
- 10-slide Nano Banana 2K presentation: 1,000 credits ($2.00 with largest package)
- 10-slide Nano Banana 2K presentation with narration: 3,100 credits ($6.20 with largest package)

## Rate Limits

Per API key, per minute:

- **Slide generation** (generate, create-like-this, create-pdf-slides, generate-narration, download-slides-pages-voices): 6
- **Theme search**: 6
- **Job status**: 10
- **Slide References** (search, deck, slide; shared): 60

**Best Practices:**
- Poll async jobs every 20-30 seconds to avoid server strain
- If rate limited (429 error), wait before retrying
- Check your plan's rate limits at https://2slides.com/api

## Download URL Expiration

All download URLs (PDF, ZIP archives) remain valid for **1 hour only**. Download files promptly after generation.

---

## Best Practices

### Content Formatting

**For best results, structure content clearly:**

```
Title: Introduction to AI

Section 1: Machine Learning
- Definition
- Key concepts
- Applications

Section 2: Deep Learning
- Neural networks
- Training process
- Use cases
```

### Choosing Sync vs Async Mode

- **Use sync** for quick generations (<5 slides)
- **Use async** for larger presentations (>5 slides)
- **Use async** when integrating into workflows that can poll

### Theme Selection

1. Search themes with relevant keywords
2. Preview themes if URLs available
3. Use theme ID in generation request
4. Leave theme blank for default styling

### Language Support

Specify `responseLanguage` to generate slides in different languages:
- `"Auto"` - Automatic language detection (default)
- `"English"` - English
- `"Simplified Chinese"` - 简体中文
- `"Traditional Chinese"` - 繁體中文
- `"Spanish"` - Español
- `"Arabic"` - العربية
- `"Portuguese"` - Português
- `"Indonesian"` - Bahasa Indonesia
- `"Japanese"` - 日本語
- `"Russian"` - Русский
- `"Hindi"` - हिन्दी
- `"French"` - Français
- `"German"` - Deutsch
- `"Vietnamese"` - Tiếng Việt
- `"Turkish"` - Türkçe
- `"Polish"` - Polski
- `"Italian"` - Italiano
- `"Korean"` - 한국어
