# Quick Start Guide

## 5 Minutes to Your First Run

### 1. Clone and Setup
```bash
git clone https://github.com/yourusername/ai-coding-agent.git
cd ai-coding-agent
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Get Gemini API Key
1. Go to https://aistudio.google.com/app/apikey
2. Create a new API key
3. Copy it to `.env`:
   ```bash
   cp .env.example .env
   # Edit .env with your key
   ```

### 3. Run First Test
```bash
# Mock mode (no API calls)
python main.py --repo-path /path/to/your/repo --mock
```

### 4. Run with Real Gemini
```bash
# Once your API key is set
python main.py --repo-path /path/to/your/repo
```

## Common Scenarios

### "I want to add tags to my notes app"
```bash
python main.py --repo-path ../note-assessment --request "Add tags to notes"
```

### "I want to add search functionality"
```bash
python main.py --repo-path ../note-assessment --request "Add search by title and content"
```

### "Run without asking for confirmation"
```bash
python main.py --repo-path ../note-assessment --request "Add tags" --non-interactive
```

### "Test without using API credits"
```bash
python main.py --repo-path ../note-assessment --mock
```

## Where to Find Outputs

- **Summary**: `output/summary.md`
- **Detailed Report**: `output/report.json`
- **Execution Plan**: `output/plan.json`
- **Logs**: `output/agent.log`
- **Backups**: `output/.agent_backup/`

## Troubleshooting

### Gemini API Quota Error
Use mock mode: `--mock`

### Repository Not Found
Use absolute path: `--repo-path /full/path/to/repo`

### Python Version Error
Ensure Python 3.11+: `python --version`
