# The Telemetry API, and the service account that writes the metrics
gcloud services enable monitoring.googleapis.com telemetry.googleapis.com
gcloud iam service-accounts create shop-sa
for role in roles/serviceusage.serviceUsageConsumer roles/telemetry.metricsWriter; do
  gcloud projects add-iam-policy-binding myproject --role "$role" --condition None \
    --member serviceAccount:shop-sa@myproject.iam.gserviceaccount.com
done

# The image, of Cloud Build, whose workers stop in 4 seconds, and the service of service.yaml
uv run app.py generate dockerfile --graceful-timeout 4
gcloud builds submit --tag europe-west1-docker.pkg.dev/myproject/apps/shop
gcloud run services replace service.yaml --region europe-west1

# The whole example, with the service in OpenTofu, deployed from its source without an image:
# https://github.com/pyjoyment/Pyjo-GCP/tree/main/examples/cloud_run_metrics
