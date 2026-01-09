# openEHR SQL-to-Template Mapping Engine

An AI-powered integration engine that analyzes SQL schemas, matches them to openEHR templates, and generates data transformation code automatically.

## Project Scope

This prototype demonstrates an intelligent ETL system that:
1. **Analyzes SQL schemas** - Extracts tables, columns, and relationships
2. **Finds compatible openEHR templates** - Identifies which templates can accept the SQL data
3. **Creates data mappings** - Maps SQL columns to openEHR data points
4. **Generates transformation code** - Produces Python methods to transform SQL data to openEHR format
5. **Designs SQL views** - Creates views that combine data for each template

## Quick Start

### Installation

```bash
uv sync
```

### Configuration

Create a `.env` file with your LLM credentials:

```bash
# For Claude (recommended)
ANTHROPIC_API_KEY=your-claude-key

# For OpenAI
OPENAI_API_KEY=your-openai-key

# For Ollama (local, free)
OLLAMA_API_URL=http://localhost:11434

# Flask session secret (optional)
FLASK_SECRET_KEY=your-secret-key
```

#### LLM Setup via .env

**Claude (Recommended):**
- Get API key from https://console.anthropic.com
- Add to `.env`: `ANTHROPIC_API_KEY=sk-ant-...`
- Models available: claude-opus-4-1, claude-sonnet-4.5, claude-haiku

**OpenAI:**
- Get API key from https://platform.openai.com/api-keys
- Add to `.env`: `OPENAI_API_KEY=sk-...`
- Models available: gpt-4o, gpt-4-turbo, gpt-4, gpt-3.5-turbo

**Ollama (Local - Free):**
1. Download from https://ollama.ai
2. Pull a model:
   ```bash
   ollama pull llama2    # or mistral, neural-chat, etc.
   ```
3. Start server:
   ```bash
   ollama serve
   ```
4. Add to `.env`: `OLLAMA_API_URL=http://localhost:11434`
5. Models available: llama2, mistral, neural-chat

### Run the Application

```bash
uv run python app.py
```

Open http://localhost:5000 in your browser.

## User Workflow

### 5-Step Process

1. **Select Provider & Model** - Choose Claude, OpenAI, or Ollama + specific model
2. **Upload SQL Schema** - Upload your `.sql` file (drag & drop or browse)
3. **View Templates** - See compatible openEHR templates with compatibility badges
4. **View Mappings** - See generated mappings and Python transformation code
5. **Export Config** - Download mapping configuration as JSON

## System Architecture

### Three Main Components

**1. LLM Integration (llm_factory.py)**
- Factory pattern for creating LLM instances
- Supports Claude, OpenAI, Ollama
- Configurable temperature and parameters

**2. SQL Analyzer (sql_analyzer.py)**
- Analyzes SQL schemas using LangChain
- Extracts tables, columns, data types, descriptions
- Returns structured SqlModel objects
- Caches results to avoid re-analysis

**3. Template Mapper & Code Generator**
- Finds compatible openEHR templates
- Creates SQL-to-openEHR mappings
- Generates Python transformation methods
- Produces SQL views for data consolidation

### Data Flow

```
Upload SQL
  |
  v
Analyze Schema (LLM)
  |
  v
Find Compatible Templates
  |
  v
For Each Template:
  - Generate SQL View
  - Create Data Mappings
  - Generate Python Methods
  |
  v
Export Configuration (JSON)
```

## API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/` | GET | Home page with setup and file upload |
| `/template-details` | GET | Template details and mappings page |
| `/api/models/<provider>` | GET | Get available models for provider |
| `/api/upload-schema` | POST | Upload and analyze SQL schema |
| `/api/template/<id>` | GET | Get template with mappings and code |
| `/api/export/<id>` | GET | Export mapping config as JSON |

## Performance

- **SQL Upload & Analysis:** 10-30 seconds (first AI analysis)
- **First Template Details:** 10-30 seconds (mapping + code generation)
- **Subsequent Templates:** 1-2 seconds (cached SQL analysis)
- **Export Configuration:** < 1 second (all cached)

## Features

### Web Interface

- **Provider Selection** - Claude, OpenAI, Ollama
- **Model Selection** - Dynamic loading based on provider
- **File Upload** - Drag & drop, size limit 16MB
- **Template Display** - Grid layout with compatibility badges
- **Mapping Visualization** - SQL columns -> openEHR paths
- **Code Generation** - Python transformation methods
- **Copy to Clipboard** - SQL, code, and JSON export
- **Responsive Design** - Desktop, tablet, mobile
- **Error Handling** - Clear messages with debugging info

### Backend Features

- **Session-Based Caching** - SQL analysis cached to prevent re-computation
- **LLM Abstraction** - Easy switching between providers
- **Type Hints** - Full type annotations throughout
- **Error Recovery** - Graceful timeout handling (15 min default)
- **Security** - File upload validation, HTML escaping

## Project Structure

```
openehr_mapping_via_AI/
├── app.py                      # Flask application (280 lines)
├── llm_factory.py              # LLM provider factory
├── sql_analyzer.py             # SQL schema analyzer
├── data_model/
│   ├── sql_model.py           # SQL Pydantic models
│   └── openehr_model.py       # openEHR templates
├── templates/
│   ├── base.html              # Base layout template
│   ├── index.html             # Home/setup page
│   └── template_details.html  # Template details page
├── static/
│   ├── css/
│   │   ├── style.css         # Global styles (500+ lines)
│   │   └── template_details.css  # Details page (400+ lines)
│   └── js/
│       ├── main.js           # Shared utilities (60 lines)
│       ├── index.js          # Index page logic (250+ lines)
│       └── template_details.js   # Details logic (250+ lines)
├── data/
│   └── schema.sql            # Sample SQL schema
└── README.md                 # This file
```

## Development

### Code Quality Standards

Follow guidelines in `CLAUDE.md`:
- Type hints on all functions
- Docstrings on public APIs
- 88-character line length maximum
- PEP 8 naming conventions (snake_case, PascalCase, UPPER_SNAKE_CASE)

### Tools & Commands

```bash
# Install dependencies
uv sync

# Format code
uv run ruff format .

# Check code style
uv run ruff check .

# Type checking
uv run pyright

# Run tests
uv run pytest
```

### Package Management

- **ONLY use `uv`**, never `pip`
- Installation: `uv add package`
- Running tools: `uv run tool`
- Upgrading: `uv add --dev package --upgrade-package package`



## Further Improvements

### Short Term
- **Use Real Templates** - Integrate actual clinical openEHR templates instead of test data
- **Investigate Union Rules** - Create rules to handle one-to-many and many-to-many relationships
- **Build ETL Part** - Complete ETL engine to execute generated Python methods against live database

### Medium Term
- **Agent Loop** - Automated testing and fixing of generated Python methods
  - Execute generated code with test data
  - Validate output against template requirements
  - Automatically fix errors and regenerate
- **Database Caching** - Store analysis results in database for faster retrieval
- **Async Processing** - Queue long-running operations for background processing

### Long Term
- **Production Deployment** - Containerization, load balancing, monitoring
- **Advanced Mapping** - Handle complex clinical scenarios
- **User Management** - Multi-user support with permissions
- **Audit Logging** - Complete audit trail of all operations


## License

See project LICENSE file.
