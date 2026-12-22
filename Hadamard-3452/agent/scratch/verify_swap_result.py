"""Independent verifier for scratch/swap_search_1_9_11_57_result.json.

Only standard library.  Rebuilds L, the flip sets and the four rows, then
computes every periodic autocorrelation sum for shifts 0..862 directly.
"""

import json
from pathlib import Path

N = 863
HALF = 431
RESULT = Path("scratch/swap_search_1_9_11_57_result.json")


def main():
    data = json.loads(RESULT.read_text(encoding="utf-8"))

    L = [1] * N
    for j in range(1, N):
        L[j] = 1 if pow(j, (N - 1) // 2, N) == 1 else -1
    qnr = set(j for j in range(1, N) if L[j] == -1)

    flips = data["best_flip_indices"]
    expected_sizes = [4, 5, 28]
    assert [len(T) for T in flips] == expected_sizes
    for T in flips:
        assert len(T) == len(set(T)), "duplicate flip index"
        assert set(T) <= qnr, "flip index is not QNR/negative in L"

    rows = [L[:]]
    for T in flips:
        row = L[:]
        for j in T:
            row[j] = 1
        rows.append(row)

    row_sums = [sum(row) for row in rows]
    assert row_sums == [1, 9, 11, 57], row_sums

    total = []
    for t in range(N):
        s = 0
        for row in rows:
            for i in range(N):
                s += row[i] * row[(i + t) % N]
        total.append(s)

    assert total[0] == 4 * N
    symmetry_ok = all(total[t] == total[N - t] for t in range(1, HALF + 1))
    score_431 = sum(total[t] * total[t] for t in range(1, HALF + 1))
    sumsq_862 = sum(total[t] * total[t] for t in range(1, N))
    nonzero_862 = sum(total[t] != 0 for t in range(1, N))
    max_abs = max(abs(total[t]) for t in range(1, N))
    matches_recorded = (score_431 == data["best_score_1_431"])

    print("independent verification of recorded best state")
    print(f"row sums = {row_sums}")
    print(f"t=0 total = {total[0]}")
    print(f"symmetry C(t)=C(863-t): {symmetry_ok}")
    print(f"score over shifts 1..431 = {score_431}")
    print(f"matches recorded best score: {matches_recorded}")
    print(f"nonzero shifts among 1..862 = {nonzero_862}")
    print(f"max |total autocorrelation| = {max_abs}")
    print(f"sum of squares over 862 nonzero shifts = {sumsq_862}")
    print(f"all 862 nonzero shifts vanish: {nonzero_862 == 0}")


if __name__ == "__main__":
    main()
