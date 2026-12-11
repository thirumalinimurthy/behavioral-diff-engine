# Behavioral Diff Engine
### Detecting Behavioural Changes Between Software Versions

Behavioral Diff Engine is a software testing prototype that compares two
versions of a Python program to identify changes in their observable
behaviour.

A code change can look harmless while changing the actual output of a
program. This project explores how differential testing, automated
input exploration, static analysis and dependency analysis can help
identify such changes.

## Problem

Traditional code review focuses heavily on what changed in the source.
However, a small modification can have consequences beyond the modified
function.

Behavioral Diff Engine investigates a complementary question:

**Does the new version behave differently from the old version, and
which parts of the program could be affected?**

## Key Features

- **Source analysis:** Extracts Python function definitions and
  information about their structure using Tree-sitter.
- **Change detection:** Identifies added, removed and modified functions.
- **Dependency analysis:** Builds an approximate function call graph.
- **Impact analysis:** Uses dependency relationships to explore the
  potential blast radius of a change.
- **Differential testing:** Executes old and new implementations with
  the same inputs and compares their results.
- **Automated input exploration:** Uses Hypothesis to explore inputs
  and discover behavioural counterexamples for supported functions.
- **Scenario testing:** Includes predefined experiments involving
  discount calculations, shipping thresholds, rounding and score
  boundaries.
- **API:** Provides a FastAPI interface for scenario operations.
- **Interactive frontend:** Uses React and Framer Motion for the
  visual experience.

## Example Experiments

| Scenario | Behaviour being investigated |
|---|---|
| Discount anomaly | Discount rate changes from 10% to 20% |
| Shipping threshold | Free-shipping threshold changes from 500 to 1000 |
| Rounding anomaly | Precision changes from 2 decimal places to 0 |
| Boundary anomaly | Scores are capped at 100 in the new version |

The engine compares both implementations using equivalent inputs and
records whether their observable results differ.

## Technology Stack

| Component | Technology |
|---|---|
| Core language | Python |
| Syntax analysis | Tree-sitter |
| Differential testing | Custom Python implementation |
| Automated input exploration | Hypothesis |
| Backend API | FastAPI |
| Frontend | React |
| Build tool | Vite |
| UI animation | Framer Motion |
| Testing | pytest |

## Architecture

```mermaid
flowchart TD
    A["Old Python Version"] --> C["Source Analysis"]
    B["New Python Version"] --> C
    C --> D["Function Change Detection"]
    D --> E["Dependency / Call Graph"]
    E --> F["Impact Analysis"]
    D --> G["Differential Testing"]
    G --> H["Automated Input Exploration"]
    F --> I["Analysis Results"]
    H --> I
    I --> J["FastAPI"]
    J --> K["React Interface"]
    K --> L["Behaviour Comparison"]
```

See [Architecture Documentation](docs/ARCHITECTURE.md) for more details.

## Installation

### Requirements

- Python 3.12 or a compatible newer version
- Node.js and npm

### 1. Clone the repository

```bash
git clone https://github.com/thirumalinimurthy/behavioral-diff-engine.git
cd behavioral-diff-engine
```

### 2. Set up Python

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install fastapi uvicorn tree-sitter tree-sitter-python hypothesis pytest rich
```

### 3. Run backend tests

```bash
PYTHONPATH=src pytest -v
```

### 4. Start the backend

```bash
PYTHONPATH=src uvicorn behavioral_diff.api:app --reload
```

The API documentation is available at:

http://127.0.0.1:8000/docs

### 5. Start the frontend

Open another terminal:

```bash
cd behavioral-diff-engine/frontend
npm install
npm run dev
```

Open the local Vite URL shown in the terminal, usually:

http://localhost:5173

## Testing

The initial backend test suite contains five tests covering:

- Function extraction
- Call graph construction
- Blast-radius analysis
- Differential execution
- Integrated analysis

Run the tests with:

```bash
PYTHONPATH=src pytest -v
```

## Current Limitations

This is a research-oriented prototype, not a production-grade
verification platform.

- Call graph resolution is approximate and does not fully resolve
  dynamic dispatch or complex import relationships.
- Automated input exploration currently supports a limited set of
  function signatures and input types.
- A behavioural difference does not automatically mean a defect;
  intended changes must be distinguished from regressions.
- Arbitrary untrusted code should not be executed without a properly
  isolated sandbox and resource restrictions.
- Static analysis cannot guarantee that every affected dependency
  has been discovered.

## Future Development

- Broader support for complex Python data types and function signatures.
- More advanced dependency and data-flow analysis.
- Regression classification and severity assessment.
- Isolated execution for user-provided programs.
- More extensive test generation and coverage measurement.
- Exportable evidence reports and experiment histories.

## Project Status

**Version:** 1.0 prototype

The project combines source analysis, differential execution,
dependency exploration and an interactive interface into one
experimental software testing workflow.

## Author

Developed as an independent Computer Science portfolio project.

GitHub: https://github.com/thirumalinimurthy
