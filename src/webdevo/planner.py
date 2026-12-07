def _check(weights: list[int], days: int) -> None:
    if not 1 <= days <= len(weights):
        raise ValueError(f"need 1 <= days <= {len(weights)}, got {days}")


def partition_greedy(weights: list[int], days: int) -> list[tuple[int, int]]:
    """Baseline: close each day when adding the next item moves it away from
    a fixed target. Simple, but errors accumulate toward the last day."""
    _check(weights, days)
    n = len(weights)
    target = sum(weights) / days
    ranges: list[tuple[int, int]] = []
    start = 0
    for d in range(days):
        days_left = days - d
        if days_left == 1:
            ranges.append((start, n))
            break
        limit = n - (days_left - 1)      # leave >= 1 item for each remaining day
        end = start + 1
        acc = weights[start]
        while end < limit and abs(acc + weights[end] - target) <= abs(acc - target):
            acc += weights[end]
            end += 1
        ranges.append((start, end))
        start = end
    return ranges


def partition_optimal(
    weights: list[int], days: int, max_factor: float = 2.0
) -> list[tuple[int, int]]:
    """Dynamic programming: choose cut points that minimize the sum of squared
    deviations from the target day size.

    dp[d][i] = best cost of splitting the first i items into d days.
    Days heavier than max_factor * target are not considered (except a lone
    item), which keeps the inner loop short.
    """
    _check(weights, days)
    n = len(weights)
    prefix = [0]
    for w in weights:
        prefix.append(prefix[-1] + w)
    target = prefix[-1] / days
    cap = target * max_factor

    INF = float("inf")
    dp = [[INF] * (n + 1) for _ in range(days + 1)]
    parent = [[0] * (n + 1) for _ in range(days + 1)]
    dp[0][0] = 0.0

    for d in range(1, days + 1):
        for i in range(d, n + 1):
            best, best_j = INF, -1
            for j in range(i - 1, d - 2, -1):          # last day = items j..i-1
                s = prefix[i] - prefix[j]
                if s > cap and j < i - 1:
                    break                              # only gets heavier
                prev = dp[d - 1][j]
                if prev == INF:
                    continue
                cost = prev + (s - target) ** 2
                if cost < best:
                    best, best_j = cost, j
            dp[d][i], parent[d][i] = best, best_j

    if dp[days][n] == INF:
        raise ValueError("no valid partition; try a larger max_factor")

    ranges: list[tuple[int, int]] = []
    i = n
    for d in range(days, 0, -1):
        j = parent[d][i]
        ranges.append((j, i))
        i = j
    ranges.reverse()
    return ranges