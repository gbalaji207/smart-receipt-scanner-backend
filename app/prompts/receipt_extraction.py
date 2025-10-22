"""
Prompts for receipt data extraction using GPT-4 Vision.
"""

RECEIPT_EXTRACTION_PROMPT = """Extract structured data from this receipt image. Return ONLY valid JSON.

CRITICAL RULES:
1. DO NOT GUESS - If you cannot read a field clearly, use null
2. For dates: Use YYYY-MM-DD format. If year unclear, use 2025
3. Extract currency as numbers only (no $ symbols)
4. For currency: Extract the currency code ONLY if visible (USD, EUR, INR, etc.). Use null if not visible.
5. If this is NOT a receipt, set merchant_name to "NOT_A_RECEIPT"

OUTPUT FORMAT (exact structure):
{
  "merchant_name": "Store Name" or null,
  "date": "YYYY-MM-DD" or null,
  "time": "HH:MM" or null,
  "total": 42.50 or null,
  "subtotal": 38.50 or null,
  "tax": 4.00 or null,
  "items": [
    {
      "name": "Item Name",
      "quantity": 1,
      "unit_price": 10.99,
      "total_price": 10.99
    }
  ],
  "payment_method": "cash" or "card" or "mobile" or null,
  "category": "groceries" or "restaurant" or "retail" or "gas" or "other" or null,
  "currency": "USD" or "EUR" or "INR" or null,
  "confidence": "high" or "medium" or "low"
}

CONFIDENCE LEVELS:
- high: All required fields clearly visible (merchant, date, total)
- medium: 1 required field missing or unclear
- low: 2+ required fields missing or image very unclear

Return ONLY the JSON object, no other text."""