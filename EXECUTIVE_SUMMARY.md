# Finance Agent - Executive Summary & Decisions

## The Vision

A **lightweight, offline, single-user CLI application** that intelligently manages personal finances by:
- Parsing bank statements from multiple banks (PDFs, CSVs, manual input)
- Learning document structures automatically
- Maintaining a normalized database
- Analyzing spending patterns
- Allowing corrections and validation
- Generating reports

**Key constraint**: Everything runs **locally** on your computer. No cloud, no API keys, no subscription.

---

## Why This Approach?

### Privacy
✅ All data stays on your machine
✅ No third-party servers
✅ No tracking, no analytics

### Cost
✅ Free local LLM (Ollama + Mistral)
✅ No subscription fees
✅ One-time setup, then it's yours

### Flexibility
✅ Works with any bank (learns formats automatically)
✅ You control all data
✅ Can edit/correct anything
✅ Can add custom features easily

### Simplicity
✅ No web UI to maintain
✅ Terminal-based (CLI)
✅ Minimal dependencies
✅ Runs on any device (4GB RAM+)

---

## Technology Stack Decision Matrix

### Local LLM: Ollama + Mistral 7B

| Criteria | Rating | Notes |
|----------|--------|-------|
| Cost | ✅✅✅ | Free, open-source |
| Privacy | ✅✅✅ | Runs locally, no data leaves device |
| Speed | ✅✅ | 5-10 transactions/min on CPU |
| Accuracy | ✅✅✅ | Excellent for document parsing |
| Dependency | ✅✅ | Single binary (ollama) |
| Setup | ✅✅✅ | One-command installation |

**Why not:**
- Cloud APIs (OpenAI, Anthropic): $$ per request, privacy concerns
- Local GPU models (LLaMA without Ollama): Complex setup
- Rule-based parsing: Can't handle format variations

### Database: SQLite

| Criteria | Rating | Notes |
|----------|--------|-------|
| Complexity | ✅✅✅ | Zero setup, built into Python |
| Portability | ✅✅✅ | Single file, easy backup |
| Performance | ✅✅ | Sufficient for 10k+ transactions |
| Queryability | ✅✅✅ | Full SQL support |
| Dependency | ✅✅✅ | Built into Python stdlib |

**Why not:**
- PostgreSQL/MySQL: Overkill, requires server setup
- NoSQL (MongoDB): Unnecessary complexity
- CSV files: Hard to query, no transactions

### CLI Framework: Typer (or Click)

| Criteria | Rating | Notes |
|----------|--------|-------|
| Ease | ✅✅✅ | Decorator-based, intuitive |
| Features | ✅✅ | Arguments, options, help |
| Terminal UX | ✅✅ | Works with Rich for colors |

**Why not:**
- Web UI: Adds complexity, defeats "no server" goal
- GUI (PyQt): Platform-dependent complications

---

## Architecture Decision: Multi-Bank Learning

### Problem
Different banks have different PDF formats:
- Chase: 2-column table (Date, Description, Amount)
- AMEX: 3-column table (Date, Description, Amount)
- Bank of America: Different header placement
- Etc.

### Solution: Dynamic Schema Detection

```
Import Bank Statement
         ↓
Extract raw text/tables if PDF extract information from pdf script for it
         ↓
Send sample to LLM: "What's the structure?"
         ↓
LLM returns: bank_name, date_format, column_mapping, confidence
         ↓
Save as template
         ↓
Next import from same bank: Use saved template (no LLM call)
         ↓
If template accuracy drops: Retrain
```

### Benefits
✅ Works with any bank out of the box
✅ Gets smarter with each import
✅ LLM calls only when needed
✅ User can override/fix templates

---

## Database Schema Design

### Normalization Pattern

**Why not store everything in one table?**
- Redundancy (same category repeated 1000x)
- Querying is slow (GROUP BY category = 1000 comparisons)
- Impossible to track metadata per bank

**Normalized approach:**

```
accounts
  ├─ id (primary key)
  ├─ bank_name (e.g., "Chase")
  └─ account_type (checking, savings, credit)

transactions
  ├─ id (primary key)
  ├─ account_id (foreign key → accounts)
  ├─ date
  ├─ amount
  ├─ merchant
  ├─ category (foreign key → categories)
  ├─ is_validated (boolean)
  └─ metadata (JSON for bank-specific fields)

categories
  ├─ id
  ├─ name (e.g., "Groceries")
  └─ parent (for hierarchy: "Food" → "Groceries")

parsing_rules
  ├─ bank_name
  ├─ pattern (regex or string match)
  └─ confidence (0.0-1.0)

validation_log
  ├─ transaction_id
  ├─ old_value
  ├─ new_value
  └─ changed_at (audit trail)
```

### Why This Works

1. **Flexible metadata**: JSON field captures bank-specific data
2. **Audit trail**: Every correction is logged
3. **Learning**: Rules strengthen as user confirms
4. **Queryable**: Can aggregate by category, date range, merchant
5. **Extensible**: New fields don't require schema migration


## Data Editing: How Users Fix Errors

### Simple Correction
```bash
finance-agent edit correct txn_12345
> New category: Coffee
✓ Changed, logged in validation_log
```

### Bulk Correction
```bash
finance-agent edit bulk --query "merchant LIKE 'STARBKS%'" --category Coffee
✓ Updated 15 transactions
```

### Validation
```bash
finance-agent edit validate txn_12345
✓ Marked as user-confirmed
```

### Important
- **Nothing is deleted**, only updated
- **All changes are logged** in `validation_log`
- **User can undo** by reverting changes
- **System learns** from corrections

---

## Key Design Principles

### 1. User Control
User can always:
- Override LLM category suggestions
- Correct any transaction
- Edit templates
- Define custom categories

### 2. Transparency
System shows:
- Confidence scores (why was this categorized as X?)
- Source of data (which PDF did this come from?)
- Change history (what was it before?)

### 3. Minimal Assumptions
- Don't assume account structure
- Don't assume bank format
- Don't assume categories
- Learn from documents

### 4. Offline First
- No internet required
- No API keys
- No cloud account
- Runs anywhere

### 5. Graceful Fallback
- If LLM slow → work with cached results
- If PDF unparseable → algorithm to parse it, if its image or something not possible ask for document formated
- If category unclear → mark unvalidated, ask user later

---

## Implementation Phases

### Phase 1: MVP (Essential)
- [ ] Document parser (PDF, CSV)
- [ ] LLM schema detection
- [ ] SQLite database
- [ ] Basic CLI (import, list, edit)
- [ ] Category inference
- **Deliverable**: Can import statements and manage transactions

### Phase 2: Polish (Valuable)
- [ ] Rich CLI (colors, tables, progress bars)
- [ ] Data validation and error handling
- [ ] Duplicate detection
- [ ] Better categorization rules
- [ ] Monthly reports
- **Deliverable**: Production-quality CLI

### Phase 3: Insights (Nice-to-Have)
- [ ] Excel/PDF exports
- [ ] Visualizations (charts, trends)
- [ ] Budget tracking
- [ ] Investment portfolio
- [ ] Custom queries
- **Deliverable**: Full analysis suite

### Phase 4: Advanced (Future)
- [ ] Spend forecasting
- [ ] Pattern detection ("you always spend $X on coffee")
- [ ] Data backup automation
- [ ] Settings/preferences UI
- [ ] Plugin system
- **Time**: As time allows

---

## Common Questions

### Q: What if my bank's PDF format is weird?
**A**: The LLM will try to figure it out. If it can't, you can either:
1. Manual entry (slower but works)
2. Export from bank as CSV (most banks support this)
3. Define a custom template

### Q: How much data can it handle?
**A**: 
- SQLite easily handles 100k+ transactions
- LLM processes 5-10 transactions/min on CPU
- PC won't break until millions of transactions
- For 1 year: ~50-100 transactions/month = 600-1200/year

### Q: Can I use an existing bank account?
**A**: No, this doesn't connect to your bank. It's purely for:
- Importing exported statements (PDF/CSV)
- Manual entry
- Analysis of past data

### Q: What if I want to add more features later?
**A**: The architecture supports it:
- New categories: just add to database
- New banks: system learns from examples
- New analysis: write SQL queries
- New outputs: plug into analysis engine

### Q: Can I export this data?
**A**: Yes, multiple formats:
- Excel spreadsheet
- PDF report
- CSV (raw database dump)
- JSON (structured export)

### Q: Is it secure?
**A**:
- Local storage only (no cloud)
- SQLite file is plain (can be encrypted)
- Ollama runs locally (no data sent anywhere)
- File permissions: `chmod 700 ~/.finance-agent`
---

## Success Criteria

✅ Can import PDF statements from any bank
✅ Transactions categorized with >80% accuracy (after correction)
✅ User can edit any transaction
✅ System learns from user corrections
✅ Can generate monthly spending reports
✅ No cloud dependency
✅ Handles multiple accounts/banks
✅ Runs on 4GB RAM
