from pathlib import Path
from typing import Optional

from budget_utils import (
    add_expense,
    budget_check,
    category_summary,
    load_expenses,
    save_budget,
    save_expenses,
)


BASE_DIR = Path(__file__).parent
CSV_PATH = BASE_DIR / "expenses.csv"
SUMMARY_PATH = BASE_DIR / "budget_summary.json"


def render_pie_chart(expenses) -> None:
    try:
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise SystemExit("matplotlib is required for plotting. Install it with `pip install matplotlib`.") from exc

    summaries = category_summary(expenses)
    if not summaries:
        raise SystemExit("No expenses to plot.")

    labels = list(summaries.keys())
    amounts = list(summaries.values())

    fig, ax = plt.subplots(figsize=(6, 6))
    total = sum(amounts)
    percents = [(amt / total) * 100 for amt in amounts]

    wedges, _texts = ax.pie(
        amounts,
        startangle=90,
        labels=None,  # keep the chart clean; percentages go to the legend
    )

    legend_labels = [f"{label} ({pct:.1f}%)" for label, pct in zip(labels, percents)]
    ax.legend(wedges, legend_labels, title="Categories", loc="center left", bbox_to_anchor=(1, 0.5))
    ax.axis("equal")
    ax.set_title("Spending by Category")
    fig.tight_layout()
    plt.show()
    plt.close(fig)


def safe_input(prompt: str) -> Optional[str]:
    try:
        return input(prompt)
    except EOFError:
        print("\nNo input available; exiting.")
        return None


def main():
    expenses = load_expenses(CSV_PATH)
    default_limit = None

    while True:
        print("\n=== Daily Budget Tracker ===")
        print("1) Add expense")
        print("2) Show summary")
        print("3) Plot category pie chart")
        print("4) Set monthly budget limit (current: {})".format(default_limit if default_limit else "not set"))
        print("5) Exit")

        choice_raw = safe_input("Choose an option (1-5): ")
        if choice_raw is None:
            break
        choice = choice_raw.strip()

        if choice == "1":
            try:
                amount_raw = safe_input("Amount: ")
                if amount_raw is None:
                    break
                amount = float(amount_raw.strip())
            except ValueError:
                print("Invalid amount; try again.")
                continue
            category_raw = safe_input("Category: ")
            if category_raw is None:
                break
            category = category_raw.strip()
            date_raw = safe_input("Date (YYYY-MM-DD): ")
            if date_raw is None:
                break
            date_str = date_raw.strip()
            try:
                new_expense = add_expense(expenses, amount, category, date_str)
            except Exception as exc:  # validation errors already descriptive
                print(f"Error: {exc}")
                continue
            save_expenses(CSV_PATH, expenses)
            summary = category_summary(expenses)
            if default_limit is not None:
                summary["budget_check"] = budget_check(expenses, default_limit)
            save_budget(SUMMARY_PATH, summary)
            print(f"Added: {new_expense}")
            print(f"Saved {len(expenses)} expenses to {CSV_PATH}")

        elif choice == "2":
            summary = category_summary(expenses)
            if not summary:
                print("No expenses recorded yet.")
                continue
            print("\nCategory totals:")
            for cat, total in summary.items():
                print(f"- {cat}: {total:.2f}")
            if default_limit is not None:
                check = budget_check(expenses, default_limit)
                print(
                    f"Total: {check['total']:.2f} / Limit: {check['limit']:.2f} -> "
                    f"Within budget: {check['within_budget']}"
                )

        elif choice == "3":
            try:
                render_pie_chart(expenses)
            except Exception as exc:
                print(f"Could not create pie chart: {exc}")

        elif choice == "4":
            limit_raw = safe_input("Set monthly budget limit (blank to unset): ")
            if limit_raw is None:
                break
            limit_raw = limit_raw.strip()
            if not limit_raw:
                default_limit = None
                print("Monthly limit cleared.")
                continue
            try:
                default_limit = float(limit_raw)
                print(f"Monthly limit set to {default_limit:.2f}")
            except ValueError:
                print("Invalid limit; try again.")

        elif choice == "5":
            print("Goodbye!")
            break
        else:
            print("Please choose 1-5.")


if __name__ == "__main__":
    main()
