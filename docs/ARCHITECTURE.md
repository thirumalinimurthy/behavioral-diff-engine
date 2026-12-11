# System Architecture

## 1. Overview

Behavioral Diff Engine analyses two versions of a Python program and
investigates whether their observable behaviour changes.

The workflow combines source-level analysis with execution-based
comparison.

## 2. Analysis Pipeline

### Source parsing
Tree-sitter parses Python source code and extracts function-level
information.

### Change detection
The engine compares function definitions across versions to identify
modified, added and deleted functions.

### Dependency analysis
The call graph represents approximate relationships between functions.
Reverse traversal helps identify functions that may depend on a changed
function.

### Differential execution
The same input is supplied to the old and new implementations.
Their outputs and execution statuses are compared.

### Automated input exploration
Hypothesis explores supported input spaces to find examples where
the two implementations behave differently.

### Results
The analysis results can be exposed through the API and presented
through the React interface.

## 3. Application Layers

| Layer | Responsibility |
|---|---|
| Parser | Extract source-level function information |
| Call graph | Represent approximate function dependencies |
| Analyzer | Coordinate source comparison and analysis |
| Differential tester | Compare execution results |
| Input generator | Explore supported inputs |
| Reporter | Produce structured analysis reports |
| Scenario runner | Execute predefined behavioural experiments |
| FastAPI | Expose backend operations |
| React | Present the interactive user interface |

## 4. Design Considerations

The project combines static and dynamic analysis.

Static analysis examines source structure without relying solely
on a particular test input.

Dynamic analysis executes implementations with matching inputs
to observe actual output differences.

Neither technique alone establishes complete program correctness.
Combining them provides complementary evidence about potential
behavioural changes.

## 5. Safety Boundary

The current prototype uses predefined trusted scenarios.
Executing arbitrary user-submitted programs requires a separate
sandbox with strict filesystem, network, execution-time and resource
restrictions.
