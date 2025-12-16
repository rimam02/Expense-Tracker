import csv
import json
from datetime import datetime
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Optional

from expense_class import Expense

def _parse_date(date_str: str):
    return datetime.strptime(date_str, "%Y-%m-%d").date()


def validate_expense_input(func: Callable) -> Callable:
    """Decorator to validate expense inputs before adding them."""

    def wrapper(expenses: List[Expense], amount: float, category: str, date_str: str, *args, **kwargs):
        if amount <= 0:
            raise ValueError("Amount must be positive.")
        if not category:
            raise ValueError("Category is required.")
        try:
            _parse_date(date_str)
        except ValueError as exc:
            raise ValueError("Date must be in YYYY-MM-DD format.") from exc
        return func(expenses, amount, category.strip(), date_str, *args, **kwargs)

    return wrapper


def ensure_csv(csv_path: Path) -> None:
    """Create CSV with header if missing."""
    if not csv_path.exists():
        csv_path.write_text("amount,category,date\n", encoding="utf-8")


def load_expenses(csv_path: Path) -> List[Expense]:
    ensure_csv(csv_path)
    expenses: List[Expense] = []
    with csv_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            try:
                expenses.append(
                    Expense(
                        amount=float(row["amount"]),
                        category=row["category"],
                        when=_parse_date(row["date"]),
                    )
                )
            except (KeyError, ValueError):
                # Skip invalid rows but keep going.
                continue
    return expenses


def save_expenses(csv_path: Path, expenses: Iterable[Expense]) -> None:
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["amount", "category", "date"])
        writer.writeheader()
        for exp in expenses:
            writer.writerow(exp.to_record())


@validate_expense_input
def add_expense(expenses: List[Expense], amount: float, category: str, date_str: str) -> Expense:
    new_expense = Expense(amount=amount, category=category, when=_parse_date(date_str))
    expenses.append(new_expense)
    return new_expense


total_expense = lambda expenses: sum(exp.amount for exp in expenses)  # noqa: E731


def category_summary(expenses: Iterable[Expense]) -> Dict[str, float]:
    """Return total per category using list comprehension for filtering."""
    categories = {exp.category for exp in expenses}
    return {cat: sum([exp.amount for exp in expenses if exp.category == cat]) for cat in categories}


def budget_check(expenses: Iterable[Expense], monthly_limit: Optional[float] = None) -> Dict[str, float]:
    total = total_expense(expenses)
    result = {"total": total}
    if monthly_limit is not None:
        result["limit"] = monthly_limit
        result["within_budget"] = total <= monthly_limit
    return result


def save_budget(summary_path: Path, data: Dict) -> None:
    summary_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
