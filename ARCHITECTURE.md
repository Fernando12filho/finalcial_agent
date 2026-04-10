# Financial Agent - Architecture & Implementation Guide

## Project Overview

**Financial Agent** is an offline-first, personal finance management CLI application built with:

- **Python 3.9+** - Core language
- **SQLite** - Local database
- **Ollama + Mistral 7B** - Local LLM for AI categorization
- **Typer** - CLI framework
- **Rich** - Terminal UI components
- **Pandas** - CSV parsing

## Directory Structure

```
financial_agent/
├── financial_agent/
│   ├── __init__.py              # Package initialization
│   ├── cli.py                   # Main CLI commands (Typer app)
│   ├── database.py              # Database layer (SQLite)
│   ├── parser.py                # Document parsing (CSV, PDF)
│   ├── llm.py                   # LLM integration (Ollama)
│   ├── utils.py                 # Utility functions
│   ├── sample_data.py           # Sample data generator
│   └── (handlers.py)            # [Future] Business logic
├── main.py                      # Entry point
├── setup.sh                     # Automated setup (macOS)
├── sample_data.csv              # Sample import data
├── requirements.txt             # Python dependencies
├── README.md                    # Project overview
├── GETTING_STARTED.md           # Quick start guide
├── ARCHITECTURE.md              # This file
├── EXECUTIVE_SUMMARY.md         # Design decisions
└── .data/                       # Local data directory
    └── finance.db               # SQLite database
```

## Core Modules

### 1. Database (`database.py`)

**Responsibility**: All database operations and schema management

**Key Functions**:
- `init_db()` - Create/initialize database schema
- `add_account()` - Create new bank account
- `add_transaction()` - Insert transaction record
- `get_transactions()` - Query transactions with filtering
- `update_transaction()` - Update category/validation status
- `get_category_by_name()` - Lookup category ID
- `list_categories()` - Get all categories

**Database Schema**:
```sql
accounts          -- Bank accounts (Chase, AMEX, etc.)
├── id (PK)
├── bank_name
├── account_type (checking/savings/credit)
└── account_number

transactions      -- Individual transactions
├── id (PK)
├── account_id (FK)
├── date
├── amount
├── merchant
├── category_id (FK)
├── is_validated (bool)
├── confidence (0.0-1.0)
└── metadata (JSON)

categories        -- Budget categories
├── id (PK)
├── name (UNIQUE)
└── parent_id (FK) [hierarchies]

parsing_rules     -- Learned bank formats
├── id (PK)
├── bank_name
├── date_format
├── column_mapping
└── confidence

validation_log    -- Audit trail
├── id (PK)
├── transaction_id (FK)
├── field_name
├── old_value
└── changed_at
```

### 2. Parser (`parser.py`)

**Responsibility**: Parse financial documents (CSV, PDF, manual entry)

**Key Classes**:
- `Transaction` - Data model for parsed transaction
- `DocumentParser` - Main parser with static methods

**Key Methods**:
- `parse_csv()` - Auto-detect columns and parse CSV
- `parse_pdf()` - Extract text/tables from PDF
- `parse_manual_entry()` - Validate & create manual transaction
- `parse_file()` - Route to appropriate parser

**Features**:
- Auto-detects columns (Date, Merchant, Amount)
- Handles multiple date formats
- Graceful error handling
- Returns text sample for schema detection

### 3. LLM Integration (`llm.py`)

**Responsibility**: Interface with Ollama for AI-powered features

**Key Functions**:
- `check_ollama_running()` - Verify Ollama is available
- `categorize_transaction()` - AI category suggestion
- `detect_bank_schema()` - Parse document structure
- `test_ollama()` - System health check

**Models & Data**:
- `OllamaResponse` - Category prediction with confidence
- `SchemaDetection` - Bank format detection results

**Fallbacks**:
- Returns "Other" category if Ollama unavailable
- Confidence score 0.0 when offline
- Includes reasoning for each prediction

### 4. CLI (`cli.py`)

**Responsibility**: User-facing command interface

**Command Groups**:

**Setup**:
- `init` - Initialize database
- `check` - System status

**Accounts**:
- `account-add` - Create new account

**Import**:
- `import-file` - Import CSV/PDF
- `manual-entry` - Add single transaction

**Data Management**:
- `list-transactions` - View transactions
- `edit-category` - Correct categorization
- `list-categories` - Show available categories

**Analysis**:
- `summary` - Quick overview
- `monthly-report` - Detailed breakdown
- `top-merchants` - Spending by vendor
- `spending-trend` - Historical analysis
- `data-quality` - Quality metrics

### 5. Utilities (`utils.py`)

**Responsibility**: Helper functions and shared logic

**Key Functions**:
- `format_currency()` - Format amounts as "$X.XX"
- `parse_date()` - Multi-format date parsing
- `group_transactions_by_month()` - Time-based grouping
- `calculate_spending_trend()` - Trend analysis
- `detect_duplicate_transactions()` - Quality check
- `load_config()` / `save_config()` - Configuration management

**Configuration**:
- Stored in `~/.finance-agent/config.json`
- Defaults: Ollama URL, model name, currency, LLM settings

### 6. Sample Data Generator (`sample_data.py`)

**Responsibility**: Create realistic test data

**Features**:
- Generate transactions by category
- Realistic merchant names
- Historical data (configurable range)
- Confidence scores

**Usage**:
```bash
python main.py generate --days-back 90 --transactions-per-day 3.5
```

## Data Flow Diagrams

### Import Flow

```
User File (CSV/PDF)
    ↓
DocumentParser.parse_file()
    ↓ [Extract transactions]
LLM Schema Detection (PDF only)
    ↓
For each transaction:
  - Extract: date, merchant, amount
  - Categorize: send to LLM
  - Store: in database
    ↓
Display summary
    ↓
Database Updated ✓
```

### Categorization Flow

```
Transaction (merchant, amount)
    ↓
categorize_transaction()
    ↓
[Ollama Connection Check]
    ├── Not Running → Return "Other" (confidence 0.0)
    └── Running → Send to LLM
        ↓
    [LLM Processing]
        ↓
    Response: {category, confidence, reasoning}
        ↓
    Parse & Validate JSON
        ↓
    Return OllamaResponse
        ↓
Store in database with confidence score
```

### Query & Reporting Flow

```
get_transactions(filters)
    ↓
[SQLite Query with JOINs]
    ├── transactions table
    ├── JOIN categories
    └── Sorted by date DESC
        ↓
Transform to list of dicts
    ↓
[Analysis Functions]
    ├── group_by_category()
    ├── sum_by_merchant()
    └── trend_analysis()
        ↓
Format & Display
```

## Workflow Examples

### Example 1: Import Bank Statement

```bash
# 1. Export CSV from Chase website
# ~ Downloads/chase_statement_jan2024.csv

# 2. Import into app
python main.py import-file ~/Downloads/chase_statement_jan2024.csv --account-id 1

# Output:
# ✓ Found 47 transactions
# ✓ Imported 47 transactions

# 3. View data
python main.py list-transactions --account-id 1 --limit 20

# 4. Fix any misclassifications
python main.py edit-category 5 "Restaurants" --validate
python main.py edit-category 12 "Gas" --validate

# 5. Generate report
python main.py monthly-report
```

### Example 2: Correct Duplicates

```bash
# 1. Check data quality
python main.py data-quality

# Output:
# Total Transactions: 250
# Duplicates Found: 3

# 2. Manually delete (or update): TBD method

# 3. Verify
python main.py data-quality
```

### Example 3: Track Monthly Budget

```bash
# 1. View last month
python main.py monthly-report --year-month 2024-01

# 2. Top merchants
python main.py top-merchants --limit 20

# 3. Spending trend
python main.py spending-trend

# 4. Identify areas to reduce:
# If "Restaurants" > $500/month, consider cooking more
# If "Coffee & Cafes" > $100/month, consider home brewed
```

## Configuration

### Default Config

File: `~/.finance-agent/config.json`

```json
{
  "ollama_base_url": "http://localhost:11434",
  "model": "mistral",
  "default_currency": "USD",
  "date_format": "%Y-%m-%d",
  "enable_llm_categorization": true,
  "auto_validate_high_confidence": false,
  "confidence_threshold": 0.85
}
```

### Customization

Edit config.json:
```bash
# Change Ollama host
{"ollama_base_url": "http://192.168.1.100:11434"}

# Disable AI categorization
{"enable_llm_categorization": false}

# Auto-validate high confidence predictions
{"auto_validate_high_confidence": true}
```

## Error Handling

### Graceful Fallbacks

1. **Ollama not running**
   - LLM categorization disabled
   - User can manually categorize
   - Returns confidence 0.0

2. **Unparseable document**
   - Returns empty transaction list
   - Suggests alternative (CSV export, manual entry)
   - User can try again

3. **Invalid date format**
   - Tries multiple formats
   - Rejects if no match
   - Prompts user for help

4. **Database error**
   - Logs error
   - Suggests re-initialization
   - `python main.py init`

## Performance Considerations

### Database
- SQLite efficient for <100k transactions
- Indexed on account_id, category_id, date
- Full-text search possible (future)

### LLM
- ~5-10 transactions/minute on CPU
- 30-60 seconds for batch of 100
- Plan accordingly for large imports

### Memory
- ~500MB minimum (Python + Ollama)
- 1GB+ recommended
- Streaming mode for large imports (future)

## Security & Privacy

### Design Principles
- ✅ All data stored locally
- ✅ No cloud uploads, no API keys
- ✅ No tracking, no analytics
- ✅ File-based database (can be encrypted)

### Recommended
1. Set file permissions:
   ```bash
   chmod 700 ~/.finance-agent
   ```

2. Backup regularly:
   ```bash
   cp -r ~/.finance-agent ~/Backups/$(date +%Y%m%d)
   ```

3. Encrypt database (optional):
   ```bash
   # Use SQLite encryption tool or container-level encryption
   ```

## Future Enhancements (Phase 2+)

### Phase 2: Polish
- [ ] Rich formatting improvements
- [ ] Duplicate detection & removal
- [ ] Receipt OCR integration
- [ ] Bulk corrections
- [ ] Scheduled imports
- [ ] CSV exports

### Phase 3: Insights
- [ ] Excel/PDF report generation
- [ ] Charts and visualizations
- [ ] Budget tracking & alerts
- [ ] Investment portfolio tracking
- [ ] Custom queries UI

### Phase 4: Advanced
- [ ] Forecasting (predict next month spending)
- [ ] Pattern detection ("you always spend $X on coffee")
- [ ] Backup automation
- [ ] Settings/preferences UI
- [ ] Plugin system
- [ ] Multi-user support (shared budgets)
- [ ] Mobile app (read-only)

## Testing Strategy

### Unit Tests (Planned)
```bash
pytest tests/
```

### Manual Testing Checklist
- [ ] Import CSV with different formats
- [ ] Categorize without Ollama
- [ ] Edit and validate transactions
- [ ] Generate monthly reports
- [ ] Check data quality
- [ ] Handle duplicate detection

### Sample Data for QA
```bash
python main.py generate --days-back 180 --transactions-per-day 4
```

## Development Workflow

### Adding New Features

1. **New CLI Command**: Add to `cli.py` with @app.command decorator
2. **Database Change**: Modify `database.py` schema
3. **Business Logic**: Add to `utils.py` helper functions
4. **Documentation**: Update README.md and GETTING_STARTED.md

### Example: Add "Budget" Feature

1. **Database** (`database.py`):
   ```python
   CREATE TABLE budgets (
       id INTEGER PRIMARY KEY,
       account_id INTEGER,
       category_id INTEGER,
       monthly_limit REAL,
       created_at TIMESTAMP
   );
   ```

2. **Utilities** (`utils.py`):
   ```python
   def check_budget_status(category_id, month):
       # Compare spending vs budget
       pass
   ```

3. **CLI** (`cli.py`):
   ```python
   @app.command()
   def budget_set(category, amount):
       # Store budget
       pass
   ```

## Deployment

### Single User (Current)
- Install locally on machine
- Data in `~/.finance-agent/`
- No server required

### Future: Multi-User
- Move database to shared location
- Add user authentication
- Implement role-based access

## Resources

- **Ollama**: https://ollama.ai
- **SQLite**: https://sqlite.org
- **Typer**: https://typer.tiangolo.com
- **Rich**: https://rich.readthedocs.io
- **Pandas**: https://pandas.pydata.org

## Contributing

Guidelines for extending:
1. Follow existing patterns
2. Add docstrings
3. Handle errors gracefully
4. Test locally before committing
5. Update documentation

---

**Last Updated**: April 2026
