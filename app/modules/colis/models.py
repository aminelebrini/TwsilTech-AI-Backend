from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    func,
)
from sqlalchemy.orm import relationship

from app.core.database import Base


class Colis(Base):
    __tablename__ = "colis"
    __table_args__ = (
        CheckConstraint("poids > 0", name="ck_colis_poids_positive"),
    )

    id = Column(Integer, primary_key=True, index=True)
    description = Column(String, nullable=False)
    numero_suivi = Column(String(50), unique=True, index=True, nullable=False)
    poids = Column(Float, nullable=False)
    statut = Column(
        Enum("cree", "collecte", "en_stock", "en_transit", "livre", name="statut_enum"),
        nullable=False,
        default="cree",
    )
    priorite = Column(
        Enum("basse", "normale", "haute", name="priorite_enum"),
        nullable=False,
        default="normale",
    )
    ville_destination = Column(String(100), nullable=False, index=True)
    preuve_livraison = Column(String(255), nullable=True)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)
    client = relationship("Client", back_populates="colis")
    destinataire_id = Column(Integer, ForeignKey("destinataires.id"), nullable=False)
    destinataire = relationship("Destinataire", back_populates="colis")
    livreur_id = Column(Integer, ForeignKey("livreurs.id"), nullable=True)
    livreur = relationship("Livreur", back_populates="colis")
    zone_id = Column(Integer, ForeignKey("zones.id"), nullable=False)
    zone = relationship("Zone", back_populates="colis")
    date_creation = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    date_modification = Column(
        DateTime(timezone=True), onupdate=func.now(), nullable=True
    )
    historiques = relationship(
        "HistoriqueLivraison",
        back_populates="colis",
        cascade="all, delete-orphan",
        order_by="HistoriqueLivraison.date_statut",
    )
