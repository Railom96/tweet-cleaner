from datetime import date, timedelta


def cutoff_from_days(days: int, today: date | None = None) -> date:
    if days <= 0:
        raise ValueError("Days must be greater than zero.")

    reference_date = today or date.today()
    return reference_date - timedelta(days=days)
