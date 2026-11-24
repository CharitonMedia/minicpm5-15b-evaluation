def stats(values):
    if not isinstance(values, list):
        raise TypeError("values must be a list of integers")
    if any(not isinstance(value, int) or isinstance(value, bool) for value in values):
        raise TypeError("values must contain only integers")
    count = len(values)
    total = sum(values)
    return {
        "count": count,
        "total": total,
        "minimum": min(values) if count else None,
        "maximum": max(values) if count else None,
        "mean": total / count if count else None,
    }
