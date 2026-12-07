# CS 580 Option IV

This project implements hash join, a semijoin-reduced line join, sequential binary hash joins, and three evaluators for a triangle with a tail. The MySQL comparison uses the selective four-relation line query.

## Setup

Use Python 3.13.7. The MySQL experiment used MySQL Server 8.4.13, mysql-connector-python 26.10.0, and Docker 29.8.0. The Python algorithms, unit tests, and SQLite verifier use the standard library. Docker and the pinned connector are needed only for reproducing the MySQL experiment.

Run all commands below from `cs580_project/`, with the extracted official `data/` directory one level above it.

```sh
python3.13 --version
python3.13 -m venv .venv313
./.venv313/bin/python --version
# For MySQL reproduction
./.venv313/bin/python -m pip install -r requirements.txt
docker --version
```

Use the instructor-supplied archive. Each file contains two space-separated integers per row with no header. The local `schema.json` manifests record the attribute order, expected size, and SHA-256 for each relation. Retain these manifests alongside their corresponding inputs.

| Folder under `../data/` | Ordered schemas | Rows per file |
|---|---|---:|
| `problem1_hash_join/` | R1(A,B), R2(B,C) | 1,000 |
| `problem4_random_4line/` | Ri(Ai,Ai+1), i=1–4 | 1,000 |
| `problem5_selective_4line/` | Ri(Ai,Ai+1), i=1–4 | 5,000 |
| `problem7_triangle_tail/` | R1(A1,A2), R2(A2,A3), R3(A1,A3), then Ri(Ai−1,Ai), i=4–10 | 500 |

The input loader uses sets, and the saved official inputs were verified to contain no duplicate pairs. Outputs use the query attribute order and full sorted tuple dumps contain one tuple per line.

## Check the saved results

```sh
./.venv313/bin/python -m unittest -v
./.venv313/bin/python verify_official.py ../data --results results
```

The second command verifies the local input checksums, unique counts, and full saved outputs against independent SQLite natural joins. It prints the verification report. Use `--write-report` only when you intend to replace `verification.json` in the selected results directory. The original experiment is recorded in `results/`.

## Reproduce in a separate directory

```sh
./.venv313/bin/python run.py ../data --repeats 5 --out reruns/python
./.venv313/bin/python verify_official.py ../data --results reruns/python --write-report
```

The Python runner compares exact tuple sets, checks for duplicate output tuples, writes all final tuples, and records sequential intermediate sizes. Each of five wall-clock samples includes algorithm-specific index creation and output materialization. File loading, comparisons, sorting, and writes are outside the timer. There is no explicit warm-up. The selective baseline materializes over two million tuples at each of its first two joins, so allow sufficient memory.

For MySQL, use a disposable local server with a dedicated `cs580` database. The script drops and recreates tables R1 through R4 in that database. In an interactive shell, enter a temporary local password when prompted. Bash and zsh both support the commands below.

```sh
printf 'Temporary MySQL root password: '
IFS= read -rs MYSQL_PASSWORD
printf '\n'
export MYSQL_PASSWORD
MYSQL_ROOT_PASSWORD="$MYSQL_PASSWORD" docker run --name cs580-mysql-audit \
  --env MYSQL_ROOT_PASSWORD --env MYSQL_DATABASE=cs580 \
  --publish 127.0.0.1:3307:3306 --detach mysql:8.4.13
docker logs cs580-mysql-audit
# Once the final server is ready, run the experiment.
./.venv313/bin/python mysql_experiment.py ../data --repeats 5 --out reruns/mysql
unset MYSQL_PASSWORD
```

The script defaults to host `127.0.0.1`, port `3307`, and user `root`. Override them with `MYSQL_HOST`, `MYSQL_PORT`, and `MYSQL_USER` if using an existing disposable instance. It loads deduplicated inputs with no user-created indexes. MySQL samples include client execute and fetch, including transport, and exclude table setup, correctness checks, and the separate `EXPLAIN ANALYZE` run. Python and MySQL elapsed times therefore cover different work. The five-sample medians describe these instances and configurations. They cannot establish scaling exponents or a general ranking of optimizers.

See [REPORT.md](REPORT.md) for the draft findings and [FINAL_AUDIT.md](FINAL_AUDIT.md) for the checks and submission checklist. Keep the instructor PDF, dataset archive, extracted inputs, and dataset-derived full tuple dumps local unless distribution has been authorized.
