"""Spend tracking module."""
import json
from pathlib import Path


def add_expense(file_path: str, amount: int, category: str) -> None:
    """Add an expense entry.
    
    Args:
        file_path: Path to the JSON file storing expenses.
        amount: Amount in whole cents (must be positive).
        category: Category name (must not be empty).
    
    Raises:
        ValueError: If amount is zero or negative, or category is empty.
    """
    if amount <= 0:
        raise ValueError("Amount must be positive")
    if not category:
        raise ValueError("Category must not be empty")
    
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    
    data = []
    if path.exists():
        with open(path) as f:
            data = json.load(f)
    
    data.append({"amount": amount, "category": category})
    
    with open(path, "w") as f:
        json.dump(data, f, indent=2)


def total_by_category(file_path: str, category: str | None = None) -> int | dict[str, int]:
    """Get total amount by category.
    
    Args:
        file_path: Path to the JSON file storing expenses.
        category: Optional category name. If None, return dict of all categories.
    
    Returns:
        If category is None: dict mapping category names to total amounts.
        If category is provided: integer total amount for that category.
    """
    path = Path(file_path)
    
    data = []
    if path.exists():
        with open(path) as f:
            data = json.load(f)
    
    if category is None:
        totals = {}
        for entry in data:
            cat = entry["category"]
            totals[cat] = totals.get(cat, 0) + entry["amount"]
        return totals
    
    return sum(
        entry["amount"] for entry in data if entry["category"] == category
    )
