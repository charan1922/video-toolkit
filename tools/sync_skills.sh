#!/usr/bin/env bash
# Keep the two skill folders identical: .claude/skills (read by Claude Code) and .agents/skills (read by Codex).
# Edit or add skills in .claude/skills, then run:  bash tools/sync_skills.sh
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
rm -rf "$ROOT/.agents/skills"
mkdir -p "$ROOT/.agents"
cp -r "$ROOT/.claude/skills" "$ROOT/.agents/skills"
diff -rq "$ROOT/.claude/skills" "$ROOT/.agents/skills" && echo "skills in sync: $(ls "$ROOT/.claude/skills" | wc -l)"
