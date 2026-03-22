# Payment Processing System

A robust backend application for payment processing with Authorize.Net Sandbox API integration. This service supports core payment flows including purchase, refund, cancel, and authorize/capture operations.

## Features

- **Purchase**: Single-step auth+capture transactions
- **Authorize + Capture**: Two-step payment flow
- **Cancel/Void**: Cancel transactions before settlement
- **Refunds**: Full and partial refunds
- **JWT Authentication**: Secure API access
- **Transaction History**: Complete audit trail
- **Docker Support**: Easy deployment with Docker Compose

## Technology Stack

- **Framework**: FastAPI (Python 3.11+)
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Authentication**: JWT (python-jose)
- **Payment Gateway**: Authorize.Net SDK
- **Testing**: pytest with coverage reporting
- **Containerization**: Docker & Docker Compose

## Prerequisites

- Python 3.11+
- PostgreSQL 15+
- Docker & Docker Compose (optional)
- Authorize.Net Sandbox Account

## Quick Start with Docker

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd payment-processing-system
   ```

2. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your Authorize.Net sandbox credentials
   ```

3. **Start the application**
   ```bash
   docker-compose up -d
   ```

4. **Access the API**
   - API: http://localhost:8000
   - Swagger Docs: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

## Manual Setup

### 1. Create Virtual Environment

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` with your configuration:

```env
# Database
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/payment_db
DATABASE_URL_SYNC=postgresql://postgres:postgres@localhost:5432/payment_db

# JWT
JWT_SECRET_KEY=your-super-secret-key-change-in-production

# Authorize.Net Sandbox
AUTHORIZE_NET_API_LOGIN_ID=your_api_login_id
AUTHORIZE_NET_TRANSACTION_KEY=your_transaction_key
AUTHORIZE_NET_SANDBOX=true
```

### 4. Setup Database

```bash
# Start PostgreSQL (if not using Docker)
# Create database
createdb payment_db

# Run migrations
alembic upgrade head
```

### 5. Run the Application

```bash
uvicorn app.main:app --reload
```

## Authorize.Net Sandbox Setup

1. **Create Sandbox Account**
   - Go to https://developer.authorize.net/hello_world/sandbox.html
   - Sign up for a sandbox account

2. **Get API Credentials**
   - Log in to your sandbox account
   - Navigate to Account → Security Settings → API Credentials & Keys
   - Copy your API Login ID and Transaction Key

3. **Test Card Numbers**
   - Visa: `4111111111111111`
   - MasterCard: `5424000000000015`
   - American Express: `370000000000002`
   - Use any future expiration date (e.g., `1225`)
   - Use any 3-digit CVV (e.g., `123`)

## API Endpoints

### Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Register a new user |
| POST | `/api/v1/auth/login` | Login and get JWT token |
| GET | `/api/v1/auth/me` | Get current user info |

### Payments

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/payments/purchase` | Process purchase (auth+capture) |
| POST | `/api/v1/payments/authorize` | Authorize payment |
| POST | `/api/v1/payments/{order_id}/capture` | Capture authorized payment |
| POST | `/api/v1/payments/{order_id}/cancel` | Cancel/void transaction |

### Refunds

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/refunds/{order_id}` | Process refund |
| POST | `/api/v1/refunds/{order_id}/full` | Full refund |
| POST | `/api/v1/refunds/{order_id}/partial` | Partial refund |

### Orders & Transactions

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/orders` | List orders |
| GET | `/api/v1/orders/{order_id}` | Get order details |
| GET | `/api/v1/transactions` | List transactions |
| GET | `/api/v1/transactions/{transaction_id}` | Get transaction details |

## Testing

### Run Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/unit/test_payments.py

# Run with verbose output
pytest -v
```

### View Coverage Report

```bash
# Generate HTML coverage report
pytest --cov=app --cov-report=html

# Open htmlcov/index.html in browser
```

## Project Structure

See [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) for detailed project structure documentation.

## Architecture

See [Architecture.md](docs/Architecture.md) for system architecture and design documentation.

## API Specification

See [API-SPECIFICATION.yml](docs/API-SPECIFICATION.yml) for OpenAPI specification.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and ensure coverage
5. Submit a pull request

## License

MIT License - see LICENSE file for details.

