import docker
import psutil
from typing import Optional
from datetime import datetime

_client = None

def get_docker_client():
    global _client
    if _client is None:
        _client = docker.from_env()
    return _client

def list_containers(all: bool = False) -> list[dict]:
    client = get_docker_client()
    containers = client.containers.list(all=all)
    result = []
    for c in containers:
        c.reload()
        stats = _get_container_stats(c)
        result.append({
            "id": c.short_id,
            "name": c.name,
            "image": c.image.tags[0] if c.image.tags else c.image.short_id,
            "status": c.status,
            "created": c.attrs["Created"],
            "ports": c.ports,
            "cpu_percent": stats.get("cpu_percent", 0),
            "memory_mb": stats.get("memory_mb", 0),
            "memory_limit_mb": stats.get("memory_limit_mb", 0),
            "memory_percent": stats.get("memory_percent", 0),
            "network_rx_mb": stats.get("network_rx_mb", 0),
            "network_tx_mb": stats.get("network_tx_mb", 0),
        })
    return result

def _get_container_stats(container) -> dict:
    try:
        stats = container.stats(stream=False)
        cpu_delta = stats["cpu_stats"]["cpu_usage"]["total_usage"] - stats["precpu_stats"]["cpu_usage"]["total_usage"]
        system_delta = stats["cpu_stats"].get("system_cpu_usage", 0) - stats["precpu_stats"].get("system_cpu_usage", 0)
        num_cpus = stats["cpu_stats"].get("online_cpus", 1)
        cpu_percent = (cpu_delta / system_delta) * num_cpus * 100.0 if system_delta > 0 else 0

        mem = stats["memory_stats"]
        mem_usage = mem.get("usage", 0) / (1024 * 1024)
        mem_limit = mem.get("limit", 1) / (1024 * 1024)
        mem_percent = (mem_usage / mem_limit) * 100 if mem_limit > 0 else 0

        networks = stats.get("networks", {})
        rx = sum(n.get("rx_bytes", 0) for n in networks.values()) / (1024 * 1024)
        tx = sum(n.get("tx_bytes", 0) for n in networks.values()) / (1024 * 1024)

        return {
            "cpu_percent": round(cpu_percent, 2),
            "memory_mb": round(mem_usage, 2),
            "memory_limit_mb": round(mem_limit, 2),
            "memory_percent": round(mem_percent, 2),
            "network_rx_mb": round(rx, 2),
            "network_tx_mb": round(tx, 2),
        }
    except Exception:
        return {}

def get_container_logs(container_id: str, tail: int = 100) -> list[str]:
    client = get_docker_client()
    container = client.containers.get(container_id)
    logs = container.logs(tail=tail, timestamps=True).decode("utf-8")
    return logs.strip().split("\n")

def restart_container(container_id: str) -> dict:
    client = get_docker_client()
    container = client.containers.get(container_id)
    container.restart(timeout=10)
    return {"status": "restarted", "container_id": container_id, "timestamp": datetime.utcnow().isoformat()}

def get_host_metrics() -> dict:
    cpu_percent = psutil.cpu_percent(interval=1)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    net = psutil.net_io_counters()
    return {
        "cpu_percent": cpu_percent,
        "cpu_count": psutil.cpu_count(),
        "memory_total_gb": round(mem.total / (1024**3), 2),
        "memory_used_gb": round(mem.used / (1024**3), 2),
        "memory_percent": mem.percent,
        "disk_total_gb": round(disk.total / (1024**3), 2),
        "disk_used_gb": round(disk.used / (1024**3), 2),
        "disk_percent": disk.percent,
        "network_rx_mb": round(net.bytes_recv / (1024**2), 2),
        "network_tx_mb": round(net.bytes_sent / (1024**2), 2),
        "timestamp": datetime.utcnow().isoformat(),
    }
