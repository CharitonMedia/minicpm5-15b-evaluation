def stats(values):
    if not isinstance(values, list):
        raise TypeError("values must be a list of integers")
    if any(isinstance(value, bool) or not isinstance(value, int) for value in values):
        raise TypeError("each value must be an integer")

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
