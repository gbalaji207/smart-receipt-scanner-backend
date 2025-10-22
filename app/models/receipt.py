from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class ReceiptItem(BaseModel):
    """Individual item on a receipt"""
    name: str
    quantity: Optional[float] = None
    unit_price: Optional[float] = None
    total_price: Optional[float] = None

class ReceiptData(BaseModel):
    """Structured receipt data extracted from image"""
    merchant_name: Optional[str] = Field(None, description="Store/restaurant name")
    date: Optional[str] = Field(None, description="Transaction date (YYYY-MM-DD format)")
    time: Optional[str] = Field(None, description="Transaction time")
    total: Optional[float] = Field(None, description="Total amount")
    subtotal: Optional[float] = Field(None, description="Subtotal before tax")
    tax: Optional[float] = Field(None, description="Tax amount")
    items: list[ReceiptItem] = Field(default_factory=list, description="List of items purchased")
    payment_method: Optional[str] = Field(None, description="Payment method (cash, card, etc.)")
    category: Optional[str] = Field(None, description="Receipt category (food, retail, gas, etc.)")
    currency: Optional[str] = Field(None, description="Currency code")
    confidence: Optional[str] = Field(None, description="Extraction confidence level")
    warnings: list[str] = Field(default_factory=list)

class ReceiptExtractionResponse(BaseModel):
    """API response for receipt extraction"""
    success: bool
    message: str
    receipt_data: Optional[ReceiptData] = None
    tokens_used: Optional[int] = None
    processing_time_ms: Optional[int] = None
    optimization_info: Optional[dict] = None