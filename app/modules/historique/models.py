from datetime import datetime
from typing import Optional
from sqlalchemy import DateTime, Enum, ForeignKey, Text, func , Column, Integer
from sqlalchemy.orm import relationship
from app.core.database import Base

class HistoriqueLivraison(Base):
    __tablename__ = "historique_livraison"

    id = Column(Integer, primary_key=True, index=True)
    colis_id = Column(Integer, ForeignKey("colis.id"), nullable=False)
    colis = relationship("Colis", back_populates="historiques")
    statut = Column(
        Enum("CREATION", "COLLECTE", "STOCKAGE", "TRANSIT", "LIVRAISON", name="statut_enum"),
        nullable=False
    )
    date_statut = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    commentaire = Column(Text, nullable=True)
    data_creation = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
