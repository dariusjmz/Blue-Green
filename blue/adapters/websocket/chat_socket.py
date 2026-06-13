from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query, status, Depends
from app.application.services.chat_service import ChatService
from app.adapters.dependencies.container import get_faq_service
from app.adapters.dependencies.container import get_jwt_service
import json

router = APIRouter()

faq_provider = get_faq_service()
chat_service = ChatService(faq_provider)


class ConnectionManager:

    def __init__(self):
        self.user_connections = {}
        self.admin_connections = {}
        self.support_sessions = set()

    async def connect(self, websocket: WebSocket, user_data: dict):
        await websocket.accept()
        user_id = user_data["id"]
        if user_data.get("admin"):
            self.admin_connections[user_id] = websocket
        else:
            self.user_connections[user_id] = websocket

    def disconnect(self, user_data: dict):
        user_id = user_data["id"]
        if user_data.get("admin"):
            self.admin_connections.pop(user_id, None)
        else:
            self.user_connections.pop(user_id, None)
            self.support_sessions.discard(user_id)

    async def send_to_user(self, user_id: int, message: str):
        ws = self.user_connections.get(user_id)
        if ws:
            await ws.send_text(message)

    async def send_to_all_admins(self, message: str):
        for ws in self.admin_connections.values():
            try:
                await ws.send_text(message)
            except Exception:
                pass

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)


manager = ConnectionManager()


@router.websocket("/ws/chat")
async def websocket_endpoint(
    websocket: WebSocket,
    token: str = Query(None),
    jwt_service = Depends(get_jwt_service)
):
    if not token:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    try:
        user_data = jwt_service.verify_token(token)
    except Exception:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    await manager.connect(websocket, user_data)
    user_id = user_data["id"]
    is_admin = user_data.get("admin", False)

    try:
        while True:
            data = await websocket.receive_text()

            if is_admin:
                try:
                    msg = json.loads(data)
                    if msg.get("type") == "end_support":
                        target_id = msg.get("target_user_id")
                        manager.support_sessions.discard(target_id)
                        await manager.send_to_user(target_id, "El soporte ha finalizado. Puedes seguir usando los comandos del bot.")
                        await manager.send_personal_message(json.dumps({"type": "support_ended", "user_id": target_id}), websocket)
                    elif "target_user_id" in msg and "content" in msg:
                        target_id = msg["target_user_id"]
                        await manager.send_to_user(target_id, f"🛠️ Soporte: {msg['content']}")
                    else:
                        await manager.send_personal_message("Formato no válido. Usa {\"target_user_id\": X, \"content\": \"...\"}", websocket)
                except json.JSONDecodeError:
                    await manager.send_personal_message("Formato JSON inválido.", websocket)
            else:
                if user_id in manager.support_sessions:
                    admin_msg = json.dumps({
                        "type": "support_message",
                        "user_id": user_id,
                        "email": user_data.get("email", ""),
                        "content": data
                    })
                    await manager.send_to_all_admins(admin_msg)
                elif data.strip().lower() == "ayuda":
                    manager.support_sessions.add(user_id)
                    await manager.send_personal_message("Has sido transferido a un agente de soporte. Escribe tu consulta y un administrador te responderá pronto.", websocket)
                    admin_msg = json.dumps({
                        "type": "new_support",
                        "user_id": user_id,
                        "email": user_data.get("email", "")
                    })
                    await manager.send_to_all_admins(admin_msg)
                else:
                    result = chat_service.process_message(
                        user=user_data,
                        content=data
                    )
                    await manager.send_personal_message(
                        result["response"],
                        websocket
                    )

    except WebSocketDisconnect:
        manager.disconnect(user_data)