# Release Guard | Can we ship this version?

[![Release rehearsal](https://github.com/YagamiLight777/release-guard-lab/actions/workflows/check.yml/badge.svg)](https://github.com/YagamiLight777/release-guard-lab/actions/workflows/check.yml)

A Python and Docker Compose lab inspired by canary deployments. A CI job starts two versions of a small HTTP service and compares their readiness before allowing a release. A second run deliberately breaks the candidate to prove the check catches a regression.

```mermaid
flowchart TD
  A[GitHub Actions or Jenkins] --> B[Docker Compose]
  B --> C[Python release check]
  C --> D[Stable service]
  C --> E[Candidate service]
  C --> F[JSON report and exit code]
```

## How the decision works

The checker alternates ten GET requests per service to /ready. Each response must return HTTP 200, the body ready and a duration of at most 1,000 ms. Requests time out after two seconds.

| Observation | Decision | Exit |
|---|---|---|
| Both services pass | PASS | 0 |
| Stable passes and the candidate fails | BLOCK | 1 |
| Stable fails, so the comparison is unreliable | INCONCLUSIVE | 2 |

This is a synthetic smoke test. Ten requests cannot establish production reliability. There is no real traffic shift, cloud account or production deployment.

## Try it on Windows

Open PowerShell inside the extracted folder with Python 3.10+ installed. The first command runs four tests using real loopback HTTP servers, including a slow-response decision tested with simulated timing.
    
```powershell
py -m unittest -v
```

For the container demo, start Docker Desktop with Linux containers and Compose v2. Run these commands from the same folder.

```powershell
$env:FAULT = "0"
docker compose up -d --build --wait stable candidate
docker compose run --rm --build --no-deps gate
$LASTEXITCODE
$env:FAULT = "1"
docker compose up -d --wait stable candidate
docker compose run --rm --no-deps gate
$LASTEXITCODE
docker compose logs candidate
docker compose down
Remove-Item Env:FAULT
```

Expect PASS first, then BLOCK with two candidate errors. FAULT makes every fifth request return HTTP 503. Look for the two 503 entries in the logs. If both runs pass, check the candidate environment with `docker compose config` and recreate the candidate after changing FAULT. If the stable service fails, inspect its logs first.

## Continuous integration

The GitHub Actions workflow runs on pushes, pull requests and manual starts. Open Actions → Release rehearsal and inspect the two JSON files in release-reports. The workflow succeeds only when the healthy release passes and the broken release is blocked. An unexpected failure stops the job.

For Jenkins, use a trusted Linux agent labelled docker with Git, Python 3, Docker and Compose v2. Create a Pipeline from SCM using the Jenkinsfile. Both pipelines run the same shell script. On Linux, run `sh verify.sh` to repeat the container checks locally.

## Practice before an interview

Change the injected fault interval from five to two. Predict how many errors the test should see, run it and explain the failed assertion. Update the expected count to five and rerun. Keep the original threshold unless you intend to change the release policy.

Be ready to explain why checking only the candidate can mislead you during a shared outage, and why the pipeline should stop on an inconclusive result. Record your own run link and observations after testing.
