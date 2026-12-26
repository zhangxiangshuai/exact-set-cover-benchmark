# Exact Set Cover Benchmark (Python)

Entry for the make.fun bounty: https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918

## What it does
`main.py` solves exact set cover instances: given a universe and a family of subsets, it outputs the minimum number of subsets needed to cover the universe, or `-1` when no cover exists. One answer per instance, in input order.

The solver is an exact branch-and-bound search with dominating-set pruning, a packing lower bound, and minimum-branching-element selection, tuned for speed under the bounty's per-test time limit.

## Usage
On make.fun graders it reads the test file from `/input/<id>.in` and writes answers to `/output/<id>.out`. For a local check, place an input file in `/input/` and run:

```bash
python3 main.py
```

Verified against the bounty samples and 60 random instances compared with brute-force enumeration.

## License
MIT (see LICENSE).
