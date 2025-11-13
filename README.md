# Web Monitoring

## Overview

This project demonstrates an end-to-end monitoring solution for a simple web service. It includes a Python application that exposes Prometheus metrics, a Kubernetes deployment for the service, a Prometheus server configured to scrape metrics, a Grafana instance for dashboarding and an Alertmanager configured to send email notifications.

The repository is organized as follows:

- `app/`: source code and Dockerfile for the monitored application.
- `k8s/`: Kubernetes manifests for deploying the application, Prometheus, Alertmanager and Grafana.
- `grafana/`: optional location for dashboard JSON exports.
- `docs/`: directory for documentation assets such as screenshots.

## Prerequisites

- Docker and a Docker Hub account for building and pushing images.
- Kubernetes with `kubectl` installed. Minikube is recommended for local deployment.
- Make sure the Kubernetes cluster has enough resources (CPU and memory) to run the components.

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
   minikube service prometheus -n observability-demo
   minikube service grafana -n observability-demo
   ```

   The `minikube service` command prints a URL that opens the service in your browser. Use the same pattern to access the application and alertmanager if needed.

## Accessing Prometheus and Grafana

- Prometheus web UI is available on the port assigned by Minikube. The targets page shows whether the application and alertmanager are being scraped.
- Grafana is available on its service port. Log in with the default credentials `admin`/`admin`, then add Prometheus as a data source with the URL `http://prometheus:9090`. Create dashboards or import existing ones to visualize the metrics.

## Alerting

Alert rules are defined in `k8s/prometheus-rules-configmap.yaml`. These rules trigger alerts when the application goes down or when the error rate exceeds 5 % over five minutes. Alerts are sent to Alertmanager, which forwards them via email according to the configuration in `k8s/alertmanager-configmap.yaml`.  
This repository ships with Alertmanager configured to use Gmail’s SMTP server to send notifications to **allanhdez19@gmail.com**.  
If you wish to change the email address or mail server, edit `k8s/alertmanager-configmap.yaml` and adjust the `to`, `from`, `smarthost`, `auth_username` and `auth_password` values accordingly.  
Make sure 2‑step verification is enabled on your Google account and that the password used is a Google **app password**.

## Contributing

Contributions are welcome. Please open a pull request with descriptive commits. Before submitting changes, ensure that the code builds and the manifests apply cleanly. See `CONTRIBUTING.md` for more details.

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.
