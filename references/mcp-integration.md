# MCP Integration Guide

2slides provides an MCP (Model Context Protocol) server for Claude Code, Claude Desktop, Cursor, Codex and other MCP-compatible AI agents.

## What is the MCP Server?

The 2slides MCP server exposes the same API functionality as direct API calls, but through a standardized tool interface that Claude can use directly without requiring script execution.

**Available Tools (10):**

| # | Tool | What it does | Cost |
|---|------|--------------|------|
| 1 | `slides_generate` | Fast PPT: .pptx from a pre-built theme | 10 credits/page |
| 2 | `slides_create_like_this` | Nano Banana: match a reference image's style | 100 (1K/2K) / 200 (4K) credits/page |
| 3 | `slides_create_pdf_slides` | Nano Banana: image-designed slides from text | 100 (1K/2K) / 200 (4K) credits/page |
| 4 | `slides_generate_narration` | AI voice narration for a Nano Banana job | 210 credits/page |
| 5 | `slides_download_slides_pages_voices` | Export pages (PNG) + audio (WAV) as a ZIP | Free |
| 6 | `themes_search` | Search themes (returns a `themeId`) | Free |
| 7 | `jobs_get` | Poll an async job | Free |
| 8 | `slide_references_search` | Search real, reviewed slides from published decks | Pro subscription, 0 credits |
| 9 | `deck_structure_get` | Section structure and per-page labels of one reference deck | Pro subscription, 0 credits |
| 10 | `slide_reference_get` | One reference slide: labels, layout spec, image | Pro subscription, 0 credits |

**Notes:**
- Tools 8-10 (Slide References) are on the HTTP endpoint (Mode 1). The npm package (Mode 2) has tools 1-7.
- Tools 8-10 need an active 2Slides Pro subscription. Without one they return an error that says so, with the link https://2slides.com/pricing; pass it on to the user.

## Installation & Configuration

2slides MCP server supports two integration modes:

### Mode 1: Streamable HTTP Protocol (Recommended)

Simplest setup using HTTP endpoint. No local installation required.

**Step 1:** Get your API key from https://2slides.com/api

**Step 2:** Add the server

Claude Code:

```bash
claude mcp add --transport http 2slides "https://2slides.com/api/mcp?apikey=YOUR_2SLIDES_API_KEY"
```

Claude Desktop, Cursor and other clients (JSON config; Claude Desktop on macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "2slides": {
      "type": "http",
      "url": "https://2slides.com/api/mcp?apikey=YOUR_2SLIDES_API_KEY"
    }
  }
}
```

**Step 3:** Restart the client (for Claude Desktop, quit it completely)

**Advantages:**
- ✅ No Node.js or npm required
- ✅ Always uses latest version, all 10 tools
- ✅ Faster setup
- ✅ No local dependencies

---

### Mode 2: NPM Package (stdio)

Uses the local npm package `2slides-mcp`. It has the 7 generation tools; for Slide References use Mode 1.

**Step 1:** Get your API key from https://2slides.com/api

**Step 2:** Configure Claude Desktop

Edit: `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS)

```json
{
  "mcpServers": {
    "2slides": {
      "command": "npx",
      "args": ["-y", "2slides-mcp@latest"],
      "env": {
        "API_KEY": "YOUR_2SLIDES_API_KEY"
      }
    }
  }
}
```

**Step 3:** Restart Claude Desktop completely

**Requirements:**
- Node.js 18+ and npm installed
- Claude Code: `claude mcp add 2slides -e API_KEY=YOUR_2SLIDES_API_KEY -- npx -y 2slides-mcp@latest`
- Internet connection for first-time package download

---

### Verify Installation

After restart, the 2slides tools should be available. Test by asking:
"Search for business themes using 2slides"

## When to Use MCP vs Direct API

### Use MCP Server When:
- Working in Claude Desktop or other MCP-compatible environments
- Want seamless tool integration without script management
- Prefer Claude to handle API calls directly
- Need real-time interaction and feedback

### Use Direct API Scripts When:
- Working in Claude Code CLI
- MCP server is not configured or available
- Need more control over parameters and error handling
- Integrating into custom workflows or automation
- Need to batch process multiple requests

## MCP Tool Details

### slides_generate

Generate slides from user content.

**Parameters:**
- `userInput` (string, required): Content to convert
- `themeId` (string, required): Theme ID from themes_search
- `responseLanguage` (string, optional, default: "Auto"): Language name
- `mode` (string, optional, default: "sync"): "sync" or "async"

**Example:**
```
First search for a theme:
Use themes_search with:
- query: "business"

Then generate with the theme ID:
Use slides_generate with:
- userInput: "Introduction to Python: Variables, Functions, Classes"
- themeId: "theme_abc123"
- mode: "sync"
```

### slides_create_like_this

Generate slides matching a reference image.

**Parameters:**
- `userInput` (string, required): Content for slides
- `referenceImageUrl` (string, required): URL or base64 of reference image
- `responseLanguage` (string, optional, default: "Auto"): Language name
- `aspectRatio` (string, optional, default: "16:9"): width:height format
- `resolution` (string, optional, default: "2K"): "1K", "2K", or "4K"
- `page` (number, optional, default: 1): Number of slides (0 for auto-detection, max 100)
- `contentDetail` (string, optional, default: "concise"): "concise" or "standard"

**Example:**
```
Use slides_create_like_this with:
- userInput: "Sales Report Q4 2025"
- referenceImageUrl: "https://example.com/template.jpg"
- resolution: "2K"
- page: 0  # Auto-detect slide count
- contentDetail: "standard"
```

### themes_search

Search for available themes.

**Parameters:**
- `query` (string, required): Search keyword
- `limit` (number, optional, default: 20, max: 100): Max results

**Example:**
```
Use themes_search with:
- query: "business"
- limit: 10
```

**Note:** Query parameter is required. Search with keywords like "business", "professional", "creative", "education", "modern" to find appropriate themes.

### slides_create_pdf_slides

Generate custom-designed slides from text without a reference image.

**Parameters:**
- `userInput` (string, required): Content for slides
- `responseLanguage` (string, optional, default: "Auto"): Language name
- `aspectRatio` (string, optional, default: "16:9"): width:height format
- `resolution` (string, optional, default: "2K"): "1K", "2K", or "4K"
- `page` (number, optional, default: 1): Number of slides (0 for auto-detection, max 100)
- `contentDetail` (string, optional, default: "concise"): "concise" or "standard"
- `designStyle` (string, optional): Design style instructions
- `mode` (string, optional): "sync" or "async"

**Example:**
```
Use slides_create_pdf_slides with:
- userInput: "Sales Report Q4 2025"
- designStyle: "modern minimalist, blue color scheme"
- resolution: "2K"
- page: 0  # Auto-detect slide count
```

### slides_generate_narration

Add AI voice narration to completed slides.

**Parameters:**
- `jobId` (string, required): Completed Nano Banana job ID (UUID)
- `mode` (string, optional, default: "single"): "single" or "multi"
- `speakerName` (string, optional): Single mode; enables the spoken intro
- `voice` (string, optional, default: "Puck"): Single-mode voice
- `speaker1Name`, `speaker2Name` (string): Required in multi mode
- `speaker1Voice`, `speaker2Voice` (string, optional): Multi-mode voices (default Puck / Aoede)
- `contentMode` (string, optional, default: "standard"): "concise" or "standard"
- `includeIntro` (boolean, optional, default: true)

**Available Voices (30):** see `NARRATION_VOICES` in `scripts/api_constants.py` (Puck, Aoede, Charon, Kore, Fenrir, Zephyr, Leda, Orus, ...).

**Example:**
```
Use slides_generate_narration with:
- jobId: "abc-123-def-456"
- mode: "multi"
- speaker1Name: "Alice", speaker2Name: "Bob"
- speaker1Voice: "Aoede", speaker2Voice: "Puck"
```

**Note:** Job must be completed before adding narration. Cost: 210 credits per page.

### slides_download_slides_pages_voices

Download slides as PNG images and voice files as WAV in a ZIP archive.

**Parameters:**
- `jobId` (string, required): Job ID from slide generation

**Example:**
```
Use slides_download_slides_pages_voices with:
- jobId: "abc-123-def-456"
```

**Note:** Completely FREE (no credits). Download URL valid for 1 hour.

### jobs_get

Check status of async job.

**Parameters:**
- `jobId` (string, required): Job ID from async generation

**Response includes:**
- Slide generation status
- Narration status (if applicable)
- Download URLs (when completed)

**Example:**
```
Use jobs_get with:
- jobId: "abc123..."
```

### slide_references_search (Pro subscription)

Search 20,000+ real, reviewed slides from 500+ published decks to use as structure references. At most two slides per deck.

**Parameters (all optional):** `slideType`, `narrativeRole`, `deckType`, `chartType`, `layoutPattern`, `query` (free text), `limit` (1-20, default 8). Allowed values are listed in [api-reference.md](api-reference.md#8-search-slide-references).

**Example:**
```
Use slide_references_search with:
- slideType: "waterfall_bridge"
- deckType: "earnings_results"
- query: "revenue bridge"
```

### deck_structure_get (Pro subscription)

Sections with page ranges and every page's slide type, role, layout and caption, for one reference deck.

**Parameters:** `deckSlug` (string, required; from a search result's `deck.slug`)

### slide_reference_get (Pro subscription)

One reference slide: title, layout description, key visual elements, slide type definition, chart types, the PPTX layout spec (element boxes, font sizes, colours, type scale, palette) and the slide image.

**Parameters:** `deckSlug` (string, required), `page` (number, required), `includeImage` (boolean, optional, default true)

**Rules for tools 8-10:** use references for structure and layout only; write the user's own content. 0 credits for subscribers; without a Pro subscription the tool returns an error with the subscribe link https://2slides.com/pricing.

## Troubleshooting

### Tools Not Appearing

1. Verify configuration file syntax is valid JSON
2. For HTTP mode: Check API key is correctly in the URL
3. For npm mode: Ensure API key is correctly set in the `env` section
4. Restart Claude Desktop completely (quit fully, not just close window)
5. Check for error messages in Claude Desktop console

### API Key Issues

- Verify API key is active at https://2slides.com/api
- Check for typos in the configuration
- Ensure no extra quotes or spaces around the key
- For HTTP mode: API key must be in the URL query parameter

### HTTP Mode Issues

- Verify URL format: `https://2slides.com/api/mcp?apikey=YOUR_KEY`
- Check internet connectivity
- Ensure API key has no special characters that need URL encoding

### NPM Mode Issues

- Ensure `npx` is available (requires Node.js)
- Try running `npx 2slides-mcp` manually to check for errors
- Verify internet connection for package download
- Check Node.js version compatibility

## GitHub Repository

For more information, visit: https://github.com/2slides/mcp-2slides
