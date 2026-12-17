from sqlalchemy import Column, Integer, String, ForeignKey , Enum , DateTime, func
from sqlalchemy.orm import relationship
from app.core.database import Base

class Colis(Base):
    __tablename__ = "colis"

    id = Column(Integer, primary_key=True, index=True)
    description = Column(String, nullable=False)
    numero_suivi = Column(String(50), unique=True, index=True, nullable=False)
    poids = Column(Integer, nullable=False)
    statut = Column(
        Enum("CREATION", "COLLECTE", "STOCKAGE", "TRANSIT", "LIVRAISON", name="statut_enum"),
        nullable=False,
        default="CREATION",
    )
    priorite = Column(Enum("basse", "moyenne", "haute", name="priorite_enum"), nullable=False, default="moyenne")
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)
    client = relationship("Client", back_populates="colis")
    destinataire_id = Column(Integer, ForeignKey("destinataires.id"), nullable=False)
    destinataire = relationship("Destinataire", back_populates="colis")
    livreur_id = Column(Integer, ForeignKey("livreurs.id"), nullable=True)
    livreur = relationship("Livreur", back_populates="colis")
    zone_id = Column(Integer, ForeignKey("zones.id"), nullable=False)
    zone = relationship("Zone", back_populates="colis")
    date_creation = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    date_modification = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)
    historiques = relationship(
        "HistoriqueLivraison",
        back_populates="colis",
        cascade="all, delete-orphan",
        order_by="HistoriqueLivraison.date_statut",
    )