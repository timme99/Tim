#!/usr/bin/env bash
# ============================================================
# Research Pipeline Skills — Setup Script
# Installs yt-dlp + notebooklm-py and registers skills globally
# ============================================================
set -euo pipefail

echo "Installing Python dependencies..."
pip install yt-dlp "notebooklm-py[browser]"

echo "Installing Playwright Chromium browser..."
playwright install chromium

echo "Registering skills in ~/.claude/skills/..."
mkdir -p ~/.claude/skills/yt-research ~/.claude/skills/notebooklm

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

cp "$SCRIPT_DIR/yt-research/yt_research.py"      ~/.claude/skills/yt-research/
cp "$SCRIPT_DIR/yt-research/SKILL.md"            ~/.claude/skills/yt-research/
cp "$SCRIPT_DIR/notebooklm/notebooklm_skill.py"  ~/.claude/skills/notebooklm/
cp "$SCRIPT_DIR/notebooklm/SKILL.md"             ~/.claude/skills/notebooklm/

echo ""
echo "Done! Skills installed:"
echo "  ✓ yt-research  (~/.claude/skills/yt-research/)"
echo "  ✓ notebooklm   (~/.claude/skills/notebooklm/)"
echo ""
echo "NEXT STEP — Authenticate with NotebookLM:"
echo "  Open a separate terminal and run:  notebooklm login"
echo ""
