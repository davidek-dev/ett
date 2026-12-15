"""Budget kill switch: detaches the billing account from the project once the budget is exceeded.

Based on Google's "Disable billing usage with notifications" guide. The budget publishes its
current state to a Pub/Sub topic several times a day; this function compares costAmount with
budgetAmount and unlinks billing when the cost is higher. All services in the project stop,
the free tier included. Re-link billing in the console to bring them back.

Test without side effects:
    gcloud pubsub topics publish ett-budget \
        --message='{"costAmount": 2, "budgetAmount": 1, "dryRun": true}'
"""

import base64
import json
import os

import functions_framework
from google.cloud import billing_v1

PROJECT_ID = os.environ["TARGET_PROJECT_ID"]
PROJECT_NAME = f"projects/{PROJECT_ID}"


@functions_framework.cloud_event
def stop_billing(cloud_event) -> None:
    payload = json.loads(base64.b64decode(cloud_event.data["message"]["data"]).decode("utf-8"))
    cost = float(payload.get("costAmount", 0))
    budget = float(payload.get("budgetAmount", 0))
    dry_run = bool(payload.get("dryRun", False))

    if budget <= 0 or cost <= budget:
        print(f"Within budget: cost {cost} <= budget {budget}. No action.")
        return

    client = billing_v1.CloudBillingClient()
    info = client.get_project_billing_info(name=PROJECT_NAME)
    if not info.billing_enabled:
        print("Billing is already disabled.")
        return

    if dry_run:
        print(f"DRY RUN: cost {cost} > budget {budget}. Would disable billing for {PROJECT_ID}.")
        return

    client.update_project_billing_info(
        name=PROJECT_NAME,
        project_billing_info=billing_v1.ProjectBillingInfo(billing_account_name=""),
    )
    print(f"Billing disabled for {PROJECT_ID}: cost {cost} exceeded budget {budget}.")
