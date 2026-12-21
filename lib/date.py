from datetime import datetime


def is_valid_date(date_str: str, fmt: str = "%Y%m%d") -> bool:
    try:
        datetime.strptime(date_str, fmt)
        return True
    except ValueError:
        return False
