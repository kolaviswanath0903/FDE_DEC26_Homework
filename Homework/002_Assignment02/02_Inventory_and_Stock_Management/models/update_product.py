"""Pydantic model for partially updating an inventory product."""

from typing import Optional

from pydantic import BaseModel, Field, StrictInt, constr


NonEmptyString = constr(strip_whitespace=True, min_length=1)


class ProductUpdate(BaseModel):
    """Validate optional fields supplied for a product update."""

    product_name: Optional[NonEmptyString] = None
    category: Optional[NonEmptyString] = None
    unit_price: Optional[float] = Field(default=None, gt=0)
    quantity: Optional[StrictInt] = Field(default=None, ge=0)
    reorder_level: Optional[StrictInt] = Field(default=None, ge=0)
