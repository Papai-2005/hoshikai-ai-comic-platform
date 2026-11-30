
"""add generated comic chapter persistence

Revision ID: c4f82a91d630
Revises: a78b002d0789
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "c4f82a91d630"
down_revision: Union[str, Sequence[str], None] = "a78b002d0789"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "generated_comic_chapters",

        sa.Column(
            "id",
            sa.Uuid(),
            nullable=False,
        ),

        sa.Column(
            "storyline_id",
            sa.Uuid(),
            nullable=False,
        ),

        sa.Column(
            "chapter_plan_id",
            sa.Uuid(),
            nullable=True,
        ),

        sa.Column(
            "chapter_number",
            sa.Integer(),
            nullable=False,
        ),

        sa.Column(
            "status",
            sa.String(length=30),
            nullable=False,
            server_default="completed",
        ),

        sa.Column(
            "total_panels",
            sa.Integer(),
            nullable=False,
        ),

        sa.Column(
            "total_pages",
            sa.Integer(),
            nullable=False,
        ),

        sa.Column(
            "panels_data",
            sa.JSON(),
            nullable=False,
        ),

        sa.Column(
            "pages_data",
            sa.JSON(),
            nullable=False,
        ),

        sa.Column(
            "request_data",
            sa.JSON(),
            nullable=False,
        ),

        sa.Column(
            "pdf_path",
            sa.String(length=1000),
            nullable=False,
        ),

        sa.Column(
            "provider",
            sa.String(length=50),
            nullable=False,
        ),

        sa.Column(
            "model",
            sa.String(length=100),
            nullable=False,
        ),

        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),

        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),

        sa.CheckConstraint(
            "chapter_number >= 1",
            name="check_generated_comic_chapter_number",
        ),

        sa.ForeignKeyConstraint(
            ["chapter_plan_id"],
            ["generated_chapter_plans.id"],
            ondelete="SET NULL",
        ),

        sa.ForeignKeyConstraint(
            ["storyline_id"],
            ["generated_storylines.id"],
            ondelete="CASCADE",
        ),

        sa.PrimaryKeyConstraint("id"),

        sa.UniqueConstraint(
            "storyline_id",
            "chapter_number",
            name="uq_generated_comic_chapter_storyline_number",
        ),
    )

    op.create_index(
        "ix_generated_comic_chapters_storyline_id",
        "generated_comic_chapters",
        ["storyline_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        "ix_generated_comic_chapters_storyline_id",
        table_name="generated_comic_chapters",
    )

    op.drop_table("generated_comic_chapters")
