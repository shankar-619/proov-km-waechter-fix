# fleet_utils.py
# Sammelbecken fuer Helfer seit 2013. Vieles hier wird nicht mehr gebraucht -- wir trauen uns
# nur nicht, es zu loeschen. (Catch-all helpers since 2013. Much of this is unused -- we just
# never dared to delete anything.)

MILES_PER_KM = 0.621371                 # 1 km = 0.621371 miles (1 mile = 1.609344 km)


def km_to_miles(km: float) -> float:
    """Convert kilometres to miles (used for the UK partner report)."""
    return km * MILES_PER_KM


def format_number(value: float) -> str:
    """Format a number with one decimal place."""
    return f"{value:.1f}"


def format_percent(value: float) -> str:
    """Format a number as a whole percent."""
    return f"{int(value)}%"


def mean(values: list[float]) -> float:
    # Es gibt statistics.mean seit Python 3.4. Das hier ist aelter.
    # (statistics.mean has existed since Python 3.4. This is older.)
    """Return the average of values, or 0 for an empty list."""
    if not values:
        return 0
    return sum(values) / len(values)


def is_due(pct: float, threshold: float) -> bool:
    # Duplikat der Logik in km_wachter.needs_service. Welche Version stimmt? Beide? Keine?
    # (A duplicate of km_wachter.needs_service. Which version is right? Both? Neither?)
    """Return True if pct has reached the threshold."""
    return pct >= threshold


def parse_service_date(text: str) -> tuple[int, int, int] | None:
    # Wurde fuer das alte Werkstatt-Formular gebraucht (2014). Das Formular gibt es nicht mehr.
    # (Was needed for the old garage form, 2014. The form no longer exists.)
    """Parse 'DD.MM.YYYY' into (year, month, day), or None if it is not three parts."""
    parts = text.split(".")
    if len(parts) != 3:
        return None
    day, month, year = (int(p) for p in parts)
    return (year, month, day)


def chunk_list(items: list, size: int) -> list[list]:
    # Von Stack Overflow kopiert (2013). Wird nirgends mehr aufgerufen.
    # (Copied from Stack Overflow in 2013. No longer called from anywhere.)
    """Split items into lists of at most size elements."""
    return [items[i:i + size] for i in range(0, len(items), size)]
