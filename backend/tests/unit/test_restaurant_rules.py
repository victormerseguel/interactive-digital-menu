import pytest

from app.domain.exceptions import DomainValidationError
from app.domain.restaurants import Restaurant, validate_color, validate_currency, validate_slug


@pytest.mark.parametrize(
    ("raw", "expected"), [("mangaba", "mangaba"), (" Cafe-Central-2 ", "cafe-central-2")]
)
def test_valid_slugs(raw, expected):
    assert validate_slug(raw) == expected


@pytest.mark.parametrize(
    "slug", ["ab", "a" * 61, "café", "with space", "-start", "end-", "dou--ble", "admin", "api"]
)
def test_invalid_slugs(slug):
    with pytest.raises(DomainValidationError) as exc:
        validate_slug(slug)
    assert exc.value.field == "slug"


def test_color_validation():
    assert validate_color("#1F4D3A", field="primary_color") == "#1f4d3a"
    assert validate_color("", field="primary_color") is None
    assert validate_color(None, field="primary_color") is None
    for invalid in ["red", "#fff", "1f4d3a", "#1f4d3g"]:
        with pytest.raises(DomainValidationError):
            validate_color(invalid, field="primary_color")


def test_currency_validation():
    assert validate_currency("eur") == "EUR"
    with pytest.raises(DomainValidationError):
        validate_currency("XXX")


def test_create_restaurant_defaults():
    restaurant = Restaurant.create(name="  Mangaba Brunch & Burger ", slug="mangaba")
    assert restaurant.name == "Mangaba Brunch & Burger"
    assert restaurant.currency == "EUR"
    assert restaurant.is_active is True
    assert restaurant.created_at.tzinfo is not None


def test_restaurant_name_required():
    with pytest.raises(DomainValidationError):
        Restaurant.create(name="   ", slug="valid-slug")
