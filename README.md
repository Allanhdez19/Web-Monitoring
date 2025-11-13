# Web Monitoring

## Overview

This project demonstrates an end‑to‑end monitoring solution for a simple web service. It includes a Python application that exposes Prometheus metrics (request counts, latencies, error counts and health status), a Kubernetes deployment for the service, a Prometheus server configured to scrape those metrics, a Grafana instance for dashboarding and an Alertmanager for notifications.

The repository is organized as follows:

- `app/`: source code and Dockerfile for the monitored application.
- `k8s/`: Kubernetes manifests for deploying the application, Prometheus, Alertmanager and Grafana.
- `grafana/`: optional location for dashboard JSON exports.
- `docs/`: directory for documentation assets such as screenshots.

## Prerequisites

- Docker and a Docker Hub account for building and pushing images.
- Kubernetes with `kubectl` installed. Minikube is recommended for local deployment.
- Make sure the Kubernetes cluster has enough resources (CPU and memory) to run the components.

## Metrics

The application exposes several Prometheus metrics:

* `app_request_count` — counter of total HTTP requests, labeled by method, endpoint and HTTP status.
* `app_request_latency_seconds` — histogram of request latencies in seconds, labeled by endpoint.
* `app_error_count` — counter of simulated errors.
* `app_health_status` — gauge indicating application health (`1` for OK, `0` for failure).

You can view these metrics directly at `/metrics` on the application service or visualize them in Grafana.

## Building and pushing the application image

1. Authenticate to your Docker registry.
2. Navigate to the `app` directory and build the image:

   ```bash
   cd app
   docker build -t your-docker-username/web-monitoring:latest .
   docker push your-docker-username/web-monitoring:latest
   ```

   Replace `your-docker-username` with your Docker Hub username.

## Running in Kubernetes

1. Start your Kubernetes cluster (e.g. `minikube start`).
2. Apply the namespace manifest:

   ```bash
   kubectl apply -f k8s/namespace.yaml
   ```

3. Deploy the application, Prometheus, Alertmanager and Grafana:

   ```bash
   kubectl apply -f k8s/app-deployment.yaml
   kubectl apply -f k8s/app-service.yaml
   kubectl apply -f k8s/prometheus-configmap.yaml
   kubectl apply -f k8s/prometheus-rules-configmap.yaml
   kubectl apply -f k8s/prometheus-deployment.yaml
   kubectl apply -f k8s/prometheus-service.yaml
   kubectl apply -f k8s/alertmanager-configmap.yaml
   kubectl apply -f k8s/alertmanager-deployment.yaml
   kubectl apply -f k8s/alertmanager-service.yaml
   kubectl apply -f k8s/grafana-deployment.yaml
   kubectl apply -f k8s/grafana-service.yaml
   ```

4. If using Minikube, expose the services locally:

   ```bash
   # abre la aplicación web
   minikube service web-monitoring-app -n web-monitoring
   # abre Prometheus
   minikube service prometheus -n web-monitoring
   # abre Grafana
   minikube service grafana -n web-monitoring
   # abre Alertmanager
   minikube service alertmanager -n web-monitoring
   ```

   The `minikube service` command will print a URL for each service; open them in your browser to access the application, Prometheus, Grafana, and Alertmanager.

## Accessing Prometheus and Grafana

- Prometheus web UI is available on the port assigned by Minikube. The targets page shows whether the application and alertmanager are being scraped.
- Grafana is available on its service port. Log in with the default credentials `admin`/`admin`, then add Prometheus as a data source with the URL `http://prometheus:9090`. Create dashboards or import existing ones to visualize the metrics.
  
  To import the pre‑built dashboard included in this repository, select **Dashboards → Import** in Grafana and paste the contents of `grafana/web-monitoring-dashboard.json` into the JSON field. This dashboard contains panels for request rates, latencies, error rates, error percentages and the application’s health status.

## Alerting

Alert rules are defined in `k8s/prometheus-rules-configmap.yaml`. These rules trigger alerts when the application goes down or when the error rate exceeds 5 % over five minutes. Alerts are sent to Alertmanager.

The Alertmanager configuration in `k8s/alertmanager-configmap.yaml` uses placeholders for the email address, SMTP server and authentication details. To enable email notifications:

1. Choose the email account that will receive notifications and an SMTP account to send from. If you use Gmail, create an [app password](https://support.google.com/mail/answer/185833) for your account as described in the Google documentation.
2. Edit `k8s/alertmanager-configmap.yaml` and replace `YOUR_EMAIL@example.com` with your actual email address in the `to`, `from` and `auth_username` fields. Replace `YOUR_APP_PASSWORD` with your app password. Adjust the `smarthost` if you use a different mail provider.
3. Apply the updated ConfigMap to your cluster with `kubectl apply -f k8s/alertmanager-configmap.yaml`.

To test alerts:

- Use `kubectl port-forward` or `minikube service` to access the application and Alertmanager endpoints.
  - Send traffic to the application using `/simulate_error` to generate errors or stop the application pod to trigger the *WebMonitoringAppDown* rule.
- Check the **Alerts** tab in Prometheus or the Alertmanager UI to verify that alerts are firing. When configured correctly, Alertmanager will send an email notification.

## Contributing

Contributions are welcome. Please open a pull request with descriptive commits. Before submitting changes, ensure that the code builds and the manifests apply cleanly. See `CONTRIBUTING.md` for more details.

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.
