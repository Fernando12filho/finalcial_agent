# 🚀 Financial Agent - Quick Reference Card

## One-Page Setup & Usage Guide

### Setup (2 min)
```bash
cd financial_agent
chmod +x setup.sh
./setup.sh
```

### First Run (1 min)
```bash
python main.py account-add Chase checking
python main.py import-file sample_data.csv --account-id 1
python main.py list-transactions
```

---

## Essential Commands

### Setup
```bash
init              # Initialize database
check             # System status (Ollama, model)
```

### Accounts
```bash
account-add <bank> <type>     # Add new account
```

### Import
```bash
import-file <file> --account-id 1 [--auto-categorize]
manual-entry --account-id 1 --date YYYY-MM-DD --merchant "X" --amount 0.00
```

### View
```bash
list-transactions [--limit N] [--account-id N]
list-categories
```

### Edit
```bash
edit-category <txn-id> "<category>" [--validate]
```

### Analyze
```bash
summary                        # Quick overview
monthly-report [--year-month YYYY-MM]
top-merchants [--limit N]
spending-trend
data-quality
```

---

## Common Workflows

### Import from Bank
```bash
# 1. Export CSV from bank website
# 2. Run
python main.py import-file ~/Downloads/statement.csv --account-id 1
# 3. Review
python main.py list-transactions --limit 20
# 4. Fix errors
python main.py edit-category 5 "Restaurants"
# 5. Report
python main.py monthly-report
```

### With AI Categorization
```bash
# Terminal 1 (background)
ollama serve

# Terminal 2 (download once)
ollama pull mistral

# Terminal 3 (use app)
python main.py check
python main.py import-file data.csv --account-id 1 --auto-categorize
python main.py data-quality
```

### Fix Mistakes
```bash
# Find transaction
python main.py list-transactions

# Edit category
python main.py edit-category 12 "Gas" --validate

# Verify
python main.py list-transactions --limit 5
```

---

## Flags & Options

### import-file
```
--account-id <N>      # Required: which account
--auto-categorize     # Optional: use AI (default: true)
```

### manual-entry
```
--account-id <N>      # Required
--date <YYYY-MM-DD>   # Required
--merchant <text>     # Required
--amount <N.NN>       # Required
--category <text>     # Optional
```

### list-transactions
```
--account-id <N>      # Optional: filter by account
--limit <N>           # Optional: show N rows (default: 20)
```

### monthly-report
```
--year-month <YYYY-MM> # Optional: which month (default: current)
--account-id <N>       # Optional: which account
```

### Others
```
--help                # Get help for any command
--limit <N>           # Limit rows (most commands)
--account-id <N>      # Filter by account (most commands)
--validate            # Mark validated (edit-category)
```

---

## Data Locations

```
~/.finance-agent/
├── finance.db          # Your database
├── config.json         # Your settings
└── backups/            # (optional)
```

---

## Configuration

File: `~/.finance-agent/config.json`

```json
{
  "ollama_base_url": "http://localhost:11434",
  "model": "mistral",
  "default_currency": "USD",
  "enable_llm_categorization": true
}
```

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| "Database not found" | `python main.py init` |
| "Ollama not running" | `ollama serve` (new terminal) |
| "Model not found" | `ollama pull mistral` |
| Import fails | Check CSV format: Date, Description, Amount |
| No transactions | `python main.py list-transactions` |
| Categorization wrong | `python main.py edit-category <id> <cat>` |

---

## Help

```bash
python main.py --help                # All commands
python main.py import-file --help      # Specific command
```

---

## Key Concepts

### Confidence Scores
- **90-100%**: Very reliable
- **70-89%**: Check it
- **Below 70%**: Likely wrong
- **None**: Manually entered

### Validation Status
- **✓**: Confirmed by you
- **Blank**: Auto-generated / needs review

### Categories
Default 20 categories available:
- Food & Dining (Groceries, Coffee, Restaurants)
- Transportation (Gas, Parking, Uber)
- Shopping, Entertainment, Utilities, Healthcare, Other

---

## CSV Format

```
Date,Description,Amount
2024-01-15,STARBUCKS,5.50
2024-01-16,GROCERY STORE,42.30
2024-01-17,GAS STATION,52.00
```

**Required Columns**: Date, Description (merchant), Amount

---

## Performance Tips

### Faster Imports
1. Split CSV to <100 transactions
2. Import one-by-one: `--no-auto-categorize` first
3. Categorize later with `edit-category`

### Better Categorization
1. Use exact merchant names (not "Starbucks" but "STARBUCKS #1234")
2. Review low-confidence transactions early
3. Your corrections train the system!

### Backup Often
```bash
cp -r ~/.finance-agent ~/Backups/finance-$(date +%Y%m%d)
```

---

## Learning Resources

| Resource | Content |
|----------|----------|
| BUILD_SUMMARY.md | What was built |
| GETTING_STARTED.md | How to use |
| ARCHITECTURE.md | How it works |
| ROADMAP.md | What's next |

---

## One-Stop Command Reference

```bash
# Setup
python main.py init
python main.py check

# Create account
python main.py account-add Chase checking

# Import data
python main.py import-file data.csv --account-id 1

# View
python main.py list-transactions --limit 20
python main.py list-categories

# Edit
python main.py edit-category 5 "Restaurants" --validate

# Analyze
python main.py summary
python main.py monthly-report
python main.py top-merchants
python main.py spending-trend
python main.py data-quality

# Help
python main.py --help
```

---

## Directory Structure

```
financial_agent/
├── main.py                 # Run this
├── financial_agent/        # Code package
│   ├── cli.py             # Commands
│   ├── database.py        # Database
│   ├── parser.py          # CSV parsing
│   ├── llm.py             # AI integration
│   └── utils.py           # Helpers
├── requirements.txt        # Dependencies
├── setup.sh               # Setup script
└── sample_data.csv        # Test data
```

---

## Common Issues & Fixes

### Issue: "Module not found"
```bash
# Reinstall
pip install -r requirements.txt
```

### Issue: Slow import
```bash
# This is normal (5-10 per minute with AI)
# Try without AI first:
python main.py import-file file.csv --account-id 1 --no-auto-categorize
```

### Issue: Wrong category
```bash
# Fix it
python main.py edit-category <id> "<correct-category>" --validate
```

### Issue: Duplicate detection
```bash
python main.py data-quality
# Shows potential duplicates - manually delete via SQL currently
```

---

## Best Practices

✅ **Do**
- Import regularly (monthly)
- Review and correct categorizations
- Backup your data regularly
- Use consistent merchant names
- Validate high-value transactions

❌ **Don't**
- Delete database.db unless you know what you're doing
- Modify database directly (use CLI)
- Trust AI 100% (always review)
- Store in cloud automatically
- Share without anonymizing

---

## Next Steps

1. **Try it**: Import sample_data.csv
2. **Learn it**: Read GETTING_STARTED.md
3. **Use it**: Import real statements
4. **Master it**: Read ARCHITECTURE.md
5. **Extend it**: Contribute to Phase 2!

---

**Quick Start**:
```bash
./setup.sh
python main.py import-file sample_data.csv --account-id 1
python main.py monthly-report
```

**That's it!** 🎉

---

*Keep this card handy while learning the app.*

**Last Updated**: April 10, 2026
