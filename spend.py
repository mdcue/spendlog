"""Spend tracking module."""
import argparse
import json
import math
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


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(description="Track expenses")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # add command
    add_parser = subparsers.add_parser("add", help="Add an expense")
    add_parser.add_argument("amount", type=float, help="Amount in dollars")
    add_parser.add_argument("category", help="Category name")
    add_parser.set_defaults(func=add_expense_cli)

    # total command
    total_parser = subparsers.add_parser("total", help="Show total by category")
    total_parser.add_argument(
        "category",
        nargs="?",
        help="Optional category name. If omitted, show all categories."
    )
    total_parser.set_defaults(func=total_by_category_cli)

    # list command
    list_parser = subparsers.add_parser("list", help="List all expenses")
    list_parser.set_defaults(func=list_expense_cli)

    # delete command
    delete_parser = subparsers.add_parser("delete", help="Delete an expense by number")
    delete_parser.add_argument("number", help="Expense number to delete (1-indexed)")
    delete_parser.set_defaults(func=delete_expense_cli)

    args = parser.parse_args()
    args.func(args)


def add_expense_cli(args):
    """CLI wrapper for add_expense."""
    # Validate that amount is a finite number
    if not isinstance(args.amount, (int, float)):
        print("Error: Amount must be a valid number")
        return
    
    if math.isinf(args.amount) or math.isnan(args.amount):
        print("Error: Amount must be a valid number")
        return
    
    # Convert dollars to whole cents
    cents = round(args.amount * 100)
    if cents <= 0:
        print("Error: Amount must be positive")
        return
    if not args.category:
        print("Error: Category must not be empty")
        return

    file_path = "spend.json"
    add_expense(file_path, cents, args.category)
    print(f"Added {args.amount} to {args.category}")


def total_by_category_cli(args):
    """CLI wrapper for total_by_category."""
    file_path = "spend.json"
    result = total_by_category(file_path, args.category)

    # If category is None, return dict of all categories
    if isinstance(result, dict):
        print("Total by category:")
        for cat, total in result.items():
            dollars = total / 100
            print(f"  {cat}: ${dollars:.2f}")
    else:
        # Single category total
        dollars = result / 100
        print(f"Total for {args.category}: ${dollars:.2f}")


def list_expense_cli(args):
    """CLI wrapper for list expenses."""
    file_path = getattr(args, 'file_path', 'spend.json')
    
    path = Path(file_path)
    if not path.exists():
        print("No expenses found")
        return
    
    with open(path) as f:
        expenses = json.load(f)
    
    if not expenses:
        print("No expenses found")
        return
    
    print("Expenses:")
    for i, expense in enumerate(expenses, start=1):
        amount = expense["amount"] / 100
        print(f"  {i}. {expense['category']}: ${amount:.2f}")


def delete_expense_cli(args):
    """CLI wrapper for delete expense by number."""
    file_path = getattr(args, 'file_path', 'spend.json')
    
    try:
        number = int(args.number)
    except (ValueError, TypeError):
        print("Error: Number must be a valid integer")
        return
    
    if number <= 0:
        print("Error: Number must be positive")
        return
    
    path = Path(file_path)
    if not path.exists():
        print("Error: No expenses file found")
        return
    
    with open(path) as f:
        expenses = json.load(f)
    
    if number > len(expenses):
        print(f"Error: Number {number} is out of range")
        return
    
    deleted = expenses.pop(number - 1)
    
    with open(path, "w") as f:
        json.dump(expenses, f, indent=2)
    
    amount = deleted["amount"] / 100
    print(f"Deleted {deleted['category']}: ${amount:.2f}")


if __name__ == "__main__":
    main()
