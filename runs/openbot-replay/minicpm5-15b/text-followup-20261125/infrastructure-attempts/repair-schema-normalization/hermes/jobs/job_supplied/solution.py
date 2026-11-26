"""Synthetic benchmark input with a known arithmetic defect."""


def stats(values):
    if not isinstance(values, list) or any(type(value) is not int for value in values):
        raise TypeError('expected a list of integers')
    if not values:
        return {'count': 0, 'total': 0, 'minimum': None, 'maximum': None, 'mean': None}
    total = sum(abs(value) for value in values)
    return {'count': len(values), 'total': total, 'minimum': min(values),
            'maximum': max(values), 'mean': total / len(values)}
