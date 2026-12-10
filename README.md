# Behavioral Diff Engine

**A Python-based tool for detecting behavioral changes between two versions of code.**

## The Problem

Traditional Git diffs show developers what lines of code changed. However, they don't directly explain how those changes affect program behavior or which dependent functions may be affected.

The Behavioral Diff Engine explores this problem through static analysis and differential testing.

## Core Features

- **Python Function Parsing:** Extracts function definitions using Tree-sitter.
- **Call Graph Analysis:** Identifies relationships between functions.
- **Blast Radius Detection:** Finds direct and indirect callers affected by a changed function.
- **Differential Testing:** Executes old and new implementations against identical inputs.
- **Property-Based Exploration:** Uses Hypothesis to search for inputs that expose behavioral differences.
- **JSON Reporting:** Produces structured analysis reports.

## Architecture

1. Parse the old and new Python versions.
2. Identify added, deleted, and modified functions.
3. Construct a function dependency graph.
4. Calculate the potential blast radius of modified functions.
5. Execute both versions with identical test inputs.
6. Explore additional inputs using Hypothesis.
7. Generate a structured JSON report.

## Technology Stack

- Python
- Tree-sitter
- Hypothesis
- pytest
- JSON

## Project Structure

```text
behavioral-diff-engine/
├── src/
│   └── behavioral_diff/
│       ├── parser.py
│       ├── call_graph.py
│       ├── differential.py
│       ├── input_generator.py
│       ├── analyzer.py
│       └── reporter.py
├── tests/
│   └── test_engine.py
├── examples/
│   ├── old_version.py
│   └── new_version.py
├── reports/
├── README.md
└── requirements.txt
```

## Setup

Clone the repository and enter its directory.

```bash
git clone YOUR_REPOSITORY_URL
cd behavioral-diff-engine
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the Engine

```bash
PYTHONPATH=src python -m behavioral_diff.analyzer
```

The generated report is saved at:

```text
reports/behavioral_report.json
```

## Run Tests

```bash
PYTHONPATH=src pytest -v
```

## Current Limitations

This is an experimental prototype.

- Call graph resolution currently relies on approximate function-name matching.
- Dynamic analysis currently supports a limited set of function signatures.
- Hypothesis exploration currently targets integer inputs.
- Behavioral differences do not automatically imply bugs; intended behavior must be established separately.
- Execution is not sandboxed. Only trusted example code should be analyzed.

## Future Development

- More accurate dependency resolution.
- Support for additional function signatures and data types.
- Isolated execution with resource limits.
- Pull request integration.
- Evidence-based AI-assisted explanation of behavioral differences.

## Project Status

**Working prototype:** Core parsing, dependency analysis, differential testing, counterexample exploration, JSON reporting, and automated tests are implemented.

Built as an exploration of program analysis, software reliability, and automated testing.