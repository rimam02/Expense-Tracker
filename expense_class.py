from dataclasses import dataclass
from datetime import date
from typing import Dict


@dataclass
class Expense:
    amount: float
    category: str
    when: date

    def to_record(self) -> Dict[str, str]:
        """Return a CSV/JSON friendly representation."""
        return {
            "amount": f"{self.amount:.2f}",
            "category": self.category,
            "date": self.when.isoformat(),
        }
