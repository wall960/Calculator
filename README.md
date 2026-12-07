# Calculator Lab Project

## Description

This project is a Python-based calculator developed as part of the SCCM4910 DevOps coursework.

The original calculator supports interactive arithmetic operations. The coursework extends it with CSV batch processing, input validation, automated testing and continuous integration.

The batch-processing functionality supports normal and mixed CSV files. Invalid calculations are reported without preventing subsequent valid records from being processed.

## Acceptance Criteria

- The calculator must accept two numerical inputs.
- The calculator must support addition (+), subtraction (-), multiplication (*) and division (/).
- The calculator must correctly calculate the results of supported operations.
- The calculator must handle invalid input appropriately.
- The batch calculator must process CSV files containing multiple calculations.
- Invalid batch records must be handled without stopping subsequent calculations.
- The automated test suite must pass successfully.
- GitHub Actions must independently run the automated tests.
- Preserve the original interactive calculator and its importable arithmetic functions

## Acknowledgements

- Original test files and supporting resources supplied by the university.
- Supplied batch-processing runner, CSV data and expected output examples.

## Requirements

- Python 3.
- Git, for version control and pre-commit hooks.
- pytest, for running the automated test suite.
- Podman 4.9.3, for local container execution.

Install the development dependencies using:

python3 -m pip install -r requirements-dev.txt

Check the pytest installation with:

python3 -m pytest --version


## Running the Calculator

To launch the interactive calculator, run:

./run.sh

Alternatively, run the Python file directly:

python3 calculator.py

The calculator supports the following operations:

- Addition (+)
- Subtraction (-)
- Multiplication (*)
- Division (/)

Stop the calculator interface using Ctrl + C.

## Running the Tests

The project contains two test-checking scripts.

### Original coursework quality gate

The original quality gate can be executed using:

./check.sh


This runs pytest and displays a QUALITY GATE PASSED message when all tests succeed.

### Common test check script

The extended coursework introduces a common test script:

./scripts/check.sh

This executes the automated test suite using pytest.

The common script is used by local development, the Git pre-commit hook and GitHub Actions, ensuring that the same test command is used across these environments.

The current test suite contains 28 tests covering the original calculator functionality and the extended batch calculator functionality.

## Git Pre-commit Hook

This project includes a Git pre-commit hook that automatically runs the test suite before a commit is created.

The hook is stored in .githooks/pre-commit and executes the common test script at ./scripts/check.sh.

If the tests pass, Git allows the commit to proceed. If any tests fail, the hook returns a non-zero exit status and Git prevents the commit from being created.

### Installation

After cloning the repository, ensure Python is installed and install the development dependencies:

python3 -m pip install -r requirements-dev.txt

Configure Git to use the version-controlled hooks directory:

git config core.hooksPath .githooks
chmod +x .githooks/pre-commit


This configuration must be performed separately for each local clone. The hook is already stored with executable permissions in the repository.

### Running the checks manually

The common test script can also be executed manually:
./scripts/check.sh

### Hook limitations

The pre-commit hook is a local quality check. It is not automatically activated when cloning the repository and can be bypassed by a user.

GitHub Actions independently runs the test script as part of the CI workflow, providing an additional quality gate through the configured push and pull-request events.

### Running Batch Calculations

The input CSV uses the header operation,a,b. batch_runner.py reads the calculations and writes a results CSV. The output CSV contains four columns: row,status,result,error_code . An invalid calculation does not prevent subsequent records from being processed. Records continue to be processed instead of terminating the entire batch.

Commands:

python3 batch_runner.py data/normal.csv data/normal-results.csv
python3 batch_runner.py data/mixed.csv data/mixed-results.csv

Generated results are written into the data/ directory and mixed batch reports to standard error while continuing to process later records. The batch runner returns exit status 0 for a completed batch even if individual records have errors.

Results observed:
normal.csv: 6 Records, 6 succeeded, 0 failed.
mixed.csv: 8 records, 4 succeeded, 4 failed.

Errors observed:
DIVISION_BY_ZERO
UNKNOWN_OPERATION
INVALID_NUMBER

## Containerisation

### Environment

Container engine: Podman 4.9.3
Operating system: Linux Ubuntu
Base image and version used by Dockerfile: python:3.11-slim
Image tag: batch-calculator:1.0
Python used in Linux: 3.12.3

Local container builds and runs were performed using Podman.

### Building the image

The command
podman build -t batch-calculator:1.0 .
reads the Dockerfile and creates a reusable image containing the batch calculator and its Python runtime.

### Running the containers

Normal batch
podman run --rm -v "$PWD/data:/data" batch-calculator:1.0 /data/normal.csv /data/normal-results.csv

Mixed batch
podman run --rm -v "$PWD/data:/data" batch-calculator:1.0 /data/mixed.csv /data/mixed-results.csv

--rm removes the container after execution. -v "$PWD/data:/data" mounts the host's data directory inside the container at /data. batch-calculator:1.0 identifies the image being run. The final arguments specify the input and output CSV paths inside the container.
The volume mount means the output files remain accessible in your host data/ directory after the container exits.

An image is the packaged, reusable template containing the application and its runtime environment. A container is an instance created from that image, in which the application executes. batch-calculator:1.0 is the image. Each podman run command creates a container from it.

FROM: Selects the Python base image.
WORKDIR: Sets the application's working directory inside the image.
COPY: Copies the required Python files into the image.
ENTRYPOINT: Defines the batch runner executed when a container starts.

Python base image: python:3.11-slim.

## Continuous Integration

GitHub Actions is used to automate the testing process.

The CI workflow:

- Checks out the repository.
- Sets up Python.
- Installs the development dependencies.
- Executes ./scripts/check.sh.
- Fails the workflow if the tests do not pass.

GitHub Actions automatically runs when changes are pushed to the configured branches or when a pull request is opened. The workflow supports push events to main and calculator-extension, and pull request events. This provides automated checks on proposed and committed changes.

### Job 1 - tests:
Checkout: retrieves the repository source
Python setup: Installs python 3.11 on the runner
Dependencies: installs packages from requirements-dev.txt
Test execution: Runs ./scripts/check.sh
The script runs the automated test suite and returns a non-zero exit status if tests fail. This job acts as a gate for the next job. If ./scripts/check.sh fails, the tests job fails. Because container-smoke depends on tests, GitHub Actions skips the container job. If Docker cannot build the image, the container job fails. If the smoke test detects incorrect output, it raises an assertion error and fails the job.

### Job 2 - container-smoke:
The job has 
needs: tests
, meaning it only runs after the test job succeeds. GitHub Actions builds the container image from the checked-out repository. The image receives the explicit tag batch-calculator:ci. The smoke-test script runs a small batch using that image. Commands used are:
docker build -t batch-calculator:ci .
python smoke-test/smoke_check.py

### How the smoke test validates the output:

Locally tested command:
CONTAINER_ENGINE=podman python3 smoke-test/smoke_check.py

smoke-test/input.csv: contains 4 known calculations
smoke-test/expected.csv: contains the expected results
smoke-test/smoke_check.py: executes the container and compares its output. 
The script checks
- csv headers
- num of output rows
- row numbers
- calculation statuses
- error codes
- numerical results
subprocess.run(..., check=True) detects container execution failures. Assertion errors detect incorrect output. Either failure produces a non-zero script exit status, causing GitHub Actions to mark the job as failed.

## Release notes

### Calculator extension

- Added CSV batch calculation support.
- Implemented addition, subtraction, multiplication and division through the batch-processing function.
- Added input validation and handling for unsupported operations, invalid numbers and division by zero.
- Preserved the original interactive calculator.

### Testing and automation

- Expanded the automated pytest suite to 28 tests.
- Added a common test script at scripts/check.sh.
- Added a Git pre-commit hook to prevent commits when tests fail.

### Containerisation

- Added a Dockerfile using python:3.11-slim.
- Added .dockerignore.
- Enabled normal and mixed CSV batches to run inside containers.
- Documented local Podman execution.

### Continuous integration

- Configured GitHub Actions to run automated testing on pushes and pull requests
- Added a container build and automated smoke-test job.
- Added comparison against expected CSV results to detect incorrect calculations.

## AI declaration

ChatGPT was used to explain DevOps concepts, assist with understanding errors and provide documentation guidance.

I independently implemented the assessed code, tests, scripts, Docker configuration and CI workflow.

I verified suggestions by executing commands, running tests, inspecting outputs and checking the GitHub Actions results.