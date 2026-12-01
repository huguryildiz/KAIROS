# Billing guard

A Cloud Run function (`kairos-billing-guard-fn`) that turns off billing on the `kairos-uctp` project when the monthly budget is reached. A Cloud Billing budget publishes its notices to the Pub/Sub topic `kairos-billing-guard`, and this function receives them.

It acts only on notices for the current budget month. Budget periods run in Pacific time, and a late notice for an earlier month is ignored. Without this check, a notice for last month's spend can turn billing off again right after it is re-linked.

Deploy:

```bash
gcloud run deploy kairos-billing-guard-fn --source=. --function=stop_billing \
  --base-image=python312 --region=europe-west1 --project=kairos-uctp
```

After a shutdown, re-link billing in the console (Billing → Linked account for `kairos-uctp`), then redeploy the app.
