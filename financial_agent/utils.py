"""
Utility functions for Financial Agent.
"""
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List
import json

def get_data_dir() -> Path:
    """Get data directory path."""
    return Path.home() / ".finance-agent"


def get_config_file() -> Path:
    """Get config file path."""
    return get_data_dir() / "config.json"


def load_config() -> Dict:
    """Load configuration file."""
    config_file = get_config_file()
    if config_file.exists():
        with open(config_file) as f:
            return json.load(f)
    return get_default_config()


def save_config(config: Dict):
    """Save configuration file."""
    config_file = get_config_file()
    config_file.parent.mkdir(parents=True, exist_ok=True)
    with open(config_file, "w") as f:
        json.dump(config, f, indent=2)


def get_default_config() -> Dict:
    """Get default configuration."""
    return {
        "ollama_base_url": "http://localhost:11434",
        "model": "mistral",
        "default_currency": "USD",
        "date_format": "%Y-%m-%d",
        "enable_llm_categorization": True,
        "auto_validate_high_confidence": False,
        "confidence_threshold": 0.85,
    }


def format_currency(amount: float, currency: str = "USD") -> str:
    """Format amount as currency."""
    if currency == "USD":
        return f"${amount:,.2f}"
    return f"{currency} {amount:,.2f}"


def parse_date(date_str: str, formats: List[str] = None) -> datetime:
    """
    Parse date string with multiple format support.
    """
    if formats is None:
        formats = [
            "%Y-%m-%d",
            "%m/%d/%Y",
            "%m/%d/%y",
            "%d/%m/%Y",
            "%d/%m/%y",
            "%Y/%m/%d",
            "%m-%d-%Y",
            "%d-%m-%Y",
        ]
    
    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue
    
    raise ValueError(f"Could not parse date: {date_str}")


def group_transactions_by_month(transactions: List) -> Dict:
    """Group transactions by month."""
    groups = {}
    for txn in transactions:
        try:
            date = datetime.fromisoformat(txn['date'])
            month_key = date.strftime("%Y-%m")
            if month_key not in groups:
                groups[month_key] = []
            groups[month_key].append(txn)
        except:
            continue
    return groups


def calculate_spending_trend(transactions: List) -> Dict:
    """
    Calculate spending trend over time.
    Returns average spending per month.
    """
    by_month = group_transactions_by_month(transactions)
    trends = {}
    
    for month, txns in by_month.items():
        total = sum(float(t['amount']) for t in txns)
        trends[month] = {
            "total": total,
            "count": len(txns),
            "average": total / len(txns) if txns else 0,
        }
    
    return trends


def detect_duplicate_transactions(transactions: List, tolerance: float = 0.0) -> List[tuple]:
    """
    Detect potential duplicate transactions.
    Returns list of (txn_id, duplicate_txn_id) tuples.
    """
    duplicates = []
    
    for i, txn1 in enumerate(transactions):
        for txn2 in transactions[i+1:]:
            # Check if same date, same merchant, same amount
            if (txn1['date'] == txn2['date'] and 
                txn1['merchant'] == txn2['merchant'] and
                abs(float(txn1['amount']) - float(txn2['amount'])) <= tolerance):
                duplicates.append((txn1['id'], txn2['id']))
    
    return duplicates


def validate_amount(amount: float) -> bool:
    """Validate transaction amount."""
    return isinstance(amount, (int, float)) and amount > 0


def validate_merchant(merchant: str) -> bool:
    """Validate merchant name."""
    return isinstance(merchant, str) and len(merchant.strip()) > 0


def validate_date(date_str: str) -> bool:
    """Validate date string."""
    try:
        datetime.fromisoformat(date_str)
        return True
    except:
        return False


def generate_sample_merchants() -> List[str]:
    """Generate sample merchant names for testing."""
    return [
        "STARBUCKS COFFEE",
        "WHOLE FOODS MARKET",
        "SAFEWAY GROCERY",
        "TARGET STORE",
        "AMAZON.COM",
        "NETFLIX.COM",
        "UBER TRIP",
        "LYFT RIDE",
        "SHELL GAS STATION",
        "CVS PHARMACY",
        "CHIPOTLE MEXICAN",
        "OLIVE GARDEN",
        "APPLE STORE",
        "BEST BUY",
        "HOME DEPOT",
        "DELTA AIRLINES",
        "HOTEL MARRIOTT",
        "SPOTIFY MUSIC",
        "GYM MEMBERSHIP",
        "DENTAL OFFICE",
    ]
