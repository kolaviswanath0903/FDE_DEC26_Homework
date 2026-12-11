"""Pydantic model for creating an inventory product."""

from pydantic import BaseModel, Field, StrictInt, constr


NonEmptyString = constr(strip_whitespace=True, min_length=1)


class ProductCreate(BaseModel):
    """Validate the fields required to create a product."""

    product_name: NonEmptyString
    category: NonEmptyString
    unit_price: float = Field(..., gt=0)
    quantity: StrictInt = Field(..., ge=0)
    reorder_level: StrictInt = Field(..., ge=0)
