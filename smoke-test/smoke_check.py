import csv
import subprocess
import os
from pathlib import Path

engine = os.environ.get("CONTAINER_ENGINE", "docker")
smoke_dir = Path(__file__).resolve().parent

expected_file = smoke_dir / "expected.csv"
actual_file = smoke_dir / "actual.csv"

container_image = os.environ.get("CONTAINER_IMAGE", "batch-calculator:ci")

command = [engine, "run", "--rm", "-v", f"{smoke_dir}:/data", container_image, "/data/input.csv", "/data/actual.csv"]

#Execute container command
subprocess.run(command, check=True)

# Read expected and actual CSV files
with open(expected_file, newline="") as file:
    expected_reader = csv.DictReader(file)
    expected_headers = expected_reader.fieldnames
    expected_rows = list(expected_reader)

with open(actual_file, newline="") as file:
    actual_reader = csv.DictReader(file)
    actual_headers = actual_reader.fieldnames
    actual_rows = list(actual_reader)

required_headers = ["row", "status", "result", "error_code"]

if expected_headers != required_headers:
    raise AssertionError("Expected CSV has incorrect headers")

# Check that the container produced the correct number of records
if len(actual_rows) != len(expected_rows):
    raise AssertionError(f"Expected {len(expected_rows)} rows, got {len(actual_rows)}")

if actual_headers != expected_headers:
    raise AssertionError("CSV headers do not match")

for expected, actual in zip(expected_rows, actual_rows):
    for field in ("row", "status", "error_code"):
        if expected[field] != actual[field]:
            raise AssertionError(f"Mismatch in {field}: expected {expected[field]}, got {actual[field]}")
    expected_result = float(expected["result"])
    actual_result = float(actual["result"])

    if expected_result != actual_result:
        raise AssertionError(
            f"Incorrect result in row {expected['row']}: "
            f"expected {expected_result}, got {actual_result}"
        )
print("Container smoke test passed.")