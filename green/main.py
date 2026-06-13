from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from app.adapters.api.orden_router import router as orden_router
from app.adapters.api.producto_router import router as producto_router
from app.adapters.api.usuario_router import router as usuario_router
from app.adapters.websocket.chat_socket import router as websocket_router
import os

app = FastAPI(
    title="Kegovc-Mart",
    description="Encuentra todo lo que necesites para tu hogar",
    version="1.2.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

static_dir = os.path.join(os.path.dirname(__file__), "static")
os.makedirs(static_dir, exist_ok=True)
app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/static/dashboard.html")
    
app.include_router(producto_router)
app.include_router(usuario_router)
app.include_router(orden_router)
app.include_router(websocket_router)