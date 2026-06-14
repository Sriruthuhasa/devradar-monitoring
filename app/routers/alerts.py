from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from app.services.docker_service import list_containers, get_host_metrics
from app.config import settings
import httpx

router = APIRouter(prefix="/alerts", tags=["Alerts"])

class AlertRule(BaseModel):
    name: str
    container_id: Optional[str] = None
    metric: str
    threshold: float
    operator: str = "gt"
    action: str = "notify"

async def send_slack_alert(message: str):
    if not settings.alert_webhook_url:
        return
    async with httpx.AsyncClient() as client:
        await client.post(settings.alert_webhook_url, json={"text": message})

@router.get("/check")
async def check_alerts():
    host = get_host_metrics()
    triggered = []

    if host["cpu_percent"] > settings.cpu_alert_threshold:
        msg = f"🚨 HIGH CPU: Host at {host['cpu_percent']}% (threshold: {settings.cpu_alert_threshold}%)"
        triggered.append({"type": "cpu", "message": msg, "value": host["cpu_percent"]})
        await send_slack_alert(msg)

    if host["memory_percent"] > settings.memory_alert_threshold:
        msg = f"🚨 HIGH MEMORY: Host at {host['memory_percent']}% (threshold: {settings.memory_alert_threshold}%)"
        triggered.append({"type": "memory", "message": msg, "value": host["memory_percent"]})
        await send_slack_alert(msg)

    for container in list_containers():
        if container["memory_percent"] > settings.memory_alert_threshold:
            msg = f"🚨 CONTAINER OOM RISK: {container['name']} at {container['memory_percent']}% memory"
            triggered.append({"type": "container_memory", "container": container["name"], "message": msg})
            await send_slack_alert(msg)

    return {"alerts_triggered": len(triggered), "alerts": triggered, "host_status": host}
