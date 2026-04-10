"""
Main CLI interface for Financial Agent.
"""
import typer
from typing import Optional, List
from rich.console import Console
from rich.table import Table
from pathlib import Path

from financial_agent.database import (
    init_db, add_account, add_transaction, get_transactions,
    update_transaction, get_category_by_name, list_categories, get_db
)
from financial_agent.parser import DocumentParser
from financial_agent.llm import categorize_transaction, detect_bank_schema, test_ollama
from financial_agent.utils import (
    format_currency, group_transactions_by_month, calculate_spending_trend,
    detect_duplicate_transactions, load_config
)

app = typer.Typer(help="Personal Finance Agent - Manage your finances locally")
console = Console()

# ==================== Init & Setup ====================
@app.command()
def init():
    """Initialize database and create default categories."""
    try:
        init_db()
        console.print("[green]✓[/green] Database initialized successfully!")
        console.print(f"[cyan]Location: ~/.finance-agent/finance.db[/cyan]")
    except Exception as e:
        console.print(f"[red]✗ Error: {e}[/red]")


@app.command()
def check():
    """Check system status and Ollama availability."""
    console.print("[cyan]Checking system status...[/cyan]")
    
    # Check database
    db_path = Path.home() / ".finance-agent" / "finance.db"
    db_status = "✓" if db_path.exists() else "✗"
    console.print(f"[cyan]Database:[/cyan] {db_status} {db_path}")
    
    # Check Ollama
    console.print("[cyan]Ollama status:[/cyan]", end=" ")
    ollama_status = test_ollama()
    if ollama_status["running"]:
        console.print("[green]✓ Running[/green]")
        if ollama_status["mistral_available"]:
            console.print("  [green]✓ Mistral model available[/green]")
        else:
            console.print("  [yellow]⚠ Mistral model not found[/yellow]")
            console.print("  Run: [cyan]ollama pull mistral[/cyan]")
    else:
        console.print("[yellow]⚠ Not running[/yellow]")
        console.print("  Start Ollama with: [cyan]ollama serve[/cyan]")


# ==================== Account Management ====================
@app.command()
def account_add(
    bank_name: str = typer.Argument(..., help="Bank name (e.g., Chase, AMEX)"),
    account_type: str = typer.Argument(..., help="Account type (checking, savings, credit)"),
    account_number: Optional[str] = typer.Option(None, help="Account number (optional)"),
):
    """Add a new bank account."""
    try:
        account_id = add_account(bank_name, account_type, account_number)
        console.print(f"[green]✓[/green] Account added! ID: [cyan]{account_id}[/cyan]")
    except Exception as e:
        console.print(f"[red]✗ Error: {e}[/red]")


# ==================== Import & Parsing ====================
@app.command()
def import_file(
    file_path: str = typer.Argument(..., help="Path to CSV or PDF file"),
    account_id: int = typer.Option(..., help="Account ID to import into"),
    auto_categorize: bool = typer.Option(True, help="Use LLM to auto-categorize"),
):
    """Import transactions from a CSV or PDF file."""
    try:
        # Parse file
        console.print(f"[cyan]Parsing {Path(file_path).name}...[/cyan]")
        transactions, sample_text = DocumentParser.parse_file(file_path)
        
        if not transactions:
            console.print("[yellow]⚠ No transactions found in file[/yellow]")
            return
        
        console.print(f"[green]✓[/green] Found {len(transactions)} transactions")
        
        # Detect schema if PDF
        if sample_text:
            console.print("[cyan]Detecting bank schema...[/cyan]")
            schema = detect_bank_schema(sample_text)
            console.print(f"  Bank: [cyan]{schema.bank_name}[/cyan]")
            console.print(f"  Confidence: {schema.confidence:.0%}")
        
        # Import transactions
        console.print("[cyan]Importing transactions...[/cyan]")
        imported = 0
        
        with console.status("[bold cyan]Processing..."):
            for txn in transactions:
                category_id = None
                confidence = 0.0
                
                if auto_categorize:
                    # Use LLM to categorize
                    result = categorize_transaction(txn.merchant, txn.amount)
                    category_id = get_category_by_name(result.category)
                    confidence = result.confidence
                
                add_transaction(
                    account_id=account_id,
                    date=txn.date,
                    amount=txn.amount,
                    merchant=txn.merchant,
                    category_id=category_id,
                    confidence=confidence
                )
                imported += 1
        
        console.print(f"[green]✓[/green] Imported [cyan]{imported}[/cyan] transactions")
    
    except Exception as e:
        console.print(f"[red]✗ Error: {e}[/red]")


@app.command()
def manual_entry(
    account_id: int = typer.Option(..., help="Account ID"),
    date: str = typer.Option(..., help="Transaction date (YYYY-MM-DD)"),
    merchant: str = typer.Option(..., help="Merchant/vendor name"),
    amount: float = typer.Option(..., help="Transaction amount"),
    category: Optional[str] = typer.Option(None, help="Category name (optional)"),
):
    """Manually add a single transaction."""
    try:
        # Validate
        txn = DocumentParser.parse_manual_entry(date, merchant, amount)
        
        # Get category
        category_id = None
        if category:
            category_id = get_category_by_name(category)
            if not category_id:
                console.print(f"[yellow]⚠ Category '{category}' not found[/yellow]")
        
        # Add transaction
        txn_id = add_transaction(
            account_id=account_id,
            date=date,
            amount=amount,
            merchant=merchant,
            category_id=category_id
        )
        
        console.print(f"[green]✓[/green] Transaction added! ID: [cyan]{txn_id}[/cyan]")
    
    except ValueError as e:
        console.print(f"[red]✗ Validation error: {e}[/red]")
    except Exception as e:
        console.print(f"[red]✗ Error: {e}[/red]")


# ==================== Data Management ====================
@app.command()
def list_transactions(
    account_id: Optional[int] = typer.Option(None, help="Filter by account ID"),
    limit: int = typer.Option(20, help="Number of transactions to show"),
):
    """List recent transactions."""
    try:
        transactions = get_transactions(account_id=account_id, limit=limit)
        
        if not transactions:
            console.print("[yellow]No transactions found[/yellow]")
            return
        
        # Create table
        table = Table(title="Transactions")
        table.add_column("ID", style="cyan", no_wrap=True)
        table.add_column("Date", style="magenta")
        table.add_column("Merchant", style="green")
        table.add_column("Amount", style="yellow", justify="right")
        table.add_column("Category", style="blue")
        table.add_column("Confidence", style="white", justify="right")
        table.add_column("Validated", style="cyan")
        
        for txn in transactions:
            validated = "✓" if txn['is_validated'] else " "
            confidence = f"{txn['confidence']:.0%}" if txn['confidence'] else "-"
            
            table.add_row(
                str(txn['id']),
                txn['date'],
                txn['merchant'][:30],
                f"${txn['amount']:.2f}",
                txn['category_name'] or "—",
                confidence,
                validated
            )
        
        console.print(table)
    
    except Exception as e:
        console.print(f"[red]✗ Error: {e}[/red]")


@app.command()
def edit_category(
    transaction_id: int = typer.Argument(..., help="Transaction ID"),
    category: str = typer.Argument(..., help="New category name"),
    validate: bool = typer.Option(True, help="Mark as validated"),
):
    """Edit transaction category."""
    try:
        category_id = get_category_by_name(category)
        if not category_id:
            console.print(f"[red]✗ Category '{category}' not found[/red]")
            return
        
        update_transaction(transaction_id, category_id=category_id, is_validated=validate)
        console.print(f"[green]✓[/green] Transaction [cyan]{transaction_id}[/cyan] updated")
    
    except Exception as e:
        console.print(f"[red]✗ Error: {e}[/red]")


@app.command()
def list_categories():
    """List all available categories."""
    try:
        categories = list_categories()
        
        table = Table(title="Categories")
        table.add_column("ID", style="cyan")
        table.add_column("Category", style="green")
        table.add_column("Parent", style="blue")
        
        for cat in categories:
            parent = cat['parent_id'] or "—"
            table.add_row(str(cat['id']), cat['name'], str(parent))
        
        console.print(table)
    
    except Exception as e:
        console.print(f"[red]✗ Error: {e}[/red]")


# ==================== Reporting ====================
@app.command()
def summary(account_id: Optional[int] = typer.Option(None, help="Filter by account ID")):
    """Show spending summary."""
    try:
        transactions = get_transactions(account_id=account_id, limit=10000)
        
        if not transactions:
            console.print("[yellow]No transactions found[/yellow]")
            return
        
        # Summary by category
        by_category = {}
        total = 0
        
        for txn in transactions:
            category = txn['category_name'] or "Uncategorized"
            amount = txn['amount']
            
            if category not in by_category:
                by_category[category] = 0
            
            by_category[category] += amount
            total += amount
        
        # Create table
        table = Table(title="Spending Summary")
        table.add_column("Category", style="green")
        table.add_column("Amount", style="yellow", justify="right")
        table.add_column("% of Total", style="cyan", justify="right")
        
        for category in sorted(by_category.keys()):
            amount = by_category[category]
            percentage = (amount / total * 100) if total > 0 else 0
            table.add_row(
                category,
                f"${amount:.2f}",
                f"{percentage:.1f}%"
            )
        
        table.add_row("[bold]TOTAL[/bold]", f"[bold]${total:.2f}[/bold]", "[bold]100.0%[/bold]")
        console.print(table)
    
    except Exception as e:
        console.print(f"[red]✗ Error: {e}[/red]")


if __name__ == "__main__":
    app()


# ==================== Advanced Reporting ====================
@app.command()
def monthly_report(
    account_id: Optional[int] = typer.Option(None, help="Filter by account ID"),
    year_month: Optional[str] = typer.Option(None, help="YYYY-MM format (default: current month)"),
):
    """Generate detailed monthly spending report."""
    try:
        transactions = get_transactions(account_id=account_id, limit=10000)
        
        if not transactions:
            console.print("[yellow]No transactions found[/yellow]")
            return
        
        # Group by category
        by_category = {}
        total = 0
        
        date_filter = year_month or __import__('datetime').datetime.now().strftime("%Y-%m")
        
        for txn in transactions:
            if not txn['date'].startswith(date_filter):
                continue
            
            category = txn['category_name'] or "Uncategorized"
            amount = txn['amount']
            
            if category not in by_category:
                by_category[category] = {"total": 0, "count": 0}
            
            by_category[category]["total"] += amount
            by_category[category]["count"] += 1
            total += amount
        
        # Create detailed table
        table = Table(title=f"Monthly Report - {date_filter}")
        table.add_column("Category", style="green", width=25)
        table.add_column("Count", style="cyan", justify="right")
        table.add_column("Total", style="yellow", justify="right")
        table.add_column("Average", style="magenta", justify="right")
        table.add_column("% of Total", style="blue", justify="right")
        
        for category in sorted(by_category.keys()):
            data = by_category[category]
            count = data["count"]
            amount = data["total"]
            avg = amount / count if count > 0 else 0
            percentage = (amount / total * 100) if total > 0 else 0
            
            table.add_row(
                category,
                str(count),
                f"${amount:.2f}",
                f"${avg:.2f}",
                f"{percentage:.1f}%"
            )
        
        table.add_row(
            "[bold]TOTAL[/bold]",
            f"[bold]{sum(d['count'] for d in by_category.values())}[/bold]",
            f"[bold]${total:.2f}[/bold]",
            f"[bold]${total/sum(d['count'] for d in by_category.values()):.2f}[/bold]",
            "[bold]100.0%[/bold]"
        )
        
        console.print(table)
    
    except Exception as e:
        console.print(f"[red]✗ Error: {e}[/red]")


@app.command()
def top_merchants(
    account_id: Optional[int] = typer.Option(None, help="Filter by account ID"),
    limit: int = typer.Option(10, help="Number of top merchants to show"),
):
    """Show top merchants by spending."""
    try:
        transactions = get_transactions(account_id=account_id, limit=10000)
        
        if not transactions:
            console.print("[yellow]No transactions found[/yellow]")
            return
        
        # Aggregate by merchant
        by_merchant = {}
        for txn in transactions:
            merchant = txn['merchant']
            if merchant not in by_merchant:
                by_merchant[merchant] = {"total": 0, "count": 0}
            by_merchant[merchant]["total"] += txn['amount']
            by_merchant[merchant]["count"] += 1
        
        # Sort by total spending
        sorted_merchants = sorted(
            by_merchant.items(),
            key=lambda x: x[1]["total"],
            reverse=True
        )[:limit]
        
        table = Table(title="Top Merchants by Spending")
        table.add_column("Merchant", style="green", width=30)
        table.add_column("Count", style="cyan", justify="right")
        table.add_column("Total", style="yellow", justify="right")
        table.add_column("Average", style="magenta", justify="right")
        
        for merchant, data in sorted_merchants:
            table.add_row(
                merchant[:30],
                str(data["count"]),
                f"${data['total']:.2f}",
                f"${data['total']/data['count']:.2f}"
            )
        
        console.print(table)
    
    except Exception as e:
        console.print(f"[red]✗ Error: {e}[/red]")


@app.command()
def data_quality(account_id: Optional[int] = typer.Option(None, help="Filter by account ID")):
    """Show data quality metrics."""
    try:
        transactions = get_transactions(account_id=account_id, limit=10000)
        
        if not transactions:
            console.print("[yellow]No transactions found[/yellow]")
            return
        
        # Calculate metrics
        total = len(transactions)
        validated = sum(1 for t in transactions if t['is_validated'])
        uncategorized = sum(1 for t in transactions if t['category_id'] is None)
        low_confidence = sum(1 for t in transactions if t['confidence'] and t['confidence'] < 0.7)
        
        # Find duplicates (same merchant, same day)
        duplicates = detect_duplicate_transactions(transactions, tolerance=0.01)
        
        console.print("\n[cyan]📊 Data Quality Report[/cyan]\n")
        
        console.print(f"[green]Total Transactions:[/green] {total}")
        console.print(f"[green]Validated:[/green] {validated} ({validated/total*100:.1f}%)")
        console.print(f"[yellow]Uncategorized:[/yellow] {uncategorized} ({uncategorized/total*100:.1f}%)")
        console.print(f"[yellow]Low Confidence (<70%):[/yellow] {low_confidence}")
        console.print(f"[red]Potential Duplicates:[/red] {len(duplicates)}")
        
        if duplicates and len(duplicates) <= 10:
            console.print(f"\n[cyan]Potential duplicates:[/cyan]")
            for txn_id1, txn_id2 in duplicates[:10]:
                console.print(f"  Transaction {txn_id1} ↔ {txn_id2}")
    
    except Exception as e:
        console.print(f"[red]✗ Error: {e}[/red]")


@app.command()
def spending_trend(
    account_id: Optional[int] = typer.Option(None, help="Filter by account ID"),
):
    """Show spending trend over last months."""
    try:
        transactions = get_transactions(account_id=account_id, limit=10000)
        
        if not transactions:
            console.print("[yellow]No transactions found[/yellow]")
            return
        
        trends = calculate_spending_trend(transactions)
        
        table = Table(title="Spending Trend (Last 12 Months)")
        table.add_column("Month", style="cyan")
        table.add_column("Count", style="green", justify="right")
        table.add_column("Total", style="yellow", justify="right")
        table.add_column("Average", style="magenta", justify="right")
        
        for month in sorted(trends.keys()):
            data = trends[month]
            table.add_row(
                month,
                str(data["count"]),
                f"${data['total']:.2f}",
                f"${data['average']:.2f}"
            )
        
        console.print(table)
    
    except Exception as e:
        console.print(f"[red]✗ Error: {e}[/red]")


if __name__ == "__main__":
    app()
