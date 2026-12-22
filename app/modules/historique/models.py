from sqlalchemy import Column, DateTime, Enum, ForeignKey, Integer, Text, func
from sqlalchemy.orm import relationship

from app.core.database import Base


class HistoriqueLivraison(Base):
    __tablename__ = "historique_livraison"

    id = Column(Integer, primary_key=True, index=True)
    colis_id = Column(Integer, ForeignKey("colis.id"), nullable=False)
    colis = relationship("Colis", back_populates="historiques")
    statut = Column(
        Enum("cree", "collecte", "en_stock", "en_transit", "livre", name="statut_enum"),
        nullable=False,
    )
    date_statut = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    commentaire = Column(Text, nullable=True)
    data_creation = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
