#!/usr/bin/env bash
# One-time Google Cloud setup for the ETT API (run in Cloud Shell or with an authenticated gcloud).
#
# Creates:
#   - Artifact Registry repository with a cleanup policy (keeps only the newest image)
#   - runtime service account for Cloud Run (no permissions)
#   - deploy service account + Workload Identity Federation for GitHub Actions (no JSON keys)
#   - budget with e-mail alerts at 50/90/100 % and a kill switch that unlinks billing above 100 %
#
# Usage:
#   PROJECT_ID=ett-portfolio BILLING_ACCOUNT=XXXXXX-XXXXXX-XXXXXX BUDGET=1EUR ./infra/gcp/setup.sh
#
# BUDGET must use the currency of your billing account. You need Billing Account Administrator
# rights on that account (the default if you created it yourself).
set -euo pipefail

: "${PROJECT_ID:?set PROJECT_ID}"
: "${BILLING_ACCOUNT:?set BILLING_ACCOUNT (gcloud billing accounts list)}"
BUDGET="${BUDGET:-1EUR}"
REGION="${REGION:-europe-west1}"           # Tier 1 pricing region, covered by the free tier
GITHUB_REPO="${GITHUB_REPO:-davidek-dev/ett}"
HERE="$(cd "$(dirname "$0")" && pwd)"

gcloud config set project "$PROJECT_ID"
PROJECT_NUMBER="$(gcloud projects describe "$PROJECT_ID" --format='value(projectNumber)')"

echo "==> Linking billing account and enabling APIs"
gcloud billing projects link "$PROJECT_ID" --billing-account="$BILLING_ACCOUNT"
gcloud services enable \
  run.googleapis.com artifactregistry.googleapis.com iamcredentials.googleapis.com \
  cloudbilling.googleapis.com billingbudgets.googleapis.com pubsub.googleapis.com \
  cloudfunctions.googleapis.com cloudbuild.googleapis.com eventarc.googleapis.com

echo "==> Artifact Registry"
gcloud artifacts repositories describe ett --location="$REGION" >/dev/null 2>&1 || \
  gcloud artifacts repositories create ett --repository-format=docker --location="$REGION" \
    --description="ETT API images"
gcloud artifacts repositories set-cleanup-policies ett --location="$REGION" \
  --policy="$HERE/cleanup-policy.json" --no-dry-run

echo "==> Service accounts"
RUNTIME_SA="ett-api@$PROJECT_ID.iam.gserviceaccount.com"
DEPLOY_SA="github-deployer@$PROJECT_ID.iam.gserviceaccount.com"
KILL_SA="billing-kill-switch@$PROJECT_ID.iam.gserviceaccount.com"
gcloud iam service-accounts describe "$RUNTIME_SA" >/dev/null 2>&1 || \
  gcloud iam service-accounts create ett-api --display-name="ETT API runtime"
gcloud iam service-accounts describe "$DEPLOY_SA" >/dev/null 2>&1 || \
  gcloud iam service-accounts create github-deployer --display-name="GitHub Actions deployer"
gcloud iam service-accounts describe "$KILL_SA" >/dev/null 2>&1 || \
  gcloud iam service-accounts create billing-kill-switch --display-name="Budget kill switch"

for role in roles/run.admin roles/artifactregistry.writer; do
  gcloud projects add-iam-policy-binding "$PROJECT_ID" --member="serviceAccount:$DEPLOY_SA" \
    --role="$role" --condition=None >/dev/null
done
gcloud iam service-accounts add-iam-policy-binding "$RUNTIME_SA" \
  --member="serviceAccount:$DEPLOY_SA" --role=roles/iam.serviceAccountUser >/dev/null

echo "==> Workload Identity Federation for $GITHUB_REPO"
gcloud iam workload-identity-pools describe github --location=global >/dev/null 2>&1 || \
  gcloud iam workload-identity-pools create github --location=global --display-name="GitHub Actions"
gcloud iam workload-identity-pools providers describe github-repo --location=global \
  --workload-identity-pool=github >/dev/null 2>&1 || \
  gcloud iam workload-identity-pools providers create-oidc github-repo --location=global \
    --workload-identity-pool=github --issuer-uri="https://token.actions.githubusercontent.com" \
    --attribute-mapping="google.subject=assertion.sub,attribute.repository=assertion.repository,attribute.ref=assertion.ref" \
    --attribute-condition="assertion.repository=='$GITHUB_REPO' && assertion.ref=='refs/heads/main'"
gcloud iam service-accounts add-iam-policy-binding "$DEPLOY_SA" --role=roles/iam.workloadIdentityUser \
  --member="principalSet://iam.googleapis.com/projects/$PROJECT_NUMBER/locations/global/workloadIdentityPools/github/attribute.repository/$GITHUB_REPO" \
  >/dev/null

echo "==> Budget kill switch"
gcloud pubsub topics describe ett-budget >/dev/null 2>&1 || gcloud pubsub topics create ett-budget
# Unlinking billing needs billing permissions on the billing account (see Google's guide).
gcloud billing accounts add-iam-policy-binding "$BILLING_ACCOUNT" \
  --member="serviceAccount:$KILL_SA" --role=roles/billing.admin >/dev/null
# ...and on the project itself: read its billing info (browser) and unlink it (billing.projectManager).
for role in roles/run.invoker roles/browser roles/billing.projectManager; do
  gcloud projects add-iam-policy-binding "$PROJECT_ID" --member="serviceAccount:$KILL_SA" \
    --role="$role" --condition=None >/dev/null
done
gcloud functions deploy billing-kill-switch --gen2 --runtime=python312 --region="$REGION" \
  --source="$HERE/billing-kill-switch" --entry-point=stop_billing --trigger-topic=ett-budget \
  --service-account="$KILL_SA" --trigger-service-account="$KILL_SA" \
  --set-env-vars="TARGET_PROJECT_ID=$PROJECT_ID" --max-instances=1 --memory=256Mi --quiet

if ! gcloud billing budgets list --billing-account="$BILLING_ACCOUNT" \
     --filter="displayName=ett-hard-cap" --format='value(name)' | grep -q .; then
  gcloud billing budgets create --billing-account="$BILLING_ACCOUNT" --display-name="ett-hard-cap" \
    --budget-amount="$BUDGET" --filter-projects="projects/$PROJECT_ID" \
    --threshold-rule=percent=0.5 --threshold-rule=percent=0.9 --threshold-rule=percent=1.0 \
    --notifications-rule-pubsub-topic="projects/$PROJECT_ID/topics/ett-budget"
fi

cat <<EOF

Done. Set these GitHub repository variables (Settings > Secrets and variables > Actions > Variables)
or run the gh commands:

  gh variable set GCP_PROJECT_ID   --body "$PROJECT_ID"
  gh variable set GCP_REGION       --body "$REGION"
  gh variable set GCP_WIF_PROVIDER --body "projects/$PROJECT_NUMBER/locations/global/workloadIdentityPools/github/providers/github-repo"
  gh variable set GCP_DEPLOY_SA    --body "$DEPLOY_SA"
  gh variable set GCP_RUNTIME_SA   --body "$RUNTIME_SA"

API URL (set VITE_API_URL in frontend/netlify.toml to this): https://ett-api-$PROJECT_NUMBER.$REGION.run.app

Test the kill switch without side effects (check the function logs afterwards):

  gcloud pubsub topics publish ett-budget --message='{"costAmount": 2, "budgetAmount": 1, "dryRun": true}'
EOF
