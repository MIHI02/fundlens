# FundLens

An AI analyst for investment documents: ask questions about fund reports and filings,
extract key numbers into a database, and get plain-English summaries.

## Status
- [x] Stage 0: Project setup
- [x] Stage 1: Chat with Claude via the API (`python chat.py`)
- [ ] Stage 2: RAG pipeline over documents
- [ ] Stage 3: Extract numbers into SQL
- [ ] Stage 4: Agent with tools
- [ ] Stage 5: MCP server
- [ ] Stage 6: Tests and evals
- [ ] Stage 7: Docker, CI/CD, deploy
- [ ] Stage 8: Docs and demo

## Setup
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then put your Anthropic API key in .env
python check_setup.py  # confirms the key works
```

> Keep this project out of iCloud-synced folders (Desktop/Documents): iCloud makes
> Python imports extremely slow. It lives at `~/projects/fundlens`.

## Daily start routine
1. Open VS Code → File → Open Folder… → `~/projects/fundlens`
2. Open a terminal: Command + Shift + P → "Terminal: Create New Terminal"
3. `source .venv/bin/activate` (you should see `(.venv)`)
4. Optional: `python check_setup.py`
