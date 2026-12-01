import base64
import json
from datetime import datetime
from zoneinfo import ZoneInfo

import functions_framework
from google.cloud import billing_v1

PROJECT_NAME = "projects/kairos-uctp"


@functions_framework.cloud_event
def stop_billing(cloud_event):
    payload = json.loads(base64.b64decode(cloud_event.data["message"]["data"]).decode("utf-8"))
    cost = float(payload.get("costAmount", 0))
    budget = float(payload.get("budgetAmount", 0))
    start = payload.get("costIntervalStart", "")
    print(f"KAIROS billing guard: cost={cost} budget={budget} interval={start}")
    # Budget periods run in Pacific time; skip late notices for an earlier month
    now = datetime.now(ZoneInfo("America/Los_Angeles"))
    if start and not start.startswith(now.strftime("%Y-%m")):
        print("Notice for a past period, no action taken.")
        return
    if budget <= 0 or cost < budget:
        print("Under budget, no action taken.")
        return
    client = billing_v1.CloudBillingClient()
    info = client.get_project_billing_info(name=PROJECT_NAME)
    if not info.billing_enabled:
        print("Billing already disabled.")
        return
    client.update_project_billing_info(
        name=PROJECT_NAME,
        project_billing_info=billing_v1.ProjectBillingInfo(billing_account_name=""),
    )
    print(f"BILLING DISABLED for {PROJECT_NAME}: cost {cost} >= budget {budget}")
