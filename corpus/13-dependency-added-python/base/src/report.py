from datetime import date


def report_date(value: date) -> str:
    return value.strftime('%d/%m/%Y')
