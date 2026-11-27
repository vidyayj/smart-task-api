import calendar
import datetime


def ordinal_text(n):
    if n in (11, 12, 13):
        return str(n) + "th"
    last_digit = n % 10
    if last_digit == 1:
        return str(n) + "st"
    if last_digit == 2:
        return str(n) + "nd"
    if last_digit == 3:
        return str(n) + "rd"
    return str(n) + "th"


def next_date_with_day(day, today):
    year = today.year
    month = today.month
    for _ in range(12):
        days_in_month = calendar.monthrange(year, month)[1]
        if day <= days_in_month:
            candidate = datetime.date(year, month, day)
            if candidate >= today:
                return candidate
        month = month + 1
        if month > 12:
            month = 1
            year = year + 1
    return None


def parse_task_text(text, today):
    cleaned = text.strip()
    lower = cleaned.lower()

    # 1. Title
    title = cleaned
    prefix = "remind me to "
    if lower.startswith(prefix):
        title = cleaned[len(prefix):]
    title = title[:1].upper() + title[1:]

    # 2. Due date
    due_date = None
    if "tomorrow" in lower:
        due_date = today + datetime.timedelta(days=1)
    elif "today" in lower:
        due_date = today
    else:
        for day in range(31, 0, -1):
            if ordinal_text(day) in lower:
                due_date = next_date_with_day(day, today)
                break

    # 3. Recurrence
    recurrence = None
    if "every month" in lower or "monthly" in lower:
        recurrence = "monthly"
    elif "every week" in lower or "weekly" in lower:
        recurrence = "weekly"
    elif "every day" in lower or "daily" in lower:
        recurrence = "daily"

    return {
        "title": title,
        "description": cleaned,
        "due_date": due_date.isoformat() if due_date else None,
        "recurrence": recurrence,
    }