from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.exceptions import register_exception_handlers
from app.modules.auth.router import router as auth_router
from app.modules.chatbot.router import router as chatbot_router
from app.modules.clients.router import router as clients_router
from app.modules.colis.router import router as colis_router
from app.modules.destinataires.router import router as destinataires_router
from app.modules.historique.router import router as historique_router
from app.modules.livreurs.router import router as livreurs_router
from app.modules.zones.router import router as zones_router

app = FastAPI(title="TawsilTech-AI - SDMS")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)
app.include_router(auth_router)
app.include_router(chatbot_router)
app.include_router(clients_router)
app.include_router(destinataires_router)
app.include_router(colis_router)
app.include_router(historique_router)
app.include_router(zones_router)
app.include_router(livreurs_router)
