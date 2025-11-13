from flask import Flask, request, Response
import time
import random
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)

REQUEST_COUNT = Counter(
    "app_request_count",
    "Número total de requests HTTP",
    ["method", "endpoint", "http_status"]
)

REQUEST_LATENCY = Histogram(
    "app_request_latency_seconds",
    "Latencia de las peticiones HTTP en segundos",
    ["endpoint"]
)

ERROR_COUNT = Counter(
    "app_error_count",
    "Total de errores simulados"
)

HEALTH_STATUS = Gauge(
    "app_health_status",
    "Estado de salud de la app (1 = OK, 0 = FAIL)"
)


HEALTH_STATUS.set(1)


def track(endpoint):
    def decorator(func):
        def wrapper(*args, **kwargs):
            start = time.time()
            try:
                response = func(*args, **kwargs)
                status = response[1] if isinstance(response, tuple) else 200
            except Exception:
                status = 500
                ERROR_COUNT.inc()
                HEALTH_STATUS.set(0)
                raise
            finally:
                elapsed = time.time() - start
                REQUEST_LATENCY.labels(endpoint=endpoint).observe(elapsed)
                REQUEST_COUNT.labels(
                    method=request.method,
                    endpoint=endpoint,
                    http_status=status
                ).inc()
            return response
        wrapper.__name__ = func.__name__
        return wrapper
    return decorator


@app.route("/")
@track("/")
def home():
    return "Web Monitoring - App funcionando correctamente", 200


@app.route("/health")
@track("/health")
def health():
    if HEALTH_STATUS._value.get() == 0:
        return "Unhealthy", 500
    return "OK", 200


@app.route("/simulate_error")
@track("/simulate_error")
def error():
    if random.random() < 0.5:
        ERROR_COUNT.inc()
        HEALTH_STATUS.set(0)
        return "Simulated error", 500
    return "No error this time", 200


@app.route("/simulate_load")
@track("/simulate_load")
def load():
    sleep_time = random.uniform(0.2, 1.2)
    time.sleep(sleep_time)
    return f"Simulated load for {sleep_time:.2f} seconds", 200


@app.route("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
