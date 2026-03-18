"""initial schema

Revision ID: 001
Revises:
Create Date: 2024-01-01 00:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Enable TimescaleDB extension
    op.execute("CREATE EXTENSION IF NOT EXISTS timescaledb")

    # Categories
    op.create_table(
        "categories",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("slug", sa.String(50), unique=True, nullable=False),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("icon", sa.String(50)),
        sa.Column("sort_order", sa.Integer(), default=0),
    )

    # Products
    op.create_table(
        "products",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("category_id", sa.Integer(), sa.ForeignKey("categories.id"), nullable=False),
        sa.Column("brand", sa.String(50), nullable=False),
        sa.Column("model", sa.String(200), nullable=False),
        sa.Column("series", sa.String(100)),
        sa.Column("search_keywords", postgresql.ARRAY(sa.Text())),
        sa.Column("spec_json", postgresql.JSONB()),
        sa.Column("reference_price", sa.Integer()),
        sa.Column("is_active", sa.Boolean(), default=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint("category_id", "brand", "model"),
    )
    op.create_index("idx_products_category", "products", ["category_id"])
    op.create_index("idx_products_search", "products", ["search_keywords"], postgresql_using="gin")

    # Listings
    op.create_table(
        "listings",
        sa.Column("id", sa.BigInteger(), primary_key=True),
        sa.Column("xianyu_id", sa.String(50), unique=True),
        sa.Column("product_id", sa.Integer(), sa.ForeignKey("products.id")),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("price", sa.Integer(), nullable=False),
        sa.Column("condition", sa.String(20)),
        sa.Column("description", sa.Text()),
        sa.Column("seller_id", sa.String(50)),
        sa.Column("location", sa.String(100)),
        sa.Column("images", postgresql.ARRAY(sa.Text())),
        sa.Column("raw_data", postgresql.JSONB()),
        sa.Column("is_sold", sa.Boolean(), default=False),
        sa.Column("first_seen_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("last_seen_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("idx_listings_product", "listings", ["product_id"])
    op.create_index("idx_listings_time", "listings", ["first_seen_at"])

    # Price Snapshots (TimescaleDB hypertable)
    op.create_table(
        "price_snapshots",
        sa.Column("time", sa.DateTime(timezone=True), nullable=False),
        sa.Column("product_id", sa.Integer(), nullable=False),
        sa.Column("avg_price", sa.Integer()),
        sa.Column("median_price", sa.Integer()),
        sa.Column("min_price", sa.Integer()),
        sa.Column("max_price", sa.Integer()),
        sa.Column("p25_price", sa.Integer()),
        sa.Column("p75_price", sa.Integer()),
        sa.Column("listing_count", sa.Integer()),
        sa.Column("new_listing_count", sa.Integer()),
        sa.Column("sold_count", sa.Integer()),
    )
    op.create_index("idx_snapshots_product_time", "price_snapshots", ["product_id", sa.text("time DESC")])

    # Convert to hypertable
    op.execute("SELECT create_hypertable('price_snapshots', 'time')")


def downgrade() -> None:
    op.drop_table("price_snapshots")
    op.drop_table("listings")
    op.drop_table("products")
    op.drop_table("categories")
