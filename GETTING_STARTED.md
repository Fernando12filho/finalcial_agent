# Getting Started with Financial Agent

## Installation

### Option 1: Automated Setup (macOS)

```bash
chmod +x setup.sh
./setup.sh
```

### Option 2: Manual Setup

1. **Create virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install --only-binary :all: -r requirements.txt
   pip install 'click==8.1.7'
   ```

3. **Initialize database:**
   ```bash
   python main.py init
   ```

## Quick Start

### Step 1: Start Ollama (Optional but Recommended)

For AI-powered categorization, start Ollama in a separate terminal:

```bash
ollama serve
```

Then download the Mistral model (one time only):

```bash
ollama pull mistral
```

### Step 2: Check System Status

```bash
python main.py check
```

You should see:
- ✓ Database found
- ✓ Ollama Running (if you started it)
- ✓ Mistral model available (after pulling)

### Step 3: Create Your First Account

```bash
python main.py account-add Chase checking
```

This creates an account with ID 1 (shown in output).

### Step 4: Import Sample Data

Use the included sample CSV:

```bash
python main.py import-file sample_data.csv --account-id 1
```

### Step 5: View Your Transactions

```bash
python main.py list-transactions
```

You'll see a nice table with all your transactions, categories, and confidence scores.

### Step 6: Generate Monthly Report

```bash
python main.py monthly-report
```

## Common Workflows

### Import from Your Bank

1. **Export statement as CSV** from your bank's website
2. **Import using CLI:**
   ```bash
   python main.py import-file ~/Downloads/chase_statement.csv --account-id 1
   ```

### Fix Incorrect Categories

If the AI categorized something wrong:

```bash
python main.py edit-category 5 "Coffee & Cafes" --validate
```

Where:
- `5` is the transaction ID
- `"Coffee & Cafes"` is the correct category
- `--validate` marks it as user-confirmed

### Manual Entry

Add a transaction you forgot:

```bash
python main.py manual-entry \
  --account-id 1 \
  --date 2024-01-15 \
  --merchant "Local Coffee Shop" \
  --amount 5.50 \
  --category "Coffee & Cafes"
```

## Available Commands

### Setup
- `init` - Initialize database
- `check` - Check system status

### Account Management
- `account-add` - Add new bank account

### Data Import
- `import-file` - Import CSV or PDF
- `manual-entry` - Add transaction manually

### Data Management
- `list-transactions` - View recent transactions
- `edit-category` - Change transaction category
- `list-categories` - List all categories

### Analysis & Reporting
- `summary` - Quick spending summary
- `monthly-report` - Detailed monthly breakdown
- `top-merchants` - Spending by merchant
- `spending-trend` - Historical trends
- `data-quality` - Data quality metrics

Get help for any command:

```bash
python main.py import-file --help
```

## Understanding the Output

### Transaction List

```
┏━━━┳━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━┳━━━━━━┳━━━━━━━━━┳━━━┓
┃ ID┃ Date     ┃ Merchant ┃Amount┃Cat   ┃Confiden ┃Val┃
┡━━━╇━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━╇━━━━━━╇━━━━━━━━━╇━━━┩
│ 1 │ 2024-01-01│STARBUCKS │$5.50 │Coffee│ 95%     │✓  │
└━━━┴━━━━━━━━━━┴━━━━━━━━━━┴━━━━━━┴━━━━━━┴━━━━━━━━━┴━━━┘
```

- **ID**: Transaction ID (use for editing)
- **Date**: Transaction date
- **Merchant**: Store/vendor name
- **Amount**: Amount spent
- **Cat**: Category (or "—" if uncategorized)
- **Confidence**: AI confidence score (% if available)
- **Val**: ✓ if validated by you, blank if auto-categorized

### Confidence Scores

- **90-100%**: Very reliable
- **70-89%**: Usually correct, consider checking
- **Below 70%**: Review or manually correct
- **No score**: Manually entered

## Troubleshooting

### "Ollama not running"

**Error:** Import seems slow or doesn't categorize

**Solution:**
```bash
ollama serve  # in a new terminal
```

### "Mistral model not found"

**Error:** LLM categorization fails

**Solution:**
```bash
ollama pull mistral
```

### "No transactions found"

**Solution:**
1. Make sure you've imported files: `python main.py import-file ...`
2. Check account ID: `python main.py list-transactions --account-id 1`

### Database Error

**Solution:**
```bash
python main.py init
```

## Data Location

All your financial data is stored locally:

```
~/.finance-agent/
├── finance.db        # All transactions & categories
├── config.json       # Your settings
└── (backups)         # Optional backup folder
```

**Back up your data:**
```bash
cp -r ~/.finance-agent ~/Backups/finance-agent-$(date +%Y%m%d)
```

## Tips & Tricks

### Batch Categorization

Import CSV without auto-categorize, then manually review:

```bash
python main.py import-file statement.csv --account-id 1 --no-auto-categorize
```

### View Unvalidated Transactions

Query directly:

```bash
sqlite3 ~/.finance-agent/finance.db "SELECT * FROM transactions WHERE is_validated = 0 LIMIT 20;"
```

### Export to Excel

(Future feature - currently supported via raw SQL)

```bash
# Export raw data
sqlite3 ~/.finance-agent/finance.db ".mode csv" "SELECT * FROM transactions;" > export.csv
```

### Categories Hierarchy

View parent-child categories:

```bash
python main.py list-categories
```

Create categories: (Manual database edit currently)

```bash
sqlite3 ~/.finance-agent/finance.db "INSERT INTO categories (name, parent_id) VALUES ('Subscriptions', NULL);"
```

## Next Steps

1. **Import 3 months of data** from your main bank account
2. **Review & correct** any misclassified transactions
3. **Set up regular imports** monthly after statements arrive
4. **Generate reports** to understand your spending patterns

## Getting Help

Show all commands:
```bash
python main.py --help
```

Get help for specific command:
```bash
python main.py monthly-report --help
```

## Architecture

Financial Agent is built with:
- **Ollama + Mistral 7B** - Local LLM for categorization
- **SQLite** - Database for transactions
- **Typer** - CLI framework
- **Rich** - Beautiful terminal output
- **Pandas** - CSV parsing

**Everything runs locally.** No data ever leaves your computer.

---

**Ready to manage your finances locally?** Start with:

```bash
./setup.sh
python main.py check
python main.py import-file sample_data.csv --account-id 1
python main.py list-transactions
```

Enjoy! 🚀
