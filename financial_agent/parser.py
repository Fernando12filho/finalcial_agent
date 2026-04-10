"""
Document parser for bank statements (PDF and CSV).
"""
import csv
from pathlib import Path
from typing import List, Dict, Tuple
import pandas as pd
from pypdf import PdfReader
from datetime import datetime

class Transaction:
    """Represents a parsed transaction."""
    def __init__(self, date: str, merchant: str, amount: float):
        self.date = date
        self.merchant = merchant
        self.amount = amount
    
    def __repr__(self):
        return f"Transaction({self.date}, {self.merchant}, ${self.amount})"


class DocumentParser:
    """Parse bank statements from various formats."""
    
    @staticmethod
    def parse_csv(file_path: str) -> List[Transaction]:
        """
        Parse CSV document. 
        Attempts to auto-detect columns for date, merchant, and amount.
        """
        transactions = []
        
        try:
            df = pd.read_csv(file_path)
            
            # Try to find date, merchant, and amount columns
            date_col = DocumentParser._find_column(df.columns, ['date', 'datum', 'transaction date', 'post date'])
            merchant_col = DocumentParser._find_column(df.columns, ['merchant', 'description', 'payee', 'vendor'])
            amount_col = DocumentParser._find_column(df.columns, ['amount', 'total', 'value', 'debit', 'credit'])
            
            if not all([date_col, merchant_col, amount_col]):
                return []
            
            for _, row in df.iterrows():
                try:
                    date_str = str(row[date_col]).strip()
                    merchant = str(row[merchant_col]).strip()
                    amount = float(row[amount_col])
                    
                    transactions.append(Transaction(date_str, merchant, amount))
                except (ValueError, TypeError):
                    continue
        
        except Exception as e:
            print(f"Error parsing CSV: {e}")
        
        return transactions
    
    @staticmethod
    def parse_pdf(file_path: str) -> Tuple[List[Transaction], str]:
        """
        Parse PDF document.
        Returns transaction list and extracted text sample for schema detection.
        """
        transactions = []
        all_text = ""
        
        try:
            reader = PdfReader(file_path)
            
            # Extract all text
            for page in reader.pages:
                text = page.extract_text()
                all_text += text + "\n"
            
            # Try to parse tables or line-by-line
            # For now, return empty since PDF parsing is complex
            # User can export as CSV instead
            
        except Exception as e:
            print(f"Error parsing PDF: {e}")
        
        return transactions, all_text
    
    @staticmethod
    def _find_column(columns, keywords: List[str]) -> str:
        """Find a column that matches any of the keywords."""
        col_lower = [str(c).lower() for c in columns]
        for keyword in keywords:
            for i, col in enumerate(col_lower):
                if keyword in col:
                    return columns[i]
        return None
    
    @staticmethod
    def parse_manual_entry(date: str, merchant: str, amount: float) -> Transaction:
        """Parse manually entered transaction data."""
        try:
            # Validate date format (basic check)
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            raise ValueError(f"Invalid date format: {date}. Use YYYY-MM-DD")
        
        if amount <= 0:
            raise ValueError(f"Amount must be positive: {amount}")
        
        return Transaction(date, merchant, amount)
    
    @staticmethod
    def parse_file(file_path: str) -> Tuple[List[Transaction], str]:
        """
        Auto-detect file type and parse accordingly.
        Returns transactions and text sample.
        """
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        if path.suffix.lower() == ".csv":
            transactions = DocumentParser.parse_csv(file_path)
            return transactions, ""
        
        elif path.suffix.lower() == ".pdf":
            return DocumentParser.parse_pdf(file_path)
        
        else:
            raise ValueError(f"Unsupported file format: {path.suffix}")
