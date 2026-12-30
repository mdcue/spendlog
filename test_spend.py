"""Tests for spend module."""
import argparse
import io
import json
import sys

import pytest

from spend import add_expense, delete_expense_cli, list_expense_cli, total_by_category


def test_add_expense_creates_entry(tmp_path):
    """Test that add_expense creates a new expense entry."""
    # Create a temp file path
    data_file = tmp_path / "expenses.json"
    file_path = str(data_file)
    
    # Add an expense
    amount = 100
    category = "food"
    
    add_expense(file_path, amount, category)
    
    # Verify the file was created and contains the expense
    assert data_file.exists()
    
    with open(data_file) as f:
        expenses = json.load(f)
    
    assert len(expenses) == 1
    assert expenses[0]["amount"] == amount
    assert expenses[0]["category"] == category


def test_add_expense_multiple_entries(tmp_path):
    """Test that multiple expenses are added correctly."""
    data_file = tmp_path / "expenses.json"
    file_path = str(data_file)
    
    # Add multiple expenses
    add_expense(file_path, 100, "food")
    add_expense(file_path, 200, "transport")
    add_expense(file_path, 150, "food")
    
    with open(data_file) as f:
        expenses = json.load(f)
    
    assert len(expenses) == 3
    
    # Verify amounts and categories
    assert expenses[0]["amount"] == 100
    assert expenses[0]["category"] == "food"
    assert expenses[1]["amount"] == 200
    assert expenses[1]["category"] == "transport"
    assert expenses[2]["amount"] == 150
    assert expenses[2]["category"] == "food"


def test_add_expense_with_invalid_amount_fails(tmp_path):
    """Test that add_expense rejects zero or negative amounts."""
    data_file = tmp_path / "expenses.json"
    file_path = str(data_file)
    
    with pytest.raises(ValueError, match="Amount must be positive"):
        add_expense(file_path, 0, "food")
    
    with pytest.raises(ValueError, match="Amount must be positive"):
        add_expense(file_path, -50, "food")


def test_add_expense_with_empty_category_fails(tmp_path):
    """Test that add_expense rejects empty category."""
    data_file = tmp_path / "expenses.json"
    file_path = str(data_file)
    
    with pytest.raises(ValueError, match="Category must not be empty"):
        add_expense(file_path, 100, "")


def test_total_by_category_aggregates_correctly(tmp_path):
    """Test that total_by_category correctly sums amounts per category."""
    data_file = tmp_path / "expenses.json"
    file_path = str(data_file)
    
    # Add expenses with same category
    add_expense(file_path, 100, "food")
    add_expense(file_path, 200, "food")
    add_expense(file_path, 50, "food")
    add_expense(file_path, 300, "transport")
    
    # Test total for "food" category
    total_food = total_by_category(file_path, "food")
    assert total_food == 350
    
    # Test total for "transport" category
    total_transport = total_by_category(file_path, "transport")
    assert total_transport == 300
    
    # Test total for non-existent category
    total_other = total_by_category(file_path, "entertainment")
    assert total_other == 0
    
    # Test total for all categories
    total_all = total_by_category(file_path)
    assert total_all == {"food": 350, "transport": 300}


def test_add_expense_cli_with_invalid_amount():
    """Test that CLI handles invalid amounts (inf, nan) gracefully."""
    from spend import add_expense_cli

    # Test with infinity
    args = argparse.Namespace(amount=float("inf"), category="food")
    old_stdout, old_stderr = sys.stdout, sys.stderr
    sys.stdout, sys.stderr = io.StringIO(), io.StringIO()
    add_expense_cli(args)
    stdout, stderr = sys.stdout, sys.stderr
    sys.stdout, sys.stderr = old_stdout, old_stderr
    assert "Error" in stdout.getvalue() or "Error" in stderr.getvalue()

    # Test with NaN
    args = argparse.Namespace(amount=float("nan"), category="food")
    old_stdout, old_stderr = sys.stdout, sys.stderr
    sys.stdout, sys.stderr = io.StringIO(), io.StringIO()
    add_expense_cli(args)
    stdout, stderr = sys.stdout, sys.stderr
    sys.stdout, sys.stderr = old_stdout, old_stderr
    assert "Error" in stdout.getvalue() or "Error" in stderr.getvalue()


# Tests for list command
def test_list_expenses_shows_numbered_list(tmp_path):
    """Test that list shows expenses with numbers starting at 1."""
    data_file = tmp_path / "expenses.json"
    file_path = str(data_file)
    
    # Add multiple expenses
    add_expense(file_path, 100, "food")
    add_expense(file_path, 200, "transport")
    add_expense(file_path, 150, "food")
    
    # Capture stdout
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    
    list_expense_cli(args=argparse.Namespace(file_path=str(data_file)))
    
    output = sys.stdout.getvalue()
    sys.stdout = old_stdout
    
    # Verify output has 3 numbered lines (excluding header)
    lines = output.strip().split('\n')
    # Filter to only numbered expense lines
    # Format is "  N. category: $X.XX" - starts with two spaces and a number
    numbered_lines = [line for line in lines if line.strip() and line[0] == ' ' and line[1] == ' ']
    assert len(numbered_lines) == 3
    assert numbered_lines[0].startswith("  1. ")
    assert numbered_lines[1].startswith("  2. ")
    assert numbered_lines[2].startswith("  3. ")
    assert "food" in numbered_lines[0]
    assert "transport" in numbered_lines[1]
    assert "food" in numbered_lines[2]


def test_list_expenses_empty_file(tmp_path):
    """Test that list shows message when file is empty."""
    data_file = tmp_path / "expenses.json"
    str(data_file)
    
    # Create empty file
    with open(data_file, 'w') as f:
        json.dump([], f)
    
    # Capture stdout
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    
    list_expense_cli(args=argparse.Namespace(file_path=str(data_file)))
    
    output = sys.stdout.getvalue()
    sys.stdout = old_stdout
    
    assert "No expenses" in output


def test_list_expenses_nonexistent_file(tmp_path):
    """Test that list handles nonexistent file gracefully."""
    file_path = str(tmp_path / "nonexistent.json")
    
    # Capture stdout
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    
    list_expense_cli(args=argparse.Namespace(file_path=file_path))
    
    output = sys.stdout.getvalue()
    sys.stdout = old_stdout
    
    assert "No expenses" in output


# Tests for delete command
def test_delete_expense_removes_correct_entry(tmp_path):
    """Test that delete removes the expense at the given number."""
    data_file = tmp_path / "expenses.json"
    file_path = str(data_file)
    
    # Add multiple expenses
    add_expense(file_path, 100, "food")
    add_expense(file_path, 200, "transport")
    add_expense(file_path, 150, "food")
    
    # Capture stdout
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    
    delete_expense_cli(args=argparse.Namespace(file_path=str(data_file), number="2"))
    
    output = sys.stdout.getvalue()
    sys.stdout = old_stdout
    
    # Verify message
    assert "Deleted" in output
    
    # Verify expense 2 is removed
    with open(data_file) as f:
        expenses = json.load(f)
    
    assert len(expenses) == 2
    assert expenses[0]["amount"] == 100
    assert expenses[0]["category"] == "food"
    assert expenses[1]["amount"] == 150


def test_delete_expense_invalid_number(tmp_path):
    """Test that delete handles invalid numbers."""
    data_file = tmp_path / "expenses.json"
    file_path = str(data_file)
    
    # Add one expense
    add_expense(file_path, 100, "food")
    
    # Test with negative number
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    delete_expense_cli(args=argparse.Namespace(file_path=str(data_file), number="-1"))
    output = sys.stdout.getvalue()
    sys.stdout = old_stdout
    assert "Error" in output
    # File should not be modified
    with open(data_file) as f:
        expenses = json.load(f)
    assert len(expenses) == 1
    
    # Test with zero
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    delete_expense_cli(args=argparse.Namespace(file_path=str(data_file), number="0"))
    output = sys.stdout.getvalue()
    sys.stdout = old_stdout
    assert "Error" in output
    
    # Test with number too high
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    delete_expense_cli(args=argparse.Namespace(file_path=str(data_file), number="100"))
    output = sys.stdout.getvalue()
    sys.stdout = old_stdout
    assert "Error" in output
    
    # Test with non-numeric string
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    delete_expense_cli(args=argparse.Namespace(file_path=str(data_file), number="abc"))
    output = sys.stdout.getvalue()
    sys.stdout = old_stdout
    assert "Error" in output


def test_delete_expense_nonexistent_file(tmp_path):
    """Test that delete handles nonexistent file gracefully."""
    file_path = str(tmp_path / "nonexistent.json")
    
    # Capture stdout
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    
    delete_expense_cli(args=argparse.Namespace(file_path=file_path, number="1"))
    
    output = sys.stdout.getvalue()
    sys.stdout = old_stdout
    
    assert "Error" in output
