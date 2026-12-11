"""Pydantic model for sell and restock requests."""

from pydantic import BaseModel, Field, StrictInt


class QuantityRequest(BaseModel):
    """Require a positive integer quantity for stock operations."""

    quantity: StrictInt = Field(..., gt=0)
