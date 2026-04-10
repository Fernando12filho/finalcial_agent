# Financial Agent - Development Roadmap

## Current Status: MVP Complete ✅

**Release Date**: April 2026
**Version**: 0.1.0

---

## 🚀 Phase 1: MVP (Complete)

### Completed Features
- ✅ SQLite database with normalized schema
- ✅ CSV import with auto-detection
- ✅ PDF parsing (text extraction)
- ✅ Ollama integration for categorization
- ✅ CLI with 10+ commands
- ✅ Manual data entry
- ✅ Transaction editing & validation
- ✅ Multiple account support
- ✅ Category management
- ✅ Spending summaries
- ✅ Monthly reports
- ✅ Data quality checks

### Success Criteria Met
- ✅ Can import statements from multiple banks
- ✅ Transactions categorized with >80% accuracy (after Ollama trained)
- ✅ User can edit any transaction
- ✅ All data stored locally (no cloud)
- ✅ Handles multiple accounts
- ✅ Works on 4GB RAM minimum

---

## 📋 Phase 2: Polish (Q2-Q3 2026)

### High Priority

#### 1. Enhanced CSV Import
- **Task**: Improve column detection
- **Effort**: 4 hours
- **Details**:
  - Support more date formats automatically
  - Handle merged cells
  - Support XLS/XLSX formats
  - Preview before import

```python
# Example: Preview mode
python main.py import-file statement.csv --dry-run
# Shows: Found 50 transactions, column mapping, confidence
```

#### 2. Bulk Operations
- **Task**: Batch edit/update
- **Effort**: 6 hours
- **Details**:
  - Bulk categorization by merchant pattern
  - Find & replace for merchant names
  - Batch validate transactions

```python
# Example: Bulk categorize
python main.py bulk-edit \
  --query "merchant LIKE '%STARBUCKS%'" \
  --category "Coffee & Cafes" \
  --validate
```

#### 3. Duplicate Detection & Merge
- **Task**: Find and handle duplicate transactions
- **Effort**: 8 hours
- **Details**:
  - Smart duplicate detection (same merchant, same day, same amount)
  - Configurable tolerance (±$0.01)
  - Manual merge with audit trail
  - Prevent double-counting

```python
# Example: Find duplicates
python main.py find-duplicates --tolerance 0.01
# Example: Merge (keep first, delete second)
python main.py merge-transactions 123 124
```

#### 4. Receipt/Document Linking
- **Task**: Attach receipts to transactions
- **Effort**: 10 hours
- **Details**:
  - Store receipt PDFs with transaction
  - OCR to extract amounts
  - Link to original bank statement

#### 5. Rich Output Improvements
- **Task**: Better terminal formatting
- **Effort**: 4 hours
- **Details**:
  - Charts using Rich (pie, bar)
  - Better table formatting
  - Color coding (over/under budget)
  - Export to Markdown

---

## 📊 Phase 3: Insights (Q3-Q4 2026)

### Medium Priority

#### 1. Export Capabilities
- **Task**: Multi-format export
- **Effort**: 12 hours
- **Formats**:
  - CSV (raw data)
  - Excel with formatting
  - PDF reports (charts included)
  - JSON (API-friendly)

```python
# Example: Export
python main.py export --format pdf --output report_jan2024.pdf
```

#### 2. Visualizations
- **Task**: Charts and graphs
- **Effort**: 16 hours
- **Types**:
  - Pie chart: spending by category
  - Line chart: trend over months
  - Bar chart: top merchants
  - Heatmap: spending by day-of-week

```python
# Example: Generate charts
python main.py visualize spending --format png --output dashboard.png
```

#### 3. Budget Tracking
- **Task**: Set and monitor budgets
- **Effort**: 12 hours
- **Features**:
  - Per-category monthly limits
  - Budget vs actual
  - Alerts when over budget
  - Historical budget tracking

```python
# Example: Set budget
python main.py budget-set "Restaurants" 300 --monthly

# Example: Check budget
python main.py budget-status
# Output: Restaurants: $245 / $300 (81%)
```

#### 4. Forecasting
- **Task**: Predict future spending
- **Effort**: 16 hours
- **Methods**:
  - Linear trend extrapolation
  - Seasonal patterns
  - Category-by-category forecasts
  - Confidence intervals

```python
# Example: Forecast
python main.py forecast --months 3
# Output: Next 3 months: [$2,100, $2,250, $2,180]
```

#### 5. Recurring Transactions
- **Task**: Identify subscriptions
- **Effort**: 10 hours
- **Features**:
  - Auto-detect recurring (Netflix, Spotify)
  - Track subscription ROI
  - Alerts for changes in amounts

```python
# Example: List recurring
python main.py recurring-list
# Output: 
# - Netflix: $15.99/month
# - Spotify: $12.99/month
# - Gym: $45.00/month
```

---

## 🔧 Phase 4: Advanced (Q1 2027+)

### Lower Priority / Nice-to-Have

#### 1. Investment Tracking
- **Task**: Brokerage integration
- **Effort**: 24 hours
- **Features**:
  - Track stocks, ETFs, crypto
  - Portfolio allocation
  - Performance vs S&P 500

#### 2. Web Dashboard (Optional)
- **Task**: Simple web UI
- **Effort**: 40 hours
- **Tech**: Flask + React
- **Features**:
  - Read-only dashboard
  - Historical charts
  - Export options

#### 3. Mobile App (Read-Only)
- **Task**: Mobile sync
- **Effort**: TBD
- **Platforms**: iOS / Android

#### 4. Data Sync
- **Task**: Multi-device support
- **Effort**: 32 hours
- **Methods**:
  - Local sync (USB, shared folder)
  - Cloud backup (encrypted)
  - Conflict resolution

#### 5. Advanced Analytics
- **Task**: ML-powered insights
- **Effort**: 40+ hours
- **Features**:
  - Spending anomalies
  - Category predictions
  - "You usually spend $X in Q4"
  - Merchant name normalization

#### 6. Plugin System
- **Task**: User extensions
- **Effort**: 20 hours
- **Examples**:
  - Custom categorization rules
  - External data sources
  - Custom export formats

---

## 📅 Timeline

### Q2 2026 (May-Jun)
- [ ] Phase 2: Polish
  - CSV import improvements
  - Bulk operations
  - Duplicate detection

### Q3 2026 (Jul-Sep)
- [ ] Phase 2 completion
- [ ] Phase 3 start: Analytics
  - Exports (CSV, Excel, PDF)
  - Begin visualizations
  - Budget tracking

### Q4 2026 (Oct-Dec)
- [ ] Phase 3: Full insights
  - Charts and dashboards
  - Forecasting
  - Recurring transaction detection

### Q1 2027+
- [ ] Phase 4: Advanced features
- [ ] As time/interest permits

---

## 🐛 Known Issues & Limitations

### Current Version
1. PDF parsing returns empty (tables not extracted)
   - **Workaround**: Export statement as CSV from bank
   - **Fix**: Add tabula-py or pdfplumber in Phase 2

2. Large imports slow (5-10 transactions/min)
   - **Workaround**: Import in batches
   - **Fix**: Batch LLM processing, async in Phase 3

3. No duplicate merging
   - **Workaround**: Manual delete via SQL
   - **Fix**: Phase 2 feature

4. No way to archive old data
   - **Workaround**: Manual backup
   - **Fix**: Phase 3 archive feature

### LLM Limitations
1. Confidence scores unreliable for novel merchants
   - **Mitigation**: User validation after import
   - **Fix**: Retrain on user corrections

2. No support for split transactions
   - **Example**: $100 purchase as groceries ($80) + household ($20)
   - **Fix**: Phase 3 feature

---

## 🎯 Priority Matrix

```
        HIGH IMPACT
            ↑
            │
    ┌───────┼───────┐
    │   HI  │       │
    │ PRIO  │ DEFER │
    │───────┼───────│
LOW │       │       │ HIGH
EFFORT DEFER│   DO  │ EFFORT
    │───────┼───────│
    │       │ PHASE4
    └───────┼───────┘
            ↓
        LOW IMPACT

PHASE 2 (Quadrant: High Impact, Low-Medium Effort)
- Bulk operations
- Better CSV import
- Duplicate handling

PHASE 3 (Quadrant: High Impact, Medium Effort)
- Charts & exports
- Budget tracking
- Forecasting

PHASE 4 (Quadrant: Lower Priority)
- Mobile app
- Web dashboard
- Investment tracking
```

---

## 💡 Feature Requests

### From Users
- Add "Notes" field to transactions
- Search functionality
- Custom date ranges for reports
- Email reports monthly
- SMS alerts for large purchases
- Bank statement auto-download (future)
- Tax category tagging

### Community Ideas
- Compare spending vs. national average
- Anonymized spending benchmarks
- Group expense splitting
- Currency conversion for travel

---

## ✅ Definition of Done

For each feature:
- [ ] Code written & tested locally
- [ ] Docstrings added
- [ ] Error handling implemented
- [ ] README/docs updated
- [ ] GETTING_STARTED.md updated (if user-facing)
- [ ] No breaking changes to existing API
- [ ] Passes manual QA checklist

---

## 🚀 Getting Involved

### Before Starting
1. Check this roadmap
2. Look at "Known Issues"
3. Review ARCHITECTURE.md
4. Set up local dev environment

### Making Changes
1. Fork or create feature branch
2. Implement following existing patterns
3. Test locally
4. Document changes
5. Submit PR with description

### Questions?
- Review GETTING_STARTED.md
- Check ARCHITECTURE.md
- Look at existing code examples

---

## 📈 Success Metrics

### Current Status (MVP)
- ✅ Application runs without errors
- ✅ Can import 20+ transaction types
- ✅ Categorization works offline
- ✅ All data stays local

### Phase 2 Goals
- [ ] <5sec import of 100 transactions
- [ ] <3% user corrections after import
- [ ] 95%+ uptime
- [ ] Support 50k+ transactions

### Phase 3 Goals
- [ ] Generate reports in <1sec
- [ ] Forecasts accurate within ±10%
- [ ] Handle 100k+ transactions
- [ ] 99%+ data accuracy (validated)

---

**Last Updated**: April 2026
**Next Review**: June 2026
