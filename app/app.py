"""Demo web service instrumented with Prometheus metrics.

Exposes:
  /          fast endpoint
  /slow      random latency (0.2 - 1.5s)
  /error     fails ~50% of the time with HTTP 500
  /healthz   health check
  /metrics   Prometheus metrics
"""
import logging
import random
import time

from flask import Flask, Response, g, jsonify, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

logging.basicConfig(
    level=logging.INFO,
    format='level=%(levelname)s msg="%(message)s"',
)
log = logging.getLogger("demo-app")

app = Flask(__name__)

REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"],
)
REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["endpoint"],
    buckets=(0.01, 0.05, 0.1, 0.25, 0.5, 0.75, 1, 1.5, 2.5, 5),
)


@app.before_request
def start_timer():
    g.start = time.perf_counter()


@app.after_request
def record_metrics(response):
    if request.path != "/metrics":
        elapsed = time.perf_counter() - g.start
        endpoint = request.path
        REQUEST_COUNT.labels(request.method, endpoint, response.status_code).inc()
        REQUEST_LATENCY.labels(endpoint).observe(elapsed)
        log.info(
            "%s %s -> %s in %.0fms",
            request.method, endpoint, response.status_code, elapsed * 1000,
        )
    return response


@app.route("/")
def index():
    return jsonify(message="hello from demo-app")


@app.route("/slow")
def slow():
    time.sleep(random.uniform(0.2, 1.5))
    return jsonify(message="that was slow")


@app.route("/error")
def error():
    if random.random() < 0.5:
        log.error("simulated failure")
        return jsonify(error="simulated failure"), 500
    return jsonify(message="lucky, no error")


@app.route("/healthz")
def healthz():
    return jsonify(status="ok")


@app.route("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)
