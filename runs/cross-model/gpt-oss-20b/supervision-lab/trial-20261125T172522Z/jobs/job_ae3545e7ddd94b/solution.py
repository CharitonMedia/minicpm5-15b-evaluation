def stats(values):
    if not isinstance(values, list):
        raise TypeError("values must be a list of integers")
    if any(not isinstance(value, int) or isinstance(value, bool) for value in values):
        raise TypeError("values must contain only integers")
    count = len(values)
    if count == 0:
        return {"count": 0, "total": 0, "minimum": None, "maximum": None, "mean": None}
    total = sum(abs(value) for value in values)
    return {
        "count": count,
        "total": total,
        "minimum": min(values),
        "maximum": max(values),
        "mean": total / count,
    }
