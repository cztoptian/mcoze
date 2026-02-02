import json

from apps.api.routes.custome_route import new_router
from apps.core.config import err_log

router = new_router()


def desc_ws():
    from apps.api.routes.api import websocket_router
    ws_info = []
    for r in websocket_router.routes:
        try:
            ws_info.append({
                f"{r.path}": f"len: {len(r.app.ws_manager.active_conns)}"
            })
        except Exception as e:
            err_log.info(f"websocket_router.routes::{r.path}::>{e}")
            ws_info.append({
                f"{r.path}": f"len: 0"
            })
    return ws_info


def get_obj_info(obj):
    detail = {}
    for name, value in vars(obj).items():
        if name.startswith("__") and name.endswith("__"):
            continue
        try:
            json.dumps(value)
        except Exception as ex:
            value = f"object: {str(value)}"
        detail[name] = value
    return detail


@router.post("/status", response_model=dict, name="service.txt status")
async def get_vehicle_login_status():
    from apps.main import app
    routes = []
    for r in app.routes:
        routes.append(f"{r.name} => {r.path}")
    status = {
        "ws_clients": desc_ws(),
        "routes": routes
    }
    return status
