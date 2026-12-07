# Coursework evidence

Use these headings to organise your own results and explanations. Replace
bracketed prompts and remove unused prompts. Supplied headings are permitted
reuse; the evidence and explanation must be your own. Refer to short saved
logs rather than pasting entire CI logs.

Staff will not open your private GitHub repository. Save PR pages and CI
runs as PDFs or screenshots, with short log excerpts, in `evidence/` and
give their paths below alongside the URLs.

Complete and commit this file with your other documentation before the final
release checks. Record the final release hash, CI run and fresh-checkout outcome
in the separately submitted `SUBMISSION.txt`, outside the repository, and
submit the final CI run as a separate PDF or screenshot.

## 1. Starting point and Git review

- Starting commit: 588fb96ed012ecb5a1525c9da39634efbce4b0ff
- Reused lab files, tests and examples: My original calculator.py and test_calculator.py are my own work. The coursework supplied files reused are batch_calculator.py, batch_runner.py, the CSV data and expected output examples, the supplied evidence and submission templates.
- Feature branch and PR: calculator-extension[add the pull request URL and saved PDF screenshot in evidence]
- Self-review: I checked that the original calculator was preserved, and the new batch processing implementation was added. I also checked that the initial test and CI workflow were included and the supplied runner and CSV fixtures were present.  I also modified .github/workflows/ci.yml so pushes to calculator-extension also trigger the workflow.

## 2. Test failure, diagnosis and fix

Plan this before fixing the chosen missing requirement or defect. An initially
missing feature is acceptable; retain the test in the final suite.

- Requirement and retained test: R5, test_batch_calculator.py function test_batch_addition
- Expected result and actual failure: The test calls process_calculation("add", "4", "6") and expects ("OK", 10, ""). Instead, the function raised NotImplementedError because its implementation had not yet been completed.
- Before/fix commits: Before commit: ee7bd111c3e69e87caf4ce680396edf1181df30f. Fix commit: 55bbee406ee8421f0297dc28cf8a08a3a60912ea
- Failing/passing local runs: Failing command: python3 -m pytest -v. Output saved in evidence/local-before.txt. Passing run: Passing local run: python3 -m pytest -v Result: 7 passed, 0 failed Output saved in evidence/local-after.txt. Command: python3 -m pytest -v. Result: 28 passed, 0 failed. Evidence: evidence/local-r5.txt
- Failing/passing CI runs: Failing CI run: https://github.com/wall960/Calculator/actions/runs/45159746037/job/137641760977. Matching commit: ee7bd111c3e69e87caf4ce680396edf1181df30f. Saved files: evidence/ci-before.pdf and evidence/ci-before.txt. Passing CI run: https://github.com/wall960/Calculator/actions/runs/45224311498/job/137866588689. Matching commit: 55bbee406ee8421f0297dc28cf8a08a3a60912ea. Saved files: evidence/ci-after.pdf and evidence/ci-after.txt.
- CI diagnosis: The workflow was triggered by a push to the calculator-extension branch. It used an ubuntu-latest runner and executed the tests job. The Run the tests step failed because test_batch_addition() called the unfinished process_calculation() function, which raised NotImplementedError. The six existing calculator tests passed, while the new batch addition test failed. Pytest returned exit code 1, causing the GitHub Actions job to fail.
- Cause and implementation fix: The initial cause was that process_calculation() contained a NotImplementedError placeholder instead of an implementation. I use operation validation by removing surrounding whitespace and checking whether the operation is one of the four supported operations. I also strip whitespace from both operands and convert them into floating point values using float(), and invalid conversions would return INVALID_NUMBER. I use math.isfinite() to reject non finite values, I check the permitted range of -1000 to 1000 was in place for both operands, and that neither operand has more than three decimal places. The second operand is checked if it is zero when the selected operation is division. I then call the corresponding original calculator function add() subtract() multiply() divide(). Finally i return the result in the form ("OK", result, "") for successful calculations. The error priority order is such that unknown operations are checked first, invalid numbers are checked second and division by zero is checked last. The error return format is ("ERROR", "", error_code)



## 3. Repeatable checks and local hook

- Common check script: scripts/check.sh. Local invocation: ./scripts/check.sh. CI invocation: ./scripts/check.sh. Local result: 28 tests passed, exit status 0. CI result: Successful Github Actions run. URL: https://github.com/wall960/Calculator/actions/runs/45234875783/job/137903809509. Saved files: evidence/ci-check_script.pdf, evidence/check-script-permissions.txt, evidence/local-check-script.txt and evidence/ci-check_script.txt.
- Prerequisites and hook installation: python3 -m pip install -r requirements-dev.txt. git config core.hooksPath .githooks. The first command installs the relevant python development dependencies, including pytest. The second tells Git to use the version controlled .githooks directory. .githooks/pre-commit is executable and invokes ./scripts/check.sh.
- Blocked commit attempt: Base commit: ad987cd. Temporary test: test_precommit_demo.py. Test function: test_precommit_blocks_commit. Passings tests: 28. Failing tests: 1. Commit result: Rejected. Saved evidence: evidence/precommit-blocked.txt. Git's HEAD remained at ad987cd after the failed attempt. test_precommit_demo.py remained staged after the failed commit.
- Permitted commit after the fix: Temporary failing test: Removed. Test suite: 28 passed, 0 failed. Commit message: Add version-controlled pre-commit hook. Short commit hash: 6b933bf. Saved evidence: evidence/precommit-allowed.txt. Git executed the hook, the tests passed, and the commit was permitted.
- Hook limitations and independent CI checks: It is a local installation, meaning the hook isnt automatically activated by cloning. Each developer must configure core.hooksPath. Hooks can also be bypassed as Git allows a user to use git -c core.hooksPath=/dev/null commit. Github actions independently runs the test script when the configured push or pull requests occur. Therefore, even if a developer doesnt install or bypasses the local hook, the CI workflow still provides a separate quality gate.

The hook may use the same failure case as section 2 or another case. A blocked
commit attempt has no new commit hash; identify its base commit and changes.

## 4. Native and container batch runs

- Native normal/mixed runs: Both batches were executed from the repository root on macOS using Python 3.15.2. The normal command was python3 batch_runner.py data/normal.csv data/normal-results.csv, which processed 6 records: 6 succeeded, 0 failed. The mixed command was python3 batch_runner.py data/mixed.csv data/mixed-results.csv, which processed 8 records: 4 succeeded, 4 failed. The mixed batch reported DIVISION_BY_ZERO on row 2, UNKNOWN_OPERATION on row 4 and INVALID_NUMBER on rows 5 and 8. The runner completed processing both batches. Saved evidence: evidence/r10-native-normal.txt and evidence/r10-native-mixed.txt.

- Container build/run commands and image tag: The image was built on the Linux VM using podman build -t batch-calculator:1.0 .. The normal container command was podman run --rm -v "$PWD/data:/data" batch-calculator:1.0 /data/normal.csv /data/normal-results.csv. The mixed container command used /data/mixed.csv and /data/mixed-results.csv as its input and output paths. The image built successfully, and both container runs produced the expected summaries. Saved evidence: evidence/r10-container-build.txt, evidence/r10-container-normal.txt and evidence/r10-container-mixed.txt.

- Input/output transfer: The Podman volume mount -v "$PWD/data:/data" makes the host's data/ directory accessible inside the container at /data. The container reads the input CSV from this mounted directory and writes the generated output CSV back into the same directory. This allows the output files to remain accessible on the host after the container exits.

- Mixed-run interpretation: Both native and container mixed runs processed all 8 records, with 4 successful calculations and 4 calculation errors. The errors were division by zero on row 2, an unknown operation on row 4, and invalid numbers on rows 5 and 8. Processing continued after individual errors, allowing the remaining records to be processed. The batch runner completed the mixed batch despite the four record-level errors. These errors are represented in the output CSV rather than treating the completed batch as a failed execution.

- Python version and container environment: Native execution used Python 3.15.2 on macOS. Container building and execution used Podman 4.9.3 on the Linux VM. The Dockerfile uses the python:3.11-slim base image, so the container runs Python 3.11.

## 5. Container checks in CI during development

- Checked-out source commit and CI run: Commit: f91c399deeb622b899fc49661f77aceaf10452f7. GitHub Actions run: https://github.com/wall960/Calculator/actions/runs/47081249650. Both the tests and container-smoke jobs completed successfully. Saved evidence: evidence/ci-r11-container-smoke.pdf and evidence/ci-r11-container-smoke.txt.

- Test gate, image build and smoke-test outcomes: The container-smoke job depends on the tests job through needs: tests. This ensures the container job only runs after the test suite succeeds. CI builds the image from the checked-out source using the explicit tag batch-calculator:ci, then executes the smoke-test script against that image. Both CI jobs passed.

- Smoke fixture and expected-output check: The smoke test uses smoke-test/input.csv as its input and compares the generated output against smoke-test/expected.csv. The script checks the CSV headers, number of rows, row numbers, statuses, error codes and numerical results. The generated output is written to smoke-test/actual.csv.

- Failure handling: If the tests job fails, GitHub Actions skips the dependent container-smoke job, preventing the image build from running. The smoke-test script also uses subprocess.run(..., check=True) to detect a failed container execution. Since the supplied batch runner can return exit status zero even when individual records fail, the script independently compares the generated CSV against the expected output. A mismatch raises an assertion error and causes the smoke-test step to fail. I also tested this locally using Podman by deliberately changing an expected result from 20 to 999. The smoke check detected the incorrect result and failed, demonstrating that incorrect container output is caught.

## 6. Reproduction notes

- Checkout tested during development: Fresh clone of the calculator-extension branch at commit 08780385312be712539dea3662851ccce0699188. The repository was cloned independently on macOS and the university Linux virtual machine.

- Documented setup and commands tried: Followed the README setup instructions. On macOS, installed the development dependencies using python3 -m pip install -r requirements-dev.txt, ran ./scripts/check.sh, executed the normal and mixed native batch commands, and configured the local Git hook using git config core.hooksPath .githooks. On the Linux VM, built the container using podman build -t batch-calculator:1.0 . and executed both documented container batch commands using the mounted data/ directory.

- Outcome and any limitations: The fresh macOS checkout completed the setup successfully and all 28 automated tests passed. Both native batch runs produced the expected results: the normal batch processed 6 records successfully, while the mixed batch processed 8 records with 4 successes and 4 calculation errors. The Git hook was configured successfully and its executable permission was confirmed. On the Linux VM, the fresh checkout successfully built the batch-calculator:1.0 image using Podman 4.9.3. Both normal and mixed container batches completed successfully and produced the expected results. The reproduction used macOS with Python 3.15.2 and the university Linux VM with Podman 4.9.3.

The final fresh checkout must test the declared release commit. Record its outcome in `SUBMISSION.txt` after the documentation is committed, CI passes and the final commit is tagged. Do not create another commit just to insert that commit's own hash or CI-run URL into this file.