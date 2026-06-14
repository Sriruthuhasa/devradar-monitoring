from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import make_asgi_app, Counter, Histogram, Gauge
from app.routers import containers, alerts

REQUEST_COUNT = Counter("devradar_requests_total", "Total requests", ["method", "endpoint"])
REQUEST_LATENCY = Histogram("devradar_request_duration_seconds", "Request latency")
CONTAINER_COUNT = Gauge("devradar_containers_total", "Number of running containers")

app = FastAPI(
    title="DevRadar",
    description="DevOps Container Monitoring & Alerting System with real-time WebSocket metrics",
    version="1.0.0"
)

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
app.include_router(containers.router)
app.include_router(alerts.router)

metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "DevRadar Monitoring"}
