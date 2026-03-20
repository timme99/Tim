---
name: notebooklm
description: Automate NotebookLM via the unofficial notebooklm-py API. Create notebooks, add YouTube URLs as sources, request AI analysis, and generate deliverables (infographics, slide decks, flashcards, audio overviews, mind maps). Requires prior authentication via `notebooklm login`.
---

# NotebookLM Skill

Automates Google NotebookLM using the unofficial `notebooklm-py` library by Teng Lin. Supports the full pipeline: create notebook → ingest YouTube sources → analyze → generate deliverables.

## Authentication Requirement

**This skill requires prior login.** If the user has not authenticated yet, instruct them:

> Please open a **separate terminal window** and run:
> ```bash
> notebooklm login
> ```
> This will open a browser for Google account authentication. Complete the sign-in, then return here and let me know when done.

You can check if credentials exist:
```bash
python3 -c "from notebooklm import NotebookLMClient; import asyncio; asyncio.run(NotebookLMClient.from_storage())" 2>&1
```
If it fails with an auth error, prompt the user to run `notebooklm login`.

## Commands

All commands use the skill script:
```bash
python3 ~/.claude/skills/notebooklm/notebooklm_skill.py <command> [args]
```

---

### 1. Create a Notebook

```bash
python3 ~/.claude/skills/notebooklm/notebooklm_skill.py create-notebook "My Research Topic"
```

Output (JSON):
```json
{"id": "<notebook_id>", "name": "My Research Topic", "status": "created"}
```

Save the `id` — you'll need it for subsequent commands.

---

### 2. Add YouTube Sources

```bash
python3 ~/.claude/skills/notebooklm/notebooklm_skill.py add-sources <notebook_id> \
  "https://youtube.com/watch?v=AAA" \
  "https://youtube.com/watch?v=BBB" \
  "https://youtube.com/watch?v=CCC"
```

- Adds each URL and waits for processing before continuing
- Returns JSON with success/error status per URL

---

### 3. Ask for Analysis

```bash
python3 ~/.claude/skills/notebooklm/notebooklm_skill.py ask <notebook_id> \
  "What are the top trends and key findings across all these videos?"
```

Returns the full text analysis from NotebookLM.

---

### 4. Generate a Deliverable

```bash
# Infographic
python3 ~/.claude/skills/notebooklm/notebooklm_skill.py generate <notebook_id> infographic \
  --output ./infographic.png

# Slide deck
python3 ~/.claude/skills/notebooklm/notebooklm_skill.py generate <notebook_id> slide_deck \
  --output ./slides.pdf

# Flashcards
python3 ~/.claude/skills/notebooklm/notebooklm_skill.py generate <notebook_id> flashcards \
  --output ./flashcards.json

# Audio overview
python3 ~/.claude/skills/notebooklm/notebooklm_skill.py generate <notebook_id> audio \
  --output ./overview.mp3 --style deep-dive

# Mind map
python3 ~/.claude/skills/notebooklm/notebooklm_skill.py generate <notebook_id> mind_map \
  --output ./mindmap.json
```

---

### 5. Full Pipeline (End-to-End)

Run the complete workflow in one command:

```bash
python3 ~/.claude/skills/notebooklm/notebooklm_skill.py pipeline "Research: AI Agents" \
  --urls "https://youtube.com/watch?v=..." "https://youtube.com/watch?v=..." \
  --question "What are the top findings and emerging trends?" \
  --artifacts infographic slide_deck \
  --output-dir ./research_output
```

---

## Infographic Style Notes

NotebookLM generates infographics automatically. The visual style (e.g. chalkboard/handwritten) **cannot be directly controlled** via the API — this is determined by NotebookLM's internal rendering. However, you can influence the **content framing** through the analysis question:

> "Summarize the top findings in a visual, hand-drawn chalkboard style — use simple concepts, icons, and short labels suitable for an infographic."

This shapes what NotebookLM includes in the infographic content.

---

## Full Pipeline Workflow (yt-research → notebooklm)

When the user says something like:
> "Find 25 trending videos on [TOPIC], send to NotebookLM, give me analysis and an infographic"

Follow these steps:

**Step 1: Research YouTube**
```bash
python3 ~/.claude/skills/yt-research/yt_research.py "<TOPIC>" -n 25 --json > /tmp/yt_results.json
```

**Step 2: Extract URLs**
Parse the JSON and extract all `url` fields.

**Step 3: Run the pipeline**
```bash
python3 ~/.claude/skills/notebooklm/notebooklm_skill.py pipeline "<TOPIC> Research" \
  --urls <url1> <url2> ... <url25> \
  --question "What are the top trends, key findings, and most notable patterns across these videos? Summarize visually." \
  --artifacts infographic \
  --output-dir ./research_output/<TOPIC>
```

**Step 4: Present results**
- Share the full text analysis from NotebookLM
- Confirm the infographic path and display/link it

---

## Error Handling

| Error | Solution |
|-------|----------|
| `AuthError` / credential failure | Run `notebooklm login` in a terminal |
| `NotFoundError` | Notebook ID is wrong; create a new notebook |
| Source add timeout | Retry with fewer URLs at once |
| Artifact generation error | NotebookLM may need more sources; add at least 3-5 URLs first |

## Dependencies

- `notebooklm-py[browser]` — `pip install "notebooklm-py[browser]"`
- `playwright install chromium`
