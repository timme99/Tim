---
name: yt-research
description: Research YouTube videos by search query. Returns titles, views, author, duration, and URLs. Use for finding trending or relevant videos on any topic. Invoke when the user asks to research, find, or scrape YouTube videos.
---

# YouTube Research Skill

Search YouTube and retrieve video metadata using yt-dlp. Returns structured results including title, author, view count, duration, and URL.

## When to Use

- User asks to "research YouTube for [topic]"
- User wants the "latest trending videos on [topic]"
- User says "find me videos about [topic]"
- User gives the command to use the `yt-research` skill

## IMPORTANT: Missing Topic Check

**If the user does NOT specify a topic or query, you MUST ask:**
> "What topic would you like me to research on YouTube?"

Do not proceed without a topic.

## Workflow

### 1. Run the search

```bash
python3 ~/.claude/skills/yt-research/yt_research.py "<query>" -n <max_results> --json
```

**Examples:**
```bash
# 25 results (default)
python3 ~/.claude/skills/yt-research/yt_research.py "AI agents 2025" --json

# Custom count
python3 ~/.claude/skills/yt-research/yt_research.py "machine learning tutorials" -n 10 --json
```

### 2. Parse the JSON output

The script outputs a JSON array. Each entry contains:

| Field | Description |
|-------|-------------|
| `rank` | Position in results (1-based) |
| `title` | Video title |
| `author` | Channel/uploader name |
| `views` | Formatted view count (e.g., "1.2M") |
| `views_raw` | Raw integer view count |
| `duration` | Formatted duration (e.g., "12:34") |
| `duration_seconds` | Raw duration in seconds |
| `url` | Full YouTube watch URL |
| `video_id` | YouTube video ID |
| `description` | First 200 chars of video description |
| `upload_date` | Upload date (YYYYMMDD format) |

### 3. Present results

Summarize the findings in a clear, readable table or list. Include:
- Total number of results found
- Table with rank, title, author, views, duration
- Full URLs (important for NotebookLM integration)

### 4. Passing to NotebookLM

When the user wants to send results to NotebookLM, extract the `url` fields and pass the array to the `notebooklm` skill.

## Error Handling

- If yt-dlp fails, check that `yt-dlp` is installed: `pip install yt-dlp`
- YouTube may rate-limit searches; reduce `-n` if needed
- Some videos may have missing metadata (shown as "N/A")

## Dependencies

- `yt-dlp` — `pip install yt-dlp`
