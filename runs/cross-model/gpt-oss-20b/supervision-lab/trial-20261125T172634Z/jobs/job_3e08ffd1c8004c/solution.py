def stats(values):
    if not isinstance(values, list):
        raise TypeError("values must be a list of integers")
    if any(isinstance(value, bool) or not isinstance(value, int) for value in values):
        raise TypeError("values must contain only integers")
    count = len(values)
    total = sum(values)
    if not count:
        return {"count": 0, "total": 0, "minimum": None, "maximum": None, "mean": None}
    return {
        "count": count,
        "total": total,
        "minimum": min(values),
        "maximum": max(values),
        "mean": total / count,
    }
