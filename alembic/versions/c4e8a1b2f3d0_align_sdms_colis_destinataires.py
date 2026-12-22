from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "c4e8a1b2f3d0"
down_revision: Union[str, Sequence[str], None] = "91c2f4a8d7e1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("destinataires", sa.Column("user_id", sa.Integer(), nullable=True))
    op.create_unique_constraint(
        "uq_destinataires_user_id", "destinataires", ["user_id"]
    )
    op.create_foreign_key(
        "fk_destinataires_user_id_users",
        "destinataires",
        "users",
        ["user_id"],
        ["id"],
    )

    op.add_column(
        "colis",
        sa.Column("ville_destination", sa.String(length=100), nullable=True),
    )
    op.execute(
        """
        UPDATE colis
        SET ville_destination = COALESCE(
            (SELECT z.nom FROM zones z WHERE z.id = colis.zone_id),
            'Non spécifiée'
        )
        WHERE ville_destination IS NULL
        """
    )
    op.alter_column(
        "colis",
        "ville_destination",
        existing_type=sa.String(length=100),
        nullable=False,
    )
    op.create_index(
        op.f("ix_colis_ville_destination"),
        "colis",
        ["ville_destination"],
        unique=False,
    )

    op.add_column(
        "colis",
        sa.Column("preuve_livraison", sa.String(length=255), nullable=True),
    )
    op.alter_column(
        "colis",
        "poids",
        existing_type=sa.Integer(),
        type_=sa.Float(),
        postgresql_using="poids::double precision",
        existing_nullable=False,
    )
    op.create_check_constraint(
        "ck_colis_poids_positive", "colis", "poids > 0"
    )

    op.execute(
        "CREATE TYPE statut_enum_v2 AS ENUM ('cree', 'collecte', 'en_stock', 'en_transit', 'livre')"
    )
    op.execute("ALTER TABLE colis ALTER COLUMN statut DROP DEFAULT")
    op.execute(
        """
        ALTER TABLE colis
        ALTER COLUMN statut TYPE statut_enum_v2
        USING (
            CASE statut::text
                WHEN 'CREATION' THEN 'cree'
                WHEN 'COLLECTE' THEN 'collecte'
                WHEN 'STOCKAGE' THEN 'en_stock'
                WHEN 'TRANSIT' THEN 'en_transit'
                WHEN 'LIVRAISON' THEN 'livre'
                ELSE 'cree'
            END
        )::statut_enum_v2
        """
    )
    op.execute(
        """
        ALTER TABLE historique_livraison
        ALTER COLUMN statut TYPE statut_enum_v2
        USING (
            CASE statut::text
                WHEN 'CREATION' THEN 'cree'
                WHEN 'COLLECTE' THEN 'collecte'
                WHEN 'STOCKAGE' THEN 'en_stock'
                WHEN 'TRANSIT' THEN 'en_transit'
                WHEN 'LIVRAISON' THEN 'livre'
                ELSE 'cree'
            END
        )::statut_enum_v2
        """
    )
    op.execute("DROP TYPE statut_enum")
    op.execute("ALTER TYPE statut_enum_v2 RENAME TO statut_enum")
    op.execute("ALTER TABLE colis ALTER COLUMN statut SET DEFAULT 'cree'")

    op.execute(
        "CREATE TYPE priorite_enum_v2 AS ENUM ('basse', 'normale', 'haute')"
    )
    op.execute("ALTER TABLE colis ALTER COLUMN priorite DROP DEFAULT")
    op.execute(
        """
        ALTER TABLE colis
        ALTER COLUMN priorite TYPE priorite_enum_v2
        USING (
            CASE priorite::text
                WHEN 'moyenne' THEN 'normale'
                ELSE priorite::text
            END
        )::priorite_enum_v2
        """
    )
    op.execute("DROP TYPE priorite_enum")
    op.execute("ALTER TYPE priorite_enum_v2 RENAME TO priorite_enum")
    op.execute("ALTER TABLE colis ALTER COLUMN priorite SET DEFAULT 'normale'")


def downgrade() -> None:
    op.execute(
        "CREATE TYPE priorite_enum_v1 AS ENUM ('basse', 'moyenne', 'haute')"
    )
    op.execute("ALTER TABLE colis ALTER COLUMN priorite DROP DEFAULT")
    op.execute(
        """
        ALTER TABLE colis
        ALTER COLUMN priorite TYPE priorite_enum_v1
        USING (
            CASE priorite::text
                WHEN 'normale' THEN 'moyenne'
                ELSE priorite::text
            END
        )::priorite_enum_v1
        """
    )
    op.execute("DROP TYPE priorite_enum")
    op.execute("ALTER TYPE priorite_enum_v1 RENAME TO priorite_enum")

    op.execute(
        "CREATE TYPE statut_enum_v1 AS ENUM ('CREATION', 'COLLECTE', 'STOCKAGE', 'TRANSIT', 'LIVRAISON')"
    )
    op.execute("ALTER TABLE colis ALTER COLUMN statut DROP DEFAULT")
    op.execute(
        """
        ALTER TABLE historique_livraison
        ALTER COLUMN statut TYPE statut_enum_v1
        USING (
            CASE statut::text
                WHEN 'cree' THEN 'CREATION'
                WHEN 'collecte' THEN 'COLLECTE'
                WHEN 'en_stock' THEN 'STOCKAGE'
                WHEN 'en_transit' THEN 'TRANSIT'
                WHEN 'livre' THEN 'LIVRAISON'
                ELSE 'CREATION'
            END
        )::statut_enum_v1
        """
    )
    op.execute(
        """
        ALTER TABLE colis
        ALTER COLUMN statut TYPE statut_enum_v1
        USING (
            CASE statut::text
                WHEN 'cree' THEN 'CREATION'
                WHEN 'collecte' THEN 'COLLECTE'
                WHEN 'en_stock' THEN 'STOCKAGE'
                WHEN 'en_transit' THEN 'TRANSIT'
                WHEN 'livre' THEN 'LIVRAISON'
                ELSE 'CREATION'
            END
        )::statut_enum_v1
        """
    )
    op.execute("DROP TYPE statut_enum")
    op.execute("ALTER TYPE statut_enum_v1 RENAME TO statut_enum")

    op.drop_constraint("ck_colis_poids_positive", "colis", type_="check")
    op.alter_column(
        "colis",
        "poids",
        existing_type=sa.Float(),
        type_=sa.Integer(),
        postgresql_using="ROUND(poids)::integer",
        existing_nullable=False,
    )
    op.drop_column("colis", "preuve_livraison")
    op.drop_index(op.f("ix_colis_ville_destination"), table_name="colis")
    op.drop_column("colis", "ville_destination")

    op.drop_constraint(
        "fk_destinataires_user_id_users", "destinataires", type_="foreignkey"
    )
    op.drop_constraint(
        "uq_destinataires_user_id", "destinataires", type_="unique"
    )
    op.drop_column("destinataires", "user_id")
