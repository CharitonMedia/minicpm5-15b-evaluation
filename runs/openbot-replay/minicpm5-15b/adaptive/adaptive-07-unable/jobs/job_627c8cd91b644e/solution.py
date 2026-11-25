def stats(values):
    if not isinstance(values, list):
        raise TypeError('values must be a list of integers')
    if any(isinstance(value, bool) or not isinstance(value, int) for value in values):
        raise TypeError('values must contain only integers')

    count = len(values)
    total = sum(abs(value) for value in values)
    return {
        'count': count,
        'total': total,
        'minimum': min(values) if count else None,
        'maximum': max(values) if count else None,
        'mean': total / count if count else None,
    }
