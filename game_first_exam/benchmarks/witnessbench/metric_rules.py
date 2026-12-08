"""Level-completion metrics; won is the primary binary."""

WIN_LEVELS = 5


def validate_metrics(final, instance):
    metrics = final["metrics"]
    if set(metrics) != {'levels_completed', 'win_levels', 'won', 'steps'}:
        raise ValueError('wrong metric keys')
    if metrics['win_levels'] != WIN_LEVELS or not 0 <= metrics['levels_completed'] <= WIN_LEVELS:
        raise ValueError('invalid level counts')
    if metrics['won'] not in (0, 1) or metrics['won'] != int(metrics['levels_completed'] == WIN_LEVELS):
        raise ValueError('inconsistent won')
    if type(metrics['steps']) is not int or metrics['steps'] < 0:
        raise ValueError('invalid steps')
    if final['success'] != (bool(metrics['won']) and not final['sim_error']):
        raise ValueError('inconsistent success')
