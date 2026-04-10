# Financial Agent - Personal Finance CLI

A lightweight, offline, single-user CLI application for managing personal finances locally. No cloud, no API keys, no subscription required.

## Features

✅ **Offline-First**: Everything runs locally on your machine
✅ **Multi-Bank Support**: Learns document formats automatically
✅ **Smart Categorization**: Uses local LLM (Ollama + Mistral) for intelligent categorization
✅ **Normalized Database**: SQLite with audit trail and validation logging
✅ **User Control**: Override, correct, and validate any transaction
✅ **Privacy**: All data stays on your device

## Quick Start

### 1. Prerequisites

- Python 3.9+
- Ollama (for LLM features)
- ~500MB free disk space

### 2. Install Ollama

```bash
# macOS / Linux / Windows
curl -fsSL https://ollama.ai/install.sh | sh

# Or download from: https://ollama.ai
```

### 3. Install Dependencies

```bash
cd financial_agent
pip install -r requirements.txt
```

### 4. Initialize Database

```bash
python main.py init
```

### 5. Start Ollama

In a separate terminal:

```bash
ollama serve
```

Download Mistral model (first time only):

```bash
ollama pull mistral
```

### 6. Check System Status

```bash
python main.py check
```

## Usage

### Import Transactions

```bash
# From CSV file
python main.py import-file data/chase_statement.csv --account-id 1 --auto-categorize

# Manual entry
python main.py manual-entry \
  --account-id 1 \
  --date 2024-01-15 \
  --merchant "Starbucks" \
  --amount 5.50 \
  --category "Coffee & Cafes"
```

### View Transactions

```bash
# List recent transactions
python main.py list-transactions --limit 50

# Filter by account
python main.py list-transactions --account-id 1
```

### Manage Data

```bash
# List available categories
python main.py list-categories

# Edit transaction category
python main.py edit-category 123 "Groceries" --validate

# View spending summary
python main.py summary

# Filter summary by account
python main.py summary --account-id 1
```

### Setup

```bash
# Add new account
python main.py account-add Chase checking --account-number "****1234"

# Check system status
python main.py check
```

## Project Structure

```
financial_agent/
├── financial_agent/
│   ├── __init__.py           # Package init
│   ├── cli.py                # Main CLI interface (Typer)
│   ├── database.py           # Database models & queries
│   ├── parser.py             # Document parsing (CSV, PDF)
│   ├── llm.py                # LLM integration (Ollama)
│   └── handlers.py           # Business logic (future)
├── .data/                    # Local data storage
├── main.py                   # Entry point
├── requirements.txt          # Dependencies
└── README.md                 # This file
```

## Database Schema

### Accounts
- `id` - Primary key
- `bank_name` - Bank name (e.g., Chase, AMEX)
- `account_type` - checking, savings, credit
- `account_number` - Last 4 digits (optional)

### Transactions
- `id` - Primary key
- `account_id` - Foreign key to accounts
- `date` - Transaction date
- `amount` - Transaction amount
- `merchant` - Merchant/vendor name
- `category_id` - Foreign key to categories
- `is_validated` - User-confirmed flag
- `confidence` - LLM confidence score
- `metadata` - JSON for bank-specific fields

### Categories
- `id` - Primary key
- `name` - Category name (e.g., "Groceries")
- `parent_id` - Parent category (for hierarchies)

### Validation Log
- `transaction_id` - Transaction being modified
- `field_name` - Field that changed
- `old_value` - Previous value
- `new_value` - New value
- `changed_at` - Timestamp

## Supported File Formats

### CSV
- Auto-detects columns: Date, Merchant, Amount
- Supports multiple header formats from different banks
- Example:
  ```
  Date,Description,Amount
  2024-01-15,STARBKS #1234,5.50
  2024-01-16,GROCERY STORE,42.30
  ```

### PDF
- Extracts text and tables
- Detects bank schema automatically
- Confidence scores indicate parsing quality

### Manual Entry
- Type transactions directly via CLI
- Validates date format (YYYY-MM-DD)
- Supports categorization

## Troubleshooting

### "Ollama not running"
```bash
# Start Ollama in a new terminal
ollama serve

# Or check status
python main.py check
```

### "Mistral model not found"
```bash
# Download model
ollama pull mistral
```

### Database not found
```bash
# Initialize database
python main.py init
```

### CSV parsing fails
- Ensure CSV has headers
- Check column names contain: date, merchant/description, amount
- Try exporting from your bank as UTF-8 CSV

### Low categorization accuracy
- Transaction merchant names affect accuracy
- LLM learns from your corrections
- You can always manually override categories

## Architecture Decisions

### Why Ollama + Mistral?
- ✅ Free, open-source
- ✅ Runs entirely locally
- ✅ Excellent document parsing
- ✅ No privacy concerns
- ✅ No API costs

### Why SQLite?
- ✅ Zero setup (built-in to Python)
- ✅ Single file = easy backup
- ✅ Handles 100k+ transactions easily
- ✅ Full SQL support
- ✅ Portable across platforms

### Why CLI?
- ✅ Minimal dependencies
- ✅ Easy to script/automate
- ✅ Works over SSH
- ✅ No web server needed
- ✅ Fast and lightweight

## Future Enhancements

- [ ] Web dashboard (optional)
- [ ] Spending forecasts
- [ ] Pattern detection
- [ ] Investment tracking
- [ ] Budget alerts
- [ ] Data backup automation
- [ ] Custom plugins
- [ ] Chart exports (PNG/PDF)
- [ ] Duplicate detection
- [ ] Bulk corrections

## Getting Help

```bash
# Show all commands
python main.py --help

# Get help for specific command
python main.py import-file --help
```

## Data Location

- Database: `~/.finance-agent/finance.db`
- All data is stored locally on your machine
- Back up by copying `~/.finance-agent/` folder

## License

MIT License

---

**Built with ❤️ for personal finance privacy and control.**
