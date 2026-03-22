"""Initial migration - create users, orders, and transactions tables

Revision ID: 001_initial
Revises: 
Create Date: 2026-03-19

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '001_initial'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create users table
    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('email', sa.String(255), nullable=False, unique=True, index=True),
        sa.Column('hashed_password', sa.String(255), nullable=False),
        sa.Column('full_name', sa.String(255), nullable=True),
        sa.Column('is_active', sa.Boolean(), default=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.func.now(), onupdate=sa.func.now()),
    )
    
    # Create order status enum
    order_status_enum = postgresql.ENUM(
        'pending', 'authorized', 'completed', 'cancelled', 
        'refunded', 'partially_refunded', 'failed',
        name='orderstatus'
    )
    order_status_enum.create(op.get_bind())
    
    # Create orders table
    op.create_table(
        'orders',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('amount', sa.Numeric(10, 2), nullable=False),
        sa.Column('currency', sa.String(3), default='USD', nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('status', order_status_enum, default='pending', nullable=False),
        sa.Column('refunded_amount', sa.Numeric(10, 2), default=0),
        sa.Column('authorize_net_transaction_id', sa.String(50), nullable=True, index=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.func.now(), onupdate=sa.func.now()),
    )
    
    # Create transaction type enum
    transaction_type_enum = postgresql.ENUM(
        'authorize', 'capture', 'purchase', 'void', 'refund',
        name='transactiontype'
    )
    transaction_type_enum.create(op.get_bind())
    
    # Create transaction status enum
    transaction_status_enum = postgresql.ENUM(
        'success', 'failure', 'pending', 'declined', 'error',
        name='transactionstatus'
    )
    transaction_status_enum.create(op.get_bind())
    
    # Create transactions table
    op.create_table(
        'transactions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('order_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('orders.id'), nullable=False),
        sa.Column('authorize_net_transaction_id', sa.String(50), nullable=True, index=True),
        sa.Column('transaction_type', transaction_type_enum, nullable=False),
        sa.Column('amount', sa.Numeric(10, 2), nullable=False),
        sa.Column('status', transaction_status_enum, default='pending', nullable=False),
        sa.Column('response_code', sa.String(10), nullable=True),
        sa.Column('response_message', sa.Text(), nullable=True),
        sa.Column('auth_code', sa.String(20), nullable=True),
        sa.Column('avs_result_code', sa.String(10), nullable=True),
        sa.Column('cvv_result_code', sa.String(10), nullable=True),
        sa.Column('error_code', sa.String(20), nullable=True),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('raw_response', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now()),
    )


def downgrade() -> None:
    # Drop tables
    op.drop_table('transactions')
    op.drop_table('orders')
    op.drop_table('users')
    
    # Drop enums
    op.execute('DROP TYPE IF EXISTS transactionstatus')
    op.execute('DROP TYPE IF EXISTS transactiontype')
    op.execute('DROP TYPE IF EXISTS orderstatus')

