"""Guards the dependency rule: the domain layer depends only on the standard library."""

import ast
from pathlib import Path

import pytest

APP = Path(__file__).resolve().parents[2] / "app"
FORBIDDEN_IN_DOMAIN = (
    "fastapi",
    "sqlalchemy",
    "pydantic",
    "boto3",
    "botocore",
    "jwt",
    "pwdlib",
    "PIL",
    "psycopg",
    "app.",
)
FORBIDDEN_IN_APPLICATION = (
    "fastapi",
    "sqlalchemy",
    "boto3",
    "jwt",
    "pwdlib",
    "PIL",
    "psycopg",
    "app.infrastructure",
    "app.presentation",
)


def imported_modules(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    modules: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            modules.add(node.module)
    return modules


def _files(layer: str) -> list[Path]:
    return sorted((APP / layer).rglob("*.py"))


@pytest.mark.parametrize("path", _files("domain"), ids=lambda p: p.name)
def test_domain_has_no_framework_dependencies(path):
    offending = {m for m in imported_modules(path) if m.startswith(FORBIDDEN_IN_DOMAIN)}
    assert not offending, f"{path.name} imports {offending}"


@pytest.mark.parametrize("path", _files("application"), ids=lambda p: p.name)
def test_application_does_not_depend_on_infrastructure(path):
    offending = {m for m in imported_modules(path) if m.startswith(FORBIDDEN_IN_APPLICATION)}
    assert not offending, f"{path.name} imports {offending}"
