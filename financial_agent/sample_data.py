"""
Generate sample financial data for testing.
"""
import random
from datetime import datetime, timedelta
from typing import List
import typer
from rich.console import Console

from financial_agent.database import add_account, add_transaction, get_category_by_name
from financial_agent.utils import generate_sample_merchants

app = typer.Typer(help="Sample data generator")
console = Console()

# Sample transaction patterns
TRANSACTION_PATTERNS = {
    "Coffee & Cafes": [
        ("STARBUCKS", 5.50, 6.50),
        ("LOCAL CAFE", 4.00, 5.50),
        ("COFFEE SHOP", 3.50, 5.00),
    ],
    "Groceries": [
        ("WHOLE FOODS", 50, 150),
        ("SAFEWAY GROCERY", 40, 120),
        ("TRADER JOES", 60, 100),
        ("KROGER", 30, 100),
    ],
    "Restaurants": [
        ("CHIPOTLE", 10, 15),
        ("OLIVE GARDEN", 40, 80),
        ("MCDONALDS", 8, 12),
        ("PIZZA HUT", 15, 30),
        ("SUSHI RESTAURANT", 20, 50),
    ],
    "Gas": [
        ("SHELL GAS", 40, 60),
        ("CHEVRON GAS", 40, 60),
        ("EXXON GAS", 40, 60),
    ],
    "Shopping": [
        ("AMAZON.COM", 20, 200),
        ("WALMART", 30, 100),
        ("BEST BUY", 50, 300),
        ("TARGET STORE", 20, 80),
        ("HOME DEPOT", 30, 150),
    ],
    "Entertainment": [
        ("NETFLIX.COM", 15.99, 15.99),
        ("SPOTIFY MUSIC", 12.99, 12.99),
        ("MOVIE THEATER", 12, 20),
        ("CONCERT TICKETS", 50, 200),
    ],
    "Transportation": [
        ("UBER TRIP", 8, 25),
        ("LYFT RIDE", 8, 25),
        ("DELTA AIRLINES", 150, 800),
        ("PARKING LOT", 5, 20),
    ],
    "Healthcare": [
        ("CVS PHARMACY", 10, 100),
        ("DENTAL OFFICE", 100, 500),
        ("DOCTOR VISIT", 50, 300),
        ("MEDICAL CLINIC", 75, 200),
    ],
}


@app.command()
def generate(
    account_id: int = typer.Argument(1, help="Account ID to populate"),
    days_back: int = typer.Option(90, help="Days back to generate data for"),
    transactions_per_day_avg: float = typer.Option(3.5, help="Average transactions per day"),
):
    """Generate sample transactions for testing."""
    try:
        console.print(f"[cyan]Generating sample data...[/cyan]")
        
        # Start date
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days_back)
        
        total_days = days_back
        avg_per_day = transactions_per_day_avg
        total_expected = int(total_days * avg_per_day)
        
        created = 0
        
        current_date = start_date
        while current_date <= end_date:
            # Randomly decide how many transactions today
            if random.random() < avg_per_day % 1:
                num_transactions = int(avg_per_day) + 1
            else:
                num_transactions = int(avg_per_day)
            
            # Vary days with no transactions
            if random.random() < 0.2:
                num_transactions = 0
            
            for _ in range(num_transactions):
                # Pick random category
                category = random.choice(list(TRANSACTION_PATTERNS.keys()))
                merchant_template, min_amount, max_amount = random.choice(
                    TRANSACTION_PATTERNS[category]
                )
                
                # Add some variation to merchant name
                merchant = merchant_template
                if random.random() > 0.5:
                    merchant += f" #{random.randint(1000, 9999)}"
                
                # Random amount
                amount = round(random.uniform(min_amount, max_amount), 2)
                
                # Get category ID
                category_id = get_category_by_name(category)
                
                # Add transaction
                add_transaction(
                    account_id=account_id,
                    date=current_date.strftime("%Y-%m-%d"),
                    amount=amount,
                    merchant=merchant,
                    category_id=category_id,
                    confidence=random.uniform(0.7, 1.0),
                )
                
                created += 1
            
            current_date += timedelta(days=1)
        
        console.print(f"[green]✓[/green] Generated [cyan]{created}[/cyan] transactions")
        console.print(f"[cyan]Date range:[/cyan] {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
    
    except Exception as e:
        console.print(f"[red]✗ Error: {e}[/red]")


if __name__ == "__main__":
    app()
