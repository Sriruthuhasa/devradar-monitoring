from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from app.services.docker_service import list_containers, get_container_logs, restart_container, get_host_metrics, _get_container_stats
import asyncio, json

router = APIRouter(prefix="/containers", tags=["Containers"])

@router.get("/")
async def get_containers(all: bool = False):
    return {"containers": list_containers(all=all)}

@router.get("/host")
async def host_metrics():
    return get_host_metrics()

@router.get("/{container_id}/logs")
async def container_logs(container_id: str, tail: int = 100):
    try:
        logs = get_container_logs(container_id, tail)
        return {"container_id": container_id, "logs": logs, "lines": len(logs)}
    except Exception as e:
        raise HTTPException(404, str(e))

@router.post("/{container_id}/restart")
async def restart(container_id: str):
    try:
        return restart_container(container_id)
    except Exception as e:
        raise HTTPException(400, str(e))

@router.websocket("/{container_id}/stats/live")
async def live_stats(websocket: WebSocket, container_id: str):
    import docker
    await websocket.accept()
    client = docker.from_env()
    try:
        container = client.containers.get(container_id)
        await websocket.send_json({"type": "connected", "container_id": container_id})
        while True:
            container.reload()
            stats = _get_container_stats(container)
            stats["container_id"] = container_id
            stats["status"] = container.status
            await websocket.send_json({"type": "stats", "data": stats})
            await asyncio.sleep(2)
    except WebSocketDisconnect:
        pass
    except Exception as e:
        await websocket.send_json({"type": "error", "message": str(e)})

@router.websocket("/host/live")
async def live_host_stats(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            metrics = get_host_metrics()
            await websocket.send_json({"type": "host_metrics", "data": metrics})
            await asyncio.sleep(3)
    except WebSocketDisconnect:
        pass
