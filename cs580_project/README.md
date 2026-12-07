# CS 580 – Query Processing in Database Systems

## Final Project – Option IV

This project implements and experimentally evaluates join algorithms for acyclic and cyclic database queries using the instructor-provided datasets.

**Team Members**
- Sumukh Govinda
- Namith Chandrashekar

## Implemented Algorithms

- Hash Join
- Yannakakis-style Line Join
- Sequential Binary Hash Join
- GenericJoin
- Generalized Hypertree Width (GHW) based Join
- Fractional Hypertree Width (FHW) based Join

The project also includes a MySQL implementation of the selective four-relation line query for performance comparison.

## Experimental Environment

| Component | Specification |
|---|---|
| Processor | Apple M4 Pro |
| Memory | 24 GiB |
| Operating System | macOS 27.2.1 |
| Python | 3.13.7 |
| MySQL Server | 8.4.13 |
| MySQL Connector/Python | 26.10.0 |
| Docker | 29.8.0 |
| Benchmark repetitions | 5 |
| Reported runtime | Median |

## Repository Structure

```
cs580_project/
├── README.md
├── joins.py
├── run.py
├── mysql_experiment.py
├── verify_official.py
├── test_joins.py
├── requirements.txt
└── results/
    ├── metrics.json
    ├── mysql_metrics.json
    └── mysql_plan.txt
```

## Dataset Setup

The experiments use the instructor-supplied datasets. Extract the provided archive and place the `data/` directory alongside `cs580_project/`.

```
cs580-final-project/
├── cs580_project/
└── data/
    ├── problem1_hash_join/
    ├── problem4_random_4line/
    ├── problem5_selective_4line/
    └── problem7_triangle_tail/
```

| Dataset | Relations | Tuples per Relation |
|---|---:|---:|
| Problem 1 – Hash Join | 2 | 1,000 |
| Problem 4 – Random Line Join | 4 | 1,000 |
| Problem 5 – Selective Line Join | 4 | 5,000 |
| Problem 7 – Triangle-Tail Join | 10 | 500 |

Each relation file contains two space-separated integers per line without a header. Retain the original `schema.json` manifests, which specify attribute orders, relation cardinalities and SHA-256 checksums.

The implementation follows set semantics. All official input relations were verified to contain no duplicate tuples.

## Setup

Run the following commands from the `cs580_project/` directory:

```sh
python3.13 -m venv .venv313
source .venv313/bin/activate
python --version
```

The Python algorithms, unit tests and SQLite verification use the Python standard library.

For the MySQL experiment, install the required connector:

```sh
python -m pip install -r requirements.txt
```

## Correctness Tests

```sh
python -m unittest -v
```

The tests cover hash joins, line joins, selective queries and triangle-tail queries.

## Reproduce Python Experiments

```sh
python run.py ../data --repeats 5 --out reruns/python
```

The runner executes the required algorithms, compares exact output tuple sets, records execution times and intermediate result cardinalities, and generates complete output files.

To independently verify the generated outputs using SQLite:

```sh
python verify_official.py ../data \
  --results reruns/python --write-report
```

The verifier checks dataset integrity, unique tuple counts and exact equality between the generated results and independent SQL natural joins.

The full output tuple files are generated locally and are not included in the public repository.

## Reproduce MySQL Experiment

Use a disposable MySQL instance with a dedicated `cs580` database. Ensure Docker is running and local port 3307 is available.

Enter a temporary local password when prompted:

```sh
printf 'Temporary MySQL root password: '
IFS= read -rs MYSQL_PASSWORD
printf '\n'
export MYSQL_PASSWORD

MYSQL_ROOT_PASSWORD="$MYSQL_PASSWORD" docker run \
  --name cs580-mysql-audit \
  --env MYSQL_ROOT_PASSWORD \
  --env MYSQL_DATABASE=cs580 \
  --publish 127.0.0.1:3307:3306 \
  --detach mysql:8.4.13
```

Check the server startup logs:

```sh
docker logs cs580-mysql-audit
```

Once the MySQL server is ready, execute:

```sh
python mysql_experiment.py ../data \
  --repeats 5 --out reruns/mysql
```

The script loads the selective dataset, executes the four-relation query, verifies exact output equality and records the execution plan using `EXPLAIN ANALYZE`.

The script defaults to host `127.0.0.1`, port `3307`, user `root` and database `cs580`. It drops and recreates tables R1 through R4, so it should only be used with a dedicated experimental database.

After completing the experiment:

```sh
unset MYSQL_PASSWORD
docker stop cs580-mysql-audit
```

## Experimental Results

All runtimes below are medians of five executions.

| Problem | Algorithm | Output Tuples | Runtime (ms) |
|---|---|---:|---:|
| 1 | Hash Join | 120,400 | 3.772 |
| 4 | Yannakakis | 193 | 0.315 |
| 4 | Sequential | 193 | 0.326 |
| 5 | Yannakakis | 500 | 0.986 |
| 5 | Sequential | 500 | 388.369 |
| 6 | MySQL | 500 | 360.769 |
| 7 | GenericJoin | 36 | 1164.627 |
| 7 | GHW | 36 | 2.931 |
| 7 | FHW | 36 | 0.715 |

All applicable algorithms returned identical output tuples. The Python results were independently verified using SQLite, and the MySQL experiment confirmed exact equality with the Python implementation.

## Time Complexity

Let N denote the maximum input relation cardinality and OUT denote the final output cardinality.

| Algorithm | Time Complexity |
|---|---|
| Hash Join | O(N + OUT) |
| Yannakakis | O(N + OUT) |
| Sequential Binary Join | Depends on intermediate result sizes |
| GenericJoin | O(N⁵) |
| GHW-based Join | O(N² + OUT) |
| FHW-based Join | O(N¹·⁵ + OUT) |

These bounds assume fixed query size and expected constant-time hash operations. The GenericJoin, GHW and FHW bounds refer specifically to the triangle-tail query evaluated in Problem 7.

## Main Observations

- Yannakakis and sequential joins performed similarly on the random dataset, where intermediate results remained small.
- On the selective dataset, Yannakakis avoided generating over two million intermediate tuples at each of the first two sequential joins.
- MySQL's execution plan used three binary hash joins, resulting in behavior closer to the sequential implementation.
- FHW achieved the lowest measured runtime among the three triangle-tail query evaluators by combining worst-case optimal triangle evaluation with semijoin reduction.

## Timing Methodology and Limitations

Python execution times include algorithm-specific index construction and output materialization. Dataset loading, output comparison, sorting and file writes are excluded. No explicit warm-up was performed.

MySQL execution times include client-side query execution and result retrieval but exclude database setup, correctness verification and the separate `EXPLAIN ANALYZE` execution. No user-created indexes were used.

The measurements are specific to the supplied datasets, implementations and experimental environment. They do not establish asymptotic scaling rates or a general performance ranking of database optimizers.

## Experimental Evidence

The original experimental measurements and MySQL execution plan are available in:

- [Python benchmark results](results/metrics.json)
- [MySQL benchmark results](results/mysql_metrics.json)
- [MySQL execution plan](results/mysql_plan.txt)

The instructor-provided datasets and complete output tuple files are retained locally and can be regenerated using the commands above.
