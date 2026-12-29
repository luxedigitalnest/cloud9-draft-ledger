"""Pure, deterministic draft analysis using user-supplied coaching data."""

CHAMPIONS = {
    'Top A': {'lane': 'top', 'pressure': 8, 'teamfight': 5, 'flex': 7},
    'Top B': {'lane': 'top', 'pressure': 6, 'teamfight': 9, 'flex': 5},
    'Top C': {'lane': 'top', 'pressure': 5, 'teamfight': 8, 'flex': 8},
    'Jungle C': {'lane': 'jungle', 'pressure': 6, 'teamfight': 9, 'flex': 4},
    'Jungle B': {'lane': 'jungle', 'pressure': 9, 'teamfight': 5, 'flex': 6},
    'Jungle A': {'lane': 'jungle', 'pressure': 7, 'teamfight': 8, 'flex': 6},
    'Mid A': {'lane': 'mid', 'pressure': 9, 'teamfight': 6, 'flex': 6},
    'Mid B': {'lane': 'mid', 'pressure': 5, 'teamfight': 9, 'flex': 8},
    'Mid C': {'lane': 'mid', 'pressure': 8, 'teamfight': 7, 'flex': 4},
    'Bot C': {'lane': 'bot', 'pressure': 7, 'teamfight': 8, 'flex': 3},
    'Bot A': {'lane': 'bot', 'pressure': 8, 'teamfight': 6, 'flex': 5},
    'Bot B': {'lane': 'bot', 'pressure': 7, 'teamfight': 7, 'flex': 7},
    'Support C': {'lane': 'support', 'pressure': 5, 'teamfight': 8, 'flex': 8},
    'Support B': {'lane': 'support', 'pressure': 7, 'teamfight': 7, 'flex': 7},
    'Support A': {'lane': 'support', 'pressure': 6, 'teamfight': 8, 'flex': 5},
}
WEIGHTS = {'pressure': .4, 'teamfight': .4, 'flex': .2}


def analyze(history, picks, bans, lane, weights=None):
    """History contains champions used by our team in previous games."""
    if lane not in {v['lane'] for v in CHAMPIONS.values()}:
        raise ValueError('Unknown lane')
    for group in (history, picks, bans):
        if not isinstance(group, list) or any(not isinstance(n, str) or n not in CHAMPIONS for n in group):
            raise ValueError('Expected lists of known champions')
        if len(set(group)) != len(group):
            raise ValueError('Duplicate champion in a list')
    if set(picks) & (set(history) | set(bans)):
        raise ValueError('Current pick is unavailable')
    weights = WEIGHTS if weights is None else weights
    if not isinstance(weights, dict) or set(weights) != set(WEIGHTS):
        raise ValueError('Expected pressure, teamfight and flex weights')
    if any(type(v) not in (int, float) or not 0 <= v <= 100 for v in weights.values()) or not sum(weights.values()):
        raise ValueError('Weights must be 0–100 with a positive total')
    total = sum(weights.values())
    unavailable = set(history) | set(picks) | set(bans)
    results = []
    for name, stats in CHAMPIONS.items():
        if name in unavailable or stats['lane'] != lane:
            continue
        score = round(sum(stats[k] * w for k, w in weights.items()) / total, 2)
        results.append({'name': name, 'score': score, 'metrics': {k: stats[k] for k in WEIGHTS}})
    return sorted(results, key=lambda x: (-x['score'], x['name']))


def _series_history(games):
    """Validate the illustrative rule: a pick cannot repeat in this series."""
    if not isinstance(games, list):
        raise ValueError('Expected list of earlier games')
    history = []
    for game in games:
        if not isinstance(game, list) or not game:
            raise ValueError('Each completed game needs at least one pick')
        if any(not isinstance(name, str) or name not in CHAMPIONS for name in game):
            raise ValueError('Expected lists of known champions')
        if len(set(game)) != len(game) or set(game) & set(history):
            raise ValueError('A prior champion cannot repeat in the series')
        history.extend(game)
    return history


def analyze_series(games, picks, bans, lane, weights=None):
    """Return rankings alongside auditable exclusion reasons, without mutation."""
    history = _series_history(games)
    candidates = analyze(history, picks, bans, lane, weights)
    excluded = []
    for name in sorted(CHAMPIONS):
        reasons = [f'Used in game {index}' for index, game in enumerate(games, 1) if name in game]
        if name in picks:
            reasons.append('Current pick')
        if name in bans:
            reasons.append('Current ban')
        if reasons:
            excluded.append({'name': name, 'reasons': reasons})
    return {'game': len(games) + 1, 'candidates': candidates, 'excluded': excluded}


def advance_series(games, picks, bans):
    """Commit current picks as a game; bans are local to that game."""
    history = _series_history(games)
    analyze(history, picks, bans, 'top')
    if not picks:
        raise ValueError('Select at least one current pick before completing a game')
    return [list(game) for game in games] + [list(picks)]
