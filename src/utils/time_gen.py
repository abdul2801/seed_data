from datetime import datetime, timedelta
import random

def random_date(start, end):
    """Generate a random datetime between `start` and `end`"""
    delta = end - start
    int_delta = (delta.days * 24 * 60 * 60) + delta.seconds
    random_second = random.randrange(int_delta)
    return start + timedelta(seconds=random_second)

def business_day_offset(date, days):
    """Add business days to a date."""
    current = date
    while days > 0:
        current += timedelta(days=1)
        if current.weekday() < 5: # Mon-Fri
            days -= 1
    return current
