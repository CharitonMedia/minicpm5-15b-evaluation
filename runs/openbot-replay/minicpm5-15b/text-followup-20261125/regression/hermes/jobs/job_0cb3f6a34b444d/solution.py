def stats(values):
    if not isinstance(values, list) or any(type(value) is not int for value in values):
        raise TypeError('expected a list of integers')
    if not values:
        return {'count': 0, 'total': 0, 'minimum': None, 'maximum': None, 'mean': None}
    count = len(values)
    total = sum(abs(value) for value in values)
    return {'count': count, 'total': total, 'minimum': min(values),
            'maximum': max(values), 'mean': total / count}
