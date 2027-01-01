#!/usr/bin/env python3
"""Measure the 600-frame scene in rotating interleaved rounds; run under the agent build lock.

Raw output is emitted unchanged (one labelled invocation per mode). Divide each invocation's
median by 600 to obtain microseconds/frame, then pair each ledger median with the loop median
from the same scale and round. Use 1e6/60 microseconds as denominator for the budget.
"""
import argparse
import subprocess

MODES = ("loop", "ledger", "reuse")
SCALES = (4096, 16384)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rounds", type=int, default=3)
    parser.add_argument("--samples", type=int, default=5)
    options = parser.parse_args()
    if options.rounds < 1 or options.samples < 1:
        parser.error("rounds and samples must be positive")
    for round_index in range(options.rounds):
        modes = MODES[round_index % 3:] + MODES[:round_index % 3]
        scales = SCALES if round_index % 2 == 0 else SCALES[::-1]
        for scale in scales:
            for mode in modes:
                name = f"bench_{mode}_{scale}"
                print(f"ROUND {round_index + 1} SCALE {scale} MODE {mode}", flush=True)
                subprocess.run(
                    ["blood", "bench", "crates/scene/ledger_bench.blood",
                     "-k", name, "--samples", str(options.samples)],
                    check=True,
                )


if __name__ == "__main__":
    main()
