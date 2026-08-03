# AI Coding Agent

An intelligent agent that autonomously explores, understands, and modifies codebases based on natural language requests. Built for the AI Coding Agent Assessment.

## Overview

This AI agent can:
- **Explore** any Node.js/Express repository to understand its structure
- **Analyze** the codebase using Google's Gemini AI
- **Plan** modifications based on user requests
- **Execute** changes safely with backup and rollback
- **Verify** that changes work correctly
- **Report** all changes made

## Architecture

The agent follows a modular pipeline architecture:

```
User Request
    │
    ▼
┌─────────────────┐
│  1. Explorer    │ → Scans files, detects framework
└─────────────────┘
    │
    ▼
┌─────────────────┐
│  2. Analyzer    │ → Uses Gemini to understand code
└─────────────────┘
    │
    ▼
┌─────────────────┐
│  3. Planner     │ → Generates step-by-step execution plan
└─────────────────┘
    │
    ▼
┌─────────────────┐
│  4. Executor    │ → Applies changes using Gemini
└─────────────────┘
    │
    ▼
┌─────────────────┐
│  5. Verifier    │ → Validates changes
└─────────────────┘
    │
    ▼
┌─────────────────┐
│  6. Reporter    │ → Generates summary report
└─────────────────┘
    │
    ▼
   Output
```

### Component Details

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Explorer** | Python (Pathlib) | Scans repository, identifies key files, detects framework |
| **Analyzer** | Python + Gemini API | Understands codebase architecture, endpoints, schema |
| **Planner** | Python + Gemini API | Generates detailed execution plan with file-by-file changes |
| **Executor** | Python + Gemini API | Applies changes, creates backups, tracks modifications |
| **Verifier** | Python | Validates syntax, endpoints, and file integrity |
| **Reporter** | Python | Generates JSON and Markdown summaries |

### Prompt Management

All prompts are stored as Markdown files in the `prompts/` directory:

```
prompts/
├── analysis/
│   ├── architecture.md    # Codebase architecture analysis
│   ├── endpoints.md       # API endpoint extraction
│   ├── schema.md          # Data schema analysis
│   └── extensions.md      # Extension point identification
├── execution/
│   ├── modify_file.md     # File modification instructions
│   ├── add_function.md    # Function addition instructions
│   └── create_file.md     # New file creation instructions
├── planning/
│   └── plan.md            # Execution plan generation
├── reporting/
│   └── summary.md         # Summary report generation
└── verification/
    └── verify_changes.md  # Change verification
```

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js (for target repository)
- Gemini API key (free tier available)

### Installation

```bash
# Clone the agent
git clone https://github.com/samsmithkruz/ai-coding-agent.git
cd ai-coding-agent

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env and add your Gemini API key
```

### Get a Gemini API Key

1. Go to [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the key and add it to `.env`:

```bash
# .env file
GEMINI_API_KEY=your-api-key-here
GEMINI_MODEL=gemini-2.0-flash
LOG_LEVEL=INFO
```

### Run Health Check (Doctor)

Before running the agent, verify everything is set up correctly:

```bash
python main.py doctor
```

This will check:
- ✅ Python version
- ✅ Dependencies
- ✅ Directory structure
- ✅ Config file
- ✅ API key
- ✅ Gemini API connection
- ✅ Prompt files
- ✅ Output directory
- ✅ Repository access

## Usage Examples

### Basic Commands

```bash
# Health check
python main.py doctor

# Run all tests
python run_tests.py

# Run the agent interactively
python main.py

# Specify repository and request
python main.py --repo-path ../node-easy-notes-app --request "Add tags and search"

# Use mock mode (no Gemini API calls)
python main.py --repo-path ../node-easy-notes-app --mock

# Non-interactive mode (no confirmations)
python main.py --repo-path ../node-easy-notes-app --request "Add tags" --non-interactive
```

### Example Session

```bash
$ python main.py --repo-path ../note-assessment

🤖 AI Coding Agent
📁 Repository: /Users/user/note-assessment
🔧 Mode: Live (Gemini)
💬 Interactive: Yes

🔹 Phase 1: Exploring repository...
✅ Found 7 key files

🔹 Phase 2: Analyzing codebase...
✅ Analysis complete
📊 Framework: Express.js, Database: MongoDB

🔹 Phase 3: Generating execution plan...
💬 What would you like me to do?
> Improve the application so users can better organise and search their notes.

📋 Execution Plan:
1. Modify app/models/note.model.js - Add tags field
2. Modify app/controllers/note.controller.js - Add search/filter
3. Modify app/routes/note.routes.js - Add /notes/tags

Do you want to proceed with these changes? (y/n): y

🔹 Phase 4: Executing plan...
✅ All changes applied successfully!

🔹 Phase 5: Verifying changes...
✅ All verification checks passed!

🔹 Phase 6: Generating report...
✅ Report generated

✅ Agent pipeline completed successfully!
```

## Testing

### Health Check (Doctor)

```bash
python main.py doctor
```

### Run All Tests

```bash
python run_tests.py
```

### Run Individual Tests

```bash
python -m tests.test_explorer
python -m tests.test_analyzer
python -m tests.test_planner
python -m tests.test_executor
python -m tests.test_verifier
python -m tests.test_reporter
python -m tests.test_integration
```

### Test Structure

```
tests/
├── test_doctor.py          # Health check
├── test_explorer.py        # Explorer tests
├── test_analyzer.py        # Analyzer tests
├── test_planner.py         # Planner tests
├── test_executor.py        # Executor tests
├── test_verifier.py        # Verifier tests
├── test_reporter.py        # Reporter tests
└── test_integration.py     # Full pipeline integration test
```

## Output Files

After running, the agent creates these files in the `output/` directory:

| File | Description |
|------|-------------|
| `summary.md` | Human-readable summary of changes |
| `report.json` | Complete structured report |
| `plan.json` | Execution plan used |
| `agent.log` | Detailed execution log |
| `.agent_backup/` | Original files (for rollback) |

## Safety Features

- **Backup**: All files are backed up before modification
- **Rollback**: Changes can be reverted
- **Verification**: Syntax and endpoint validation
- **Confirmations**: Interactive mode asks for approval
- **Logging**: Detailed logs for debugging

## Assumptions & Trade-offs

### Assumptions
- Target repository is a Node.js/Express application
- MongoDB/Mongoose is used for data persistence
- The repository follows standard MVC structure
- Gemini API is available (or mock mode is used)

### Trade-offs
- **Mock Mode**: Simulates Gemini responses for testing when API quota is limited
- **Framework Support**: Currently optimized for Node.js/Express, but can be extended
- **Error Recovery**: Basic rollback, but manual intervention may be needed

## Customization

### Custom Prompts

All prompts are stored as Markdown files in `prompts/`. To customize:

```bash
# Edit analysis prompts
prompts/analysis/architecture.md
prompts/analysis/endpoints.md
prompts/analysis/schema.md

# Edit execution prompts
prompts/execution/modify_file.md
prompts/execution/add_function.md
prompts/execution/create_file.md

# Edit planning prompt
prompts/planning/plan.md
```


## License

MIT License - See LICENSE file for details.

## Support

For issues or questions:
- Open an issue on GitHub
- Review logs in `output/agent.log`
- Run `python main.py doctor` for diagnostics
- Check documentation in this README

---

**Built with ❤️ for the AI Coding Agent Assessment**