"""Superseded on 2026-12-04 by chapter_skip.py, which builds the same per-tutorial prompts plus the per-chapter
prompts, and owns Hub_000_{DIT,KAI,SEO,LED}.bin.zst and System_Hub.msbt.zst. This file now only runs chapter_skip.py,
so an old run order cannot drop the chapter prompts. The original text of this script is in git history (63ff59f)."""
import runpy
runpy.run_path('/home/claude/p1rec/chapter_skip.py', run_name='__main__')
