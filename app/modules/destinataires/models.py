from sqlalchemy import String, Text, Column, Integer
from sqlalchemy.orm import relationship
from app.core.database import Base


class Destinataire(Base):
    __tablename__ = "destinataires"

    id = Column(Integer, primary_key=True, index=True)
    nom = Column(String, nullable=False)
    prenom = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    telephone = Column(String, unique=True, nullable=False)
    adresse = Column(Text, nullable=False)
    colis = relationship("Colis", back_populates="destinataire")