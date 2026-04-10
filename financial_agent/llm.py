"""
LLM integration with Ollama for schema detection and categorization.
"""
import requests
import json
from typing import Optional, Dict, List
from pydantic import BaseModel

OLLAMA_BASE_URL = "http://localhost:11434"
MODEL = "mistral"

class OllamaResponse(BaseModel):
    category: str
    confidence: float
    reasoning: str

class SchemaDetection(BaseModel):
    bank_name: str
    date_format: str
    column_mapping: Dict[str, str]
    confidence: float
    notes: str


def check_ollama_running() -> bool:
    """Check if Ollama is running."""
    try:
        response = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=2)
        return response.status_code == 200
    except:
        return False


def categorize_transaction(merchant: str, amount: float = None) -> OllamaResponse:
    """
    Use LLM to categorize a transaction.
    Returns category, confidence score, and reasoning.
    """
    if not check_ollama_running():
        return OllamaResponse(
            category="Other",
            confidence=0.0,
            reasoning="Ollama not running. Set category manually."
        )
    
    prompt = f"""You are a financial categorization expert. 
Categorize this transaction based on the merchant name and amount.

Merchant: {merchant}
Amount: {'$' + str(amount) if amount else 'Unknown'}

Return ONLY a JSON response with this exact format (no markdown, no extra text):
{{
    "category": "category name",
    "confidence": 0.0-1.0,
    "reasoning": "brief explanation"
}}

Use these categories: Food & Dining, Groceries, Coffee & Cafes, Restaurants, Transportation, Gas, Parking, Uber/Lyft, Shopping, Clothing, Electronics, Entertainment, Movies, Music, Games, Utilities, Healthcare, Other."""

    try:
        response = requests.post(
            f"{OLLAMA_BASE_URL}/api/generate",
            json={
                "model": MODEL,
                "prompt": prompt,
                "stream": False,
                "temperature": 0.3,
            },
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            response_text = result.get("response", "").strip()
            
            # Try to extract JSON from response
            try:
                # Find JSON in response
                start_idx = response_text.find("{")
                end_idx = response_text.rfind("}") + 1
                if start_idx != -1 and end_idx > start_idx:
                    json_str = response_text[start_idx:end_idx]
                    data = json.loads(json_str)
                    return OllamaResponse(
                        category=data.get("category", "Other"),
                        confidence=float(data.get("confidence", 0.5)),
                        reasoning=data.get("reasoning", "")
                    )
            except json.JSONDecodeError:
                pass
        
        return OllamaResponse(
            category="Other",
            confidence=0.3,
            reasoning="Could not parse LLM response"
        )
    
    except requests.Timeout:
        return OllamaResponse(
            category="Other",
            confidence=0.0,
            reasoning="LLM request timed out"
        )
    except Exception as e:
        return OllamaResponse(
            category="Other",
            confidence=0.0,
            reasoning=f"Error: {str(e)}"
        )


def detect_bank_schema(sample_text: str, bank_hint: str = "") -> SchemaDetection:
    """
    Analyze sample bank statement text to detect schema.
    """
    if not check_ollama_running():
        return SchemaDetection(
            bank_name="Unknown",
            date_format="MM/DD/YYYY",
            column_mapping={},
            confidence=0.0,
            notes="Ollama not running"
        )
    
    prompt = f"""You are a financial document expert.
Analyze this bank statement sample and identify:
1. Bank name (best guess)
2. Date format (e.g., MM/DD/YYYY, DD/MM/YYYY)
3. Column structure (what columns are present and their order)

Sample:
{sample_text[:500]}

Return ONLY a JSON response (no markdown, no extra text):
{{
    "bank_name": "bank name",
    "date_format": "date format string",
    "column_mapping": {{"col1": "description", "col2": "description"}},
    "confidence": 0.0-1.0,
    "notes": "any issues detected"
}}"""

    try:
        response = requests.post(
            f"{OLLAMA_BASE_URL}/api/generate",
            json={
                "model": MODEL,
                "prompt": prompt,
                "stream": False,
                "temperature": 0.2,
            },
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            response_text = result.get("response", "").strip()
            
            try:
                start_idx = response_text.find("{")
                end_idx = response_text.rfind("}") + 1
                if start_idx != -1 and end_idx > start_idx:
                    json_str = response_text[start_idx:end_idx]
                    data = json.loads(json_str)
                    return SchemaDetection(
                        bank_name=data.get("bank_name", "Unknown"),
                        date_format=data.get("date_format", "MM/DD/YYYY"),
                        column_mapping=data.get("column_mapping", {}),
                        confidence=float(data.get("confidence", 0.5)),
                        notes=data.get("notes", "")
                    )
            except json.JSONDecodeError:
                pass
        
        return SchemaDetection(
            bank_name="Unknown",
            date_format="MM/DD/YYYY",
            column_mapping={},
            confidence=0.0,
            notes="Could not parse LLM response"
        )
    
    except Exception as e:
        return SchemaDetection(
            bank_name="Unknown",
            date_format="MM/DD/YYYY",
            column_mapping={},
            confidence=0.0,
            notes=f"Error: {str(e)}"
        )


def test_ollama():
    """Test Ollama connection and model availability."""
    try:
        response = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get("models", [])
            model_names = [m.get("name") for m in models]
            return {
                "running": True,
                "models": model_names,
                "mistral_available": any("mistral" in m for m in model_names)
            }
    except:
        pass
    
    return {
        "running": False,
        "models": [],
        "mistral_available": False
    }
