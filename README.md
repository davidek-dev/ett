# AIS-ETT Predictor

Predicts how long a ship needs for its voyage from a single AIS position report. An ensemble of
five regression models (Linear Regression, K-Nearest Neighbors, Support Vector Regression,
Random Forest, XGBoost) estimates the total travel time; the remaining time follows from how much
of the route is already covered. A React web app lets you upload an AIS message, compare the
individual models and follow the ship on a nautical map.

[![CI](https://github.com/davidek-dev/ett/actions/workflows/ci.yml/badge.svg)](https://github.com/davidek-dev/ett/actions/workflows/ci.yml)
[![Deploy](https://github.com/davidek-dev/ett/actions/workflows/deploy.yml/badge.svg)](https://github.com/davidek-dev/ett/actions/workflows/deploy.yml)

**Live demo:** https://ett.davidek.dev - no AIS file needed, the start page offers sample voyages
from trips the models never saw during training.

Supported routes: Bremerhaven - Hamburg and Felixstowe - Rotterdam.

## How it works

```mermaid
flowchart LR
    subgraph Offline training
        A[Raw AIS CSV] --> B[Cleaning<br/>types, duplicates,<br/>IsolationForest outliers]
        B --> C[Features<br/>distance to target,<br/>journey progress, SOG, ...]
        C --> D[Split by trip<br/>train / validation / test]
        D --> E[5 models]
        E --> F[Weight search<br/>on validation set]
        F --> G[Artefacts + test metrics]
    end
    G -->|publish| H[(Hugging Face<br/>model repo)]
    H -->|baked into image| I[FastAPI on<br/>Cloud Run]
    J[React app on<br/>Netlify] -->|/api/predict| I
```

1. **Cleaning** ([`ett/dataclean.py`](backend/ett/dataclean.py)): parses the raw export, removes
   rows without timestamps, duplicates, trips that end before they start, and outliers in speed
   and ship dimensions (IsolationForest).
2. **Features** ([`ett/features.py`](backend/ett/features.py)): great-circle distance of the route,
   remaining distance to the destination, journey progress (0 = departure, 1 = arrival), speed
   over ground, draught, destination and hour of departure. The target is the total travel time
   in minutes.
3. **Split by trip** ([`ett/split.py`](backend/ett/split.py)): every trip lands in exactly one of
   train (70 %), validation (15 %) or test (15 %).
4. **Models** ([`ett/models.py`](backend/ett/models.py)): all five are trained on standardised
   features. XGBoost uses early stopping on the validation set and can be tuned with Optuna.
5. **Ensemble** ([`ett/ensemble.py`](backend/ett/ensemble.py)): a grid search over weights that sum
   to 1 (step 0.1, at most 0.4 per model) minimises the MAE on the validation set. The test set
   is used for nothing but the reported metrics.
6. **Prediction**: total time = weighted sum of the five models; remaining time =
   total time x (1 - journey progress).

### Why the split matters

A ship sends an AIS message every few minutes, so one trip yields hundreds of almost identical
rows. The first version of this project split the data randomly by row. Rows of the same trip
then ended up in both training and test data, and the models were tested on trips they had
already seen. The numbers below come from the same pipeline, once with the old row split and
once with the trip split (test MAE in minutes, default hyperparameters):

| Route | Split | Random Forest | XGBoost | Ensemble | Ensemble R² |
|---|---|---:|---:|---:|---:|
| Bremerhaven - Hamburg | row (leaky) | 1.1 | 5.1 | 6.1 | 0.98 |
| Bremerhaven - Hamburg | trip | 29.1 | 33.0 | 31.5 | 0.60 |
| Felixstowe - Rotterdam | row (leaky) | 11.8 | 16.6 | 16.1 | 0.92 |
| Felixstowe - Rotterdam | trip | 40.2 | 38.7 | 36.7 | 0.60 |

With the row split the Random Forest is off by about one minute on a nine-hour voyage: it
recognises the trip rather than predicting it. The trip split shows the error to expect for a
new voyage. Both strategies can be reproduced:

```bash
uv run --group train python -m training.train --split trip   # default
uv run --group train python -m training.train --split row    # old behaviour, leaky
```

### Results

Deployed models (trip split, XGBoost tuned with 50 Optuna trials on the validation set). Mean
absolute error in minutes on the held-out test trips:

| Route | Test trips | Linear | KNN | SVR | Random Forest | XGBoost | **Ensemble** |
|---|---:|---:|---:|---:|---:|---:|---:|
| Bremerhaven - Hamburg | 102 | 46.4 | 32.4 | 38.6 | 29.1 | 34.2 | **32.1** |
| Felixstowe - Rotterdam | 239 | 62.8 | 38.2 | 49.1 | 40.2 | 37.6 | **36.4** |

The median voyage takes about nine hours on both routes, so the ensemble is off by roughly
6-7 % of the travel time. The data covers 704 trips (480,236 AIS messages) between Bremerhaven
and Hamburg and 1,599 trips (527,312 messages) between Felixstowe and Rotterdam.

All five models together take 28 MB (Bremerhaven - Hamburg) and 33 MB (Felixstowe - Rotterdam)
on disk, down from 215 MB and 1.25 GB in the first version, which stored the training data
inside every model object. The API needs about 550 MB of memory with both routes loaded.

## Project structure

```
backend/
  ett/            core library: cleaning, features, split, models, ensemble
  api/            FastAPI inference service (no training code)
  training/       offline training CLI, demo sample export, publishing to Hugging Face
  tests/          pytest suite with synthetic AIS data
frontend/         React + TypeScript (Vite, Tailwind, shadcn/ui, Recharts, Leaflet)
  public/samples/ demo AIS messages from held-out test trips
infra/gcp/        one-time Google Cloud setup incl. budget kill switch
storage/          local datasets, artefacts and reports (not committed)
.github/workflows CI and deployment
```

## Run it locally

Requirements: [uv](https://docs.astral.sh/uv/), Node.js 22, optionally Docker.

### 1. Data and training

Put the raw route files into `storage/datasets/` (`bremerhaven_hamburg.csv`,
`felixstowe_rotterdam.csv`). They were provided for the TUHH course and are not redistributed in
this repository; their hashes are tracked in
`storage/datasets/*.dvc`, so `dvc status` tells you whether your copies match the original ones.

```bash
cd backend
uv sync --group train
uv run --group train python -m training.train \
    --data ../storage/datasets --out ../storage/artefacts \
    --samples-out ../frontend/public/samples   # optional: refresh the demo samples
```

The currently deployed models are also stored in `storage/artefacts/`, so you can skip training
and start the API right away.

Useful options: `--optuna` (tune XGBoost, slower), `--svr-train-size 0` (SVR on all rows, very
slow), `--reports ../storage/reports` (ydata-profiling and Sweetviz data reports).

To try the pipeline without the real data, generate synthetic AIS data:

```bash
uv run python tests/synthetic.py ../storage/datasets
```

### 2. API and web app

```bash
# terminal 1 - API on http://localhost:8000 (interactive docs at /docs)
cd backend
ETT_ARTEFACTS_DIR=../storage/artefacts uv run uvicorn api.main:app --reload

# terminal 2 - web app on http://localhost:5173 (proxies /api to the API)
cd frontend
npm ci
npm run dev
```

Or both in Docker: `./start.sh` (Linux/macOS) or `./start.ps1` (Windows), then open
http://localhost:8080.

## API

| Endpoint | Method | Description |
|---|---|---|
| `/api/health` | GET | `200` with the loaded routes, `503` while no models are loaded |
| `/api/models` | GET | Weights, artefact sizes and test metrics per route |
| `/api/predict` | POST | Multipart upload of a CSV with AIS messages; predicts from the most recent one |

Example:

```bash
curl -F "file=@frontend/public/samples/bremerhaven_hamburg_trip313004_50pct.csv" \
     http://localhost:8000/api/predict
```

The response contains the ensemble result, the journey progress and every model's own
prediction with its weight.

Configuration via environment variables: `ETT_ARTEFACTS_DIR`, `ETT_HF_REPO` and
`ETT_HF_REVISION` (download artefacts at startup if none are present), `ETT_CORS_ORIGINS`,
`ETT_MAX_UPLOAD_BYTES`, `LOG_LEVEL`.

## Deployment

| Part | Where | Cost |
|---|---|---|
| Web app | Netlify (free plan) | free, uses plan credits per deploy |
| API | Google Cloud Run, `europe-west1`, scales to zero | within the free tier |
| Model artefacts | Hugging Face model repository | free |

Two workflows deploy from `main`, each only when its part changes:

- **Deploy API** (`backend/**`): runs the tests, builds the image with the artefacts from the
  pinned Hugging Face revision and deploys it to Cloud Run.
- **Deploy web app** (`frontend/**`): runs the tests, builds the frontend against `API_URL` and
  publishes it to Netlify. On the free plan every production deploy costs 15 of the 300 monthly
  credits, so README-only changes do not trigger it; start it by hand when needed.

### Cost guards

Google Cloud has no built-in hard spending limit, so there are two layers:

1. **Service limits** in [`deploy-api.yml`](.github/workflows/deploy-api.yml): one instance at
   most, request-based billing (CPU only while a request runs), 1 vCPU / 1 GiB, 30 s timeout,
   1 MB upload limit, scale to zero when idle. A bug or a traffic spike cannot fan out into many
   instances.
2. **Budget kill switch** from [`infra/gcp/setup.sh`](infra/gcp/setup.sh): a budget of 1 EUR
   sends e-mails at 50/90/100 % and publishes to Pub/Sub. A small function then unlinks billing
   from the project as soon as the cost exceeds the budget, which stops all services. Billing
   data arrives with a delay, so the final amount can be slightly above the budget.

The Artifact Registry repository keeps only the two newest images, so image storage stays inside
its free allowance.

### One-time setup

1. **Hugging Face:** create a free account and a write token, then publish the artefacts:
   ```bash
   cd backend
   HF_TOKEN=hf_... uv run python -m training.publish --repo <user>/ett-models \
       --dir ../storage/artefacts --reports ../storage/reports
   ```
   Note the printed commit hash.
2. **Google Cloud:** create a project and a billing account, then run (e.g. in Cloud Shell):
   ```bash
   PROJECT_ID=<project> BILLING_ACCOUNT=<id> BUDGET=1EUR ./infra/gcp/setup.sh
   ```
   and test the kill switch with the dry-run command it prints.
3. **Netlify:** create a site without connecting the Git repository ("Deploy manually"), so that
   only the workflow deploys. Note its site ID and create a personal access token.
4. **GitHub** (Settings > Secrets and variables > Actions): add the variables printed by the
   setup script, plus:

   | Name | Type | Example |
   |---|---|---|
   | `HF_MODEL_REPO` | variable | `davidek-dev/ett-models` |
   | `HF_MODEL_REVISION` | variable | commit hash from step 1 |
   | `FRONTEND_ORIGIN` | variable | `https://ett.davidek.dev` (allowed CORS origin of the API) |
   | `NETLIFY_AUTH_TOKEN` | secret | from step 3 |
   | `NETLIFY_SITE_ID` | secret | from step 3 |
   | `VITE_STADIA_API_KEY` | secret, optional | better: register the domain in the Stadia dashboard |
   | `HF_TOKEN` | secret, optional | only for a private model repo |

5. Run "Deploy API" and then "Deploy web app" once by hand (Actions tab).
6. **Custom domain:** add it in the Netlify site settings and point the DNS record there.

## Tests and CI

```bash
cd backend && uv run pytest        # trains all five models on synthetic data, tests the API
cd frontend && npm run lint && npm run build
```

The CI workflow runs Ruff, the pytest suite, ESLint, the TypeScript build and a Docker build on
every push and pull request.

## Team

The original version was built in the module "Software Development" at Hamburg University of
Technology (TUHH, summer term 2025) by **David Zeplin**, **Lennart Brandin** and
**Marvin Heydorn** (project grade 1.0).

David's parts in the course project: most of the data pipeline, the XGBoost model with Optuna
tuning, work on combining and weighting the ensemble, and the complete frontend.

Since the course, David has continued the project on his own: separating training from serving,
fixing the data leakage and a feature-scaling bug in the prediction path, shrinking the model
artefacts from 1.46 GB to 61 MB while keeping all five models, the demo mode,
CI/CD and the serverless deployment with cost guards.

## License

[MIT](LICENSE)
