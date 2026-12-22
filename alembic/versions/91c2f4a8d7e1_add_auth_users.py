from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "91c2f4a8d7e1"
down_revision: Union[str, Sequence[str], None] = "5e041202d724"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nom", sa.String(length=100), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("role", sa.String(length=20), nullable=False),
        sa.Column(
            "is_active",
            sa.Boolean(),
            server_default=sa.text("true"),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "role IN ('admin', 'client', 'livreur', 'destinataire')",
            name="ck_users_role",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
    )
    op.create_index(op.f("ix_users_id"), "users", ["id"], unique=False)
    op.add_column("clients", sa.Column("user_id", sa.Integer(), nullable=True))
    op.create_unique_constraint("uq_clients_user_id", "clients", ["user_id"])
    op.create_foreign_key(
        "fk_clients_user_id_users",
        "clients",
        "users",
        ["user_id"],
        ["id"],
    )
    op.add_column("livreurs", sa.Column("user_id", sa.Integer(), nullable=True))
    op.create_unique_constraint("uq_livreurs_user_id", "livreurs", ["user_id"])
    op.create_foreign_key(
        "fk_livreurs_user_id_users",
        "livreurs",
        "users",
        ["user_id"],
        ["id"],
    )


def downgrade() -> None:
    op.drop_constraint("fk_livreurs_user_id_users", "livreurs", type_="foreignkey")
    op.drop_constraint("uq_livreurs_user_id", "livreurs", type_="unique")
    op.drop_column("livreurs", "user_id")
    op.drop_constraint("fk_clients_user_id_users", "clients", type_="foreignkey")
    op.drop_constraint("uq_clients_user_id", "clients", type_="unique")
    op.drop_column("clients", "user_id")
    op.drop_index(op.f("ix_users_id"), table_name="users")
    op.drop_table("users")
