# PulseDeploy — Intelligent DevOps Automation & Self-Healing Platform

PulseDeploy is a DevOps mini project that demonstrates release management, CI automation, containerization, health monitoring, incident simulation and automated recovery through a working dashboard.

## What makes it different?

**Self-Healing Lab:** inject a simulated application failure, run a health check, and watch the platform automatically recover by rolling back to a previous healthy release (or simulating a restart if no earlier release is available). This demonstrates a key Site Reliability Engineering (SRE) idea: reduce manual recovery time.

> This is an educational deployment simulator. It demonstrates deployment and recovery logic locally; it does not provision cloud infrastructure or deploy to a real production cluster.

## DevOps concepts demonstrated

| Concept | Where it is implemented |
|---|---|
| Version control | Git and GitHub repository workflow |
| Continuous Integration | `.github/workflows/ci.yml` runs on push and pull request |
| Automated testing | Pytest validates dashboard, deployments, health and recovery |
| Containerization | Dockerfile packages the Flask application |
| Container orchestration (local) | Docker Compose runs and restarts the service |
| Health checks | `/health` endpoint and Docker `HEALTHCHECK` |
| Continuous delivery workflow | CI pipeline validates code and builds a Docker image |
| Deployment strategies | Dashboard simulates blue-green and rolling releases |
| Monitoring / observability | Service telemetry, metrics API and event history |
| Rollback | Restore a previous healthy release |
| Self-healing / SRE | Failure injection, health detection and automatic recovery |
| Persistent state | Docker named volume stores release/event state |

## Run locally on Windows

Install Python 3.12 and Git. Open this folder in VS Code, then run in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
pytest -v
python app.py
```

Open http://localhost:5000.

If PowerShell blocks activation, use:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Run with Docker

Install and start Docker Desktop. From the project folder:

```powershell
docker compose up --build
```

Open http://localhost:5000. Stop with `Ctrl+C`, then:

```powershell
docker compose down
```

The named Docker volume keeps the simulator state when the container is recreated. To remove the volume and reset demo data:

```powershell
docker compose down -v
```

## Demonstrate the unique feature

1. Open the dashboard and show that the service is healthy.
2. Click **Deploy new version** and select Blue-green deployment.
3. Click **Inject failure**. The application health endpoint now reports unhealthy.
4. Click **Run health check**. Self-healing detects the failure and rolls back to a previous healthy version.
5. Show the updated release history, recovery counter and event log.
6. Disable Automatic recovery, inject another failure and run a health check to show how an incident remains unresolved until manual action or recovery is enabled.

## Useful endpoints

- `GET /health` — health endpoint; returns HTTP 200 or 503.
- `GET /api/state` — current service state, releases and events.
- `GET /api/metrics` — health-check, failure and recovery counters.
- `POST /api/deploy` — create a release; JSON example: `{"strategy":"blue-green","note":"Release note"}`.
- `POST /api/failure` — inject a simulated service failure.
- `POST /api/health-check` — run health detection and recovery.
- `POST /api/rollback` — manually roll back to a previous healthy release.
- `POST /api/auto-heal` — enable/disable automatic recovery.

## Push to GitHub

1. Create a new repository at https://github.com/new named `pulsedeploy-devops-platform`. Do not initialize it with a README.
2. Open PowerShell in the extracted `PulseDeploy_DevOps_Project` folder.
3. Run:

```powershell
git init
git add .
git commit -m "Build PulseDeploy DevOps self-healing platform"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/pulsedeploy-devops-platform.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username. Then open the repository's **Actions** tab. The PulseDeploy CI workflow should run the tests and build the Docker image. A green check means the workflow passed.

## Project structure

```text
PulseDeploy_DevOps_Project/
├── .github/workflows/ci.yml
├── static/
│   ├── app.js
│   └── style.css
├── templates/index.html
├── tests/test_app.py
├── app.py
├── requirements.txt
├── Dockerfile
├── compose.yaml
├── .dockerignore
├── .gitignore
└── README.md
```

## Suggested viva explanation

"PulseDeploy is a DevOps automation and self-healing platform. It demonstrates continuous integration using GitHub Actions, automated testing using Pytest, containerization using Docker, local service orchestration using Docker Compose, health checks, monitoring, deployment strategies and rollback. Its unique feature is the Self-Healing Lab: when I inject a failure, the health-check process detects it and automatically restores a healthy release. This demonstrates how automation can reduce manual intervention and service recovery time."

## Scope and future enhancements

For a larger version, the simulator can be extended with real cloud deployment, Kubernetes orchestration, Prometheus/Grafana monitoring, alert notifications and a deployment approval gate.
