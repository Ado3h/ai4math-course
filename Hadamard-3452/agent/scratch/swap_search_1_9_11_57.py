"""H3452: bounded fixed-weight swap search toward row-sum tuple (1,9,11,57).

Standard-library only, reproducible by seed.  Base sequence L is the modified
Legendre sequence of length n=863 (L[0]=1, L[j]=(j|863) for j!=0).  We fix the
first sequence to L and in three copies flip respectively 4, 5, 28 negative
positions (i.e. QNR positions) to +1.  Thus the row sums are 1,9,11,57.

A move swaps one currently flipped QNR position with one unflipped QNR
position inside one of the three copies, preserving the weights 4,5,28.
The objective is
    S = sum_{t=1}^{431} (C_a(t)+C_b(t)+C_c(t)+C_d(t))^2 .
The best state is checked independently over all 862 nonzero shifts at the end.

No conclusion about nonexistence is drawn from any search failure.
"""

import argparse
import json
import random
import time
from pathlib import Path

N = 863
HALF = 431
BASE_TUPLE = (1, 9, 11, 57)
FLIP_COUNTS = (4, 5, 28)  # (s_i - 1) / 2 for the three copies


def legendre_sequence():
    """L[0]=1 and L[j]=Legendre(j;863) in {+1,-1} for j!=0."""
    L = [1] * N
    for j in range(1, N):
        L[j] = 1 if pow(j, (N - 1) // 2, N) == 1 else -1
    return L


def autocorr_half(row):
    """Periodic autocorrelation for shifts 1..431 (symmetric half)."""
    return [sum(row[i] * row[(i + t) % N] for i in range(N))
            for t in range(1, HALF + 1)]


def direct_total_autocorr(rows):
    """Independent direct computation for all shifts 0..862."""
    out = []
    for t in range(N):
        total = 0
        for row in rows:
            total += sum(row[i] * row[(i + t) % N] for i in range(N))
        out.append(total)
    return out


def build_rows(L, flip_sets):
    rows = [L[:]]
    for T in flip_sets:
        row = L[:]
        for j in T:
            if row[j] != -1:
                raise AssertionError("attempted to flip a non-negative position")
            row[j] = 1
        rows.append(row)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=3452)
    ap.add_argument("--budget", type=int, default=120000)
    ap.add_argument("--stall", type=int, default=4000)
    ap.add_argument("--kicks", type=int, default=2)
    ap.add_argument("--result", type=str,
                    default="scratch/swap_search_1_9_11_57_result.json")
    args = ap.parse_args()

    L = legendre_sequence()
    qnr = [j for j in range(N) if L[j] == -1]
    if len(qnr) != 431:
        raise AssertionError(f"expected 431 QNR positions, got {len(qnr)}")

    # Deterministic initial state: first k QNR positions (ascending) are flipped.
    initial_flips = [qnr[:k] for k in FLIP_COUNTS]
    rows = build_rows(L, initial_flips)

    # The fixed first sequence L has row sum 1; copies have the target row sums.
    row_sums = [sum(r) for r in rows]
    if tuple(row_sums) != BASE_TUPLE:
        raise AssertionError(f"wrong row sums: {row_sums}")

    # Search state for the three copies only.
    seqs = [rows[1][:], rows[2][:], rows[3][:]]
    Ts = [list(T) for T in initial_flips]
    Tset = [set(T) for T in Ts]
    Us = [[x for x in qnr if x not in Tset[r]] for r in range(3)]

    # Total autocorrelation over shifts 1..431.
    acs = [autocorr_half(r) for r in rows]
    A = [sum(acs[r][ti] for r in range(4)) for ti in range(HALF)]
    score = sum(v * v for v in A)
    initial_score = score

    best_score = score
    best_flips = [sorted(T) for T in Ts]
    best_seqs = [s[:] for s in seqs]
    best_A = A[:]

    # Precompute modular index lists for p +/- t, for every QNR position.
    plus_idx = [None] * N
    minus_idx = [None] * N
    for p in qnr:
        plus_idx[p] = [(p + t) % N for t in range(1, HALF + 1)]
        minus_idx[p] = [(p - t) % N for t in range(1, HALF + 1)]

    rng = random.Random(args.seed)
    buf = [0] * HALF
    accepted = 0
    forced_kicks = 0
    improvements = 0
    stagnation = 0
    t0_start = time.perf_counter()

    def evaluate_and_fill(seq, p, q):
        """Return score change for swapping p out and q in; fill delta buffer."""
        pp = plus_idx[p]
        pm = minus_idx[p]
        qp = plus_idx[q]
        qm = minus_idx[q]
        d = (q - p) % N
        if d > HALF:
            d = N - d
        delta_score = 0
        # t index ti corresponds to period shift ti+1.
        for ti in range(HALF):
            dv = 2 * ((seq[qp[ti]] + seq[qm[ti]])
                      - (seq[pp[ti]] + seq[pm[ti]]))
            if ti + 1 == d:
                dv -= 4  # quadratic autocorrelation term of the two changes
            buf[ti] = dv
            delta_score += 2 * A[ti] * dv + dv * dv
        return delta_score

    def apply_swap(copy_idx, ip, iq):
        """Apply a prepared swap, updating seqs, Ts, Us, A in place."""
        nonlocal score
        p = Ts[copy_idx][ip]
        q = Us[copy_idx][iq]
        seq = seqs[copy_idx]
        # buf was filled by evaluate_and_fill(seq, p, q).
        for ti in range(HALF):
            A[ti] += buf[ti]
        score += sum(2 * (A[ti] - buf[ti]) * buf[ti] + buf[ti] * buf[ti]
                     for ti in range(HALF))
        # The line above should equal the previously computed new score.
        # Keep the authoritative score from the full vector to avoid drift.
        score = sum(v * v for v in A)
        seq[p] = -1
        seq[q] = 1
        Ts[copy_idx][ip] = q
        Us[copy_idx][iq] = p

    def reset_to_best_and_kick():
        """Reset to the best state and apply a few unconditional swaps."""
        nonlocal seqs, Ts, Us, A, score, forced_kicks
        seqs = [s[:] for s in best_seqs]
        A = best_A[:]
        score = best_score
        fl = [sorted(T) for T in best_flips]
        Ts = [list(T) for T in fl]
        tsets = [set(T) for T in Ts]
        Us = [[x for x in qnr if x not in tsets[r]] for r in range(3)]
        for _ in range(args.kicks):
            ci = rng.randrange(3)
            ip = rng.randrange(len(Ts[ci]))
            iq = rng.randrange(len(Us[ci]))
            p = Ts[ci][ip]
            q = Us[ci][iq]
            evaluate_and_fill(seqs[ci], p, q)
            apply_swap(ci, ip, iq)
            forced_kicks += 1

    for step in range(args.budget):
        ci = rng.randrange(3)
        ip = rng.randrange(len(Ts[ci]))
        iq = rng.randrange(len(Us[ci]))
        p = Ts[ci][ip]
        q = Us[ci][iq]
        dscore = evaluate_and_fill(seqs[ci], p, q)
        if dscore <= 0:
            apply_swap(ci, ip, iq)
            accepted += 1
            if score < best_score:
                best_score = score
                best_flips = [sorted(T) for T in Ts]
                best_seqs = [s[:] for s in seqs]
                best_A = A[:]
                improvements += 1
                stagnation = 0
            else:
                stagnation += 1
        else:
            stagnation += 1

        if stagnation >= args.stall:
            reset_to_best_and_kick()
            stagnation = 0

    elapsed = time.perf_counter() - t0_start

    # Build the final witness sequences from the recorded best flips.
    best_rows = build_rows(L, best_flips)

    # Independent direct verification over all 862 nonzero shifts.
    full_total = direct_total_autocorr(best_rows)
    full_nonzero = full_total[1:]
    symmetry_ok = all(full_total[t] == full_total[N - t]
                      for t in range(1, HALF + 1))
    direct_score_431 = sum(full_total[t] ** 2 for t in range(1, HALF + 1))
    full_sumsq_862 = sum(v * v for v in full_nonzero)
    nonzero_shift_count = sum(v != 0 for v in full_nonzero)
    max_abs = max(abs(v) for v in full_nonzero)
    t0_ok = (full_total[0] == 4 * N)
    direct_matches_best = (direct_score_431 == best_score)

    result = {
        "n": N,
        "target_row_sums": list(BASE_TUPLE),
        "flip_counts": list(FLIP_COUNTS),
        "seed": args.seed,
        "budget": args.budget,
        "stall_limit": args.stall,
        "kick_count_on_reset": args.kicks,
        "initial_flip_indices": [sorted(T) for T in initial_flips],
        "initial_score_1_431": initial_score,
        "best_score_1_431": best_score,
        "best_flip_indices": best_flips,
        "accepted_moves": accepted,
        "best_improvements": improvements,
        "forced_kicks": forced_kicks,
        "elapsed_seconds": elapsed,
        "row_sums_at_best": [sum(r) for r in best_rows],
        "verification_all_862": {
            "t0_equals_3452": t0_ok,
            "symmetry_C(t)=C(863-t)": symmetry_ok,
            "direct_score_1_431": direct_score_431,
            "matches_incremental_best_score": direct_matches_best,
            "nonzero_shift_count_of_862": nonzero_shift_count,
            "max_abs_total_autocorrelation": max_abs,
            "sum_squares_over_862_shifts": full_sumsq_862,
            "all_862_zero": nonzero_shift_count == 0,
        },
    }

    out_path = Path(args.result)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=2), encoding="utf-8")

    print("=" * 72)
    print("H3452 fixed-weight swap search, target (1,9,11,57)")
    print(f"seed={args.seed}  budget={args.budget}  stall={args.stall}  "
          f"kicks={args.kicks}")
    print(f"L row sum={sum(L)}; QNR count={len(qnr)}")
    print(f"initial flip indices (sizes 4,5,28):")
    for k, T in zip(FLIP_COUNTS, initial_flips):
        print(f"  size {k}: {sorted(T)}")
    print(f"initial score over shifts 1..431 = {initial_score}")
    print(f"best score over shifts 1..431    = {best_score}")
    print("best flip indices:")
    for k, T in zip(FLIP_COUNTS, best_flips):
        print(f"  size {k} ({len(T)}): {sorted(T)}")
    print(f"accepted moves={accepted}, best improvements={improvements}, "
          f"forced kicks={forced_kicks}, elapsed={elapsed:.3f}s")
    print("-" * 72)
    print("Independent verification over all 862 nonzero shifts")
    print(f"  row sums of best witness = {[sum(r) for r in best_rows]}")
    print(f"  t=0 total = {full_total[0]} (expected {4*N})")
    print(f"  symmetry C(t)=C(863-t) = {symmetry_ok}")
    print(f"  direct score shifts 1..431 = {direct_score_431} "
          f"(matches best: {direct_matches_best})")
    print(f"  nonzero shifts among 1..862 = {nonzero_shift_count}")
    print(f"  max |total autocorrelation| = {max_abs}")
    print(f"  sum of squares over all 862 shifts = {full_sumsq_862}")
    if nonzero_shift_count == 0:
        print("  WITNESS FOUND: all 862 nonzero periodic autocorrelations cancel.")
    else:
        print("  Not a witness: some nonzero periodic autocorrelation sums remain.")
        print("  Search failure is not an exclusion.")
    print(f"result JSON written to {out_path}")


if __name__ == "__main__":
    main()
