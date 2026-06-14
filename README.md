<div align="center">

# 📡 DevRadar

### DevOps Container Monitoring & Alerting System

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Docker](https://img.shields.io/badge/Docker_SDK-7.1-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com)
[![Prometheus](https://img.shields.io/badge/Prometheus-Metrics-E6522C?style=for-the-badge&logo=prometheus&logoColor=white)](https://prometheus.io)
[![Grafana](https://img.shields.io/badge/Grafana-Dashboards-F46800?style=for-the-badge&logo=grafana&logoColor=white)](https://grafana.com)

**Monitor all Docker containers in real-time, stream live CPU/memory/network metrics via WebSocket, auto-alert on thresholds, and visualize everything in Grafana — all from a single FastAPI service.**

</div>

---

## ✨ Features

- 🐳 **Docker SDK Integration** — Inspect, restart, and stream metrics for any running container
- 📊 **Live WebSocket Metrics** — Per-container and host-level stats streamed every 2 seconds
- 🖥️ **Host Monitoring** — CPU, memory, disk, network via psutil
- 🚨 **Threshold Alerting** — Auto-detect high CPU/memory and send Slack webhook alerts
- 📈 **Prometheus Metrics** — Exposes `/metrics` endpoint for Prometheus scraping
- 📉 **Grafana Dashboards** — Pre-wired Prometheus → Grafana visualization stack
- 🔁 **Container Restart API** — Programmatically restart containers via REST
- 📋 **Log Streaming** — Fetch container logs with configurable tail size

## 🏗️ Architecture

```
Docker Daemon ←→ Docker SDK (Python)
                       ↓
              FastAPI REST + WebSocket
                       ↓
         Prometheus /metrics endpoint
                       ↓
              Grafana Dashboards
```

## 🚀 Quick Start

```bash
git clone https://github.com/Sriruthuhasa/devradar-monitoring.git
cd devradar-monitoring
docker compose up -d

# API:       http://localhost:8003/docs
# Prometheus: http://localhost:9090
# Grafana:    http://localhost:3000  (admin/admin)
```

## 📡 API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/containers/` | List all containers with live stats |
| GET | `/containers/host` | Host CPU/memory/disk/network |
| GET | `/containers/{id}/logs` | Container logs (configurable tail) |
| POST | `/containers/{id}/restart` | Restart a container |
| WS | `/containers/{id}/stats/live` | Live per-container metrics stream |
| WS | `/containers/host/live` | Live host metrics stream |
| GET | `/alerts/check` | Run alert checks, send Slack if triggered |
| GET | `/metrics` | Prometheus metrics endpoint |

## 🔌 WebSocket Example

```javascript
const ws = new WebSocket("ws://localhost:8003/containers/abc123/stats/live");
ws.onmessage = (e) => {
  const { data } = JSON.parse(e.data);
  console.log(`CPU: ${data.cpu_percent}% | RAM: ${data.memory_mb}MB`);
};
```

## 📄 License

MIT License
