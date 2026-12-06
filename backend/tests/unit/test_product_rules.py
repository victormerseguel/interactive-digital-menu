import uuid
from decimal import Decimal

import pytest

from app.domain.exceptions import DomainValidationError
from app.domain.products import Product, ProductDetails, validate_price


@pytest.mark.parametrize(
    ("raw", "expected"), [("12.90", "12.90"), ("0", "0.00"), (7, "7.00"), ("99999999.99", "99999999.99")]
)
def test_valid_prices(raw, expected):
    assert validate_price(raw) == Decimal(expected)


@pytest.mark.parametrize("raw", ["-0.01", "12.999", "100000000.00", "abc", "NaN", "Infinity"])
def test_invalid_prices(raw):
    with pytest.raises(DomainValidationError) as exc:
        validate_price(raw)
    assert exc.value.field == "price"


def _details(**overrides):
    data = {
        "name": "Hambúrguer Artesanal",
        "description": "Brioche, carne e cheddar.",
        "ingredients": "brioche, carne, cheddar, alface e molho da casa",
        "allergens": "trigo, leite e ovos",
        "additional_info": None,
        "price": "12.90",
    }
    data.update(overrides)
    return ProductDetails.validated(**data)


def test_product_details_require_allergens_declared_by_manager():
    with pytest.raises(DomainValidationError) as exc:
        _details(allergens="  ")
    assert exc.value.field == "allergens"


def test_product_availability_toggle_keeps_product_active():
    product = Product.create(restaurant_id=uuid.uuid4(), category_id=uuid.uuid4(), details=_details())
    assert product.is_available is True
    product.set_availability(False)
    assert product.is_available is False
    assert product.is_active is True


def test_apply_details_updates_price_and_text():
    product = Product.create(restaurant_id=uuid.uuid4(), category_id=uuid.uuid4(), details=_details())
    product.apply_details(_details(price="13.50", name="Hambúrguer da Casa"))
    assert product.price == Decimal("13.50")
    assert product.name == "Hambúrguer da Casa"


def test_validate_price_rejects_binary_floats():
    from app.domain.exceptions import DomainValidationError
    from app.domain.products import validate_price

    with pytest.raises(DomainValidationError) as error:
        validate_price(12.9)  # type: ignore[arg-type]
    assert error.value.field == "price"
