# Food Order Backend

Backend API cho hệ thống order món ăn, xây dựng với Django REST Framework.

## Tech Stack

- **Django 4.2** - Web framework
- **Django REST Framework** - REST API
- **PostgreSQL** - Database
- **Redis** - Caching
- **Docker** - Containerization

## Features

- 🔐 User management (Admin/Staff roles)
- 🪑 Table management with merge support
- 🍽️ Menu items management (Food/Drink/Extra)
- 📝 Flexible order management with notes
- 💰 Multiple payment options (Total/Split/Partial)
- 📊 Revenue reports and analytics
- ⚡ Redis caching for performance

## Project Structure

```
backend/
├─ apps/
│  ├─ users/          # User management
│  ├─ tables/         # Table management
│  ├─ items/          # Menu items
│  ├─ orders/         # Order sessions, batches, items
│  ├─ payments/       # Payment processing
│  └─ reports/        # Revenue reports
├─ config/            # Django settings
├─ requirements.txt
├─ manage.py
└─ Dockerfile
```

## Quick Start

### With Docker (Recommended)

1. Clone the repository:
```bash
git clone <backend-repo-url>
cd food-order-backend
```

2. Create `.env` file:
```bash
cp .env.example .env
```

3. Start services:
```bash
docker-compose up -d
```

4. Run migrations:
```bash
docker-compose exec backend python manage.py migrate
```

5. Create superuser:
```bash
docker-compose exec backend python manage.py createsuperuser
```

6. Access API at http://localhost:8000/api

### Local Development

1. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables in `.env`

4. Run migrations:
```bash
python manage.py migrate
```

5. Start development server:
```bash
python manage.py runserver
```

## API Endpoints

### Authentication & Users
- `GET /api/users/` - List users
- `POST /api/users/` - Create user
- `GET /api/users/{id}/` - Get user details
- `PATCH /api/users/{id}/` - Update user

### Tables
- `GET /api/tables/` - List tables
- `POST /api/tables/` - Create table
- `PATCH /api/tables/{id}/` - Update table
- `POST /api/tables/merge/` - Merge tables

### Menu Items
- `GET /api/items/` - List items (filter by type)
- `POST /api/items/` - Create item
- `PATCH /api/items/{id}/` - Update item

### Orders
- `POST /api/sessions/sessions/open/` - Open new session
- `GET /api/sessions/sessions/{id}/` - Get session details
- `POST /api/sessions/sessions/{id}/add_batch/` - Add order batch
- `POST /api/sessions/batches/{id}/add_item/` - Add item to batch
- `PATCH /api/sessions/items/{id}/` - Update order item
- `POST /api/sessions/items/{id}/cancel/` - Cancel item
- `POST /api/sessions/items/{id}/replace/` - Replace item

### Payments
- `POST /api/payments/checkout_total/` - Total checkout
- `POST /api/payments/checkout_partial/` - Partial payment

### Reports
- `GET /api/reports/revenue/by-date/` - Revenue by date range
- `GET /api/reports/revenue/by-item/` - Revenue by item type

## Environment Variables

```env
# Database
POSTGRES_DB=food_order_db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_password
POSTGRES_HOST=db
POSTGRES_PORT=5432

# Django
DJANGO_SECRET_KEY=your-secret-key
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1

# Redis
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_DB=0

# CORS
CORS_ALLOWED_ORIGINS=http://localhost:3000
```

## Database Models

### Core Models
- **User**: Staff and admin users
- **Table**: Restaurant tables
- **Item**: Menu items (food/drink/extra)
- **OrderGroup**: Merged table groups
- **OrderSession**: Customer visit to table
- **OrderBatch**: Each time customer orders
- **OrderItem**: Individual items with notes and status
- **Payment**: Payment records

## Business Logic

### Order Status Flow
- Items have status: ACTIVE, CANCELLED, REPLACED, REFUNDED
- Soft delete approach - no hard deletes
- Full audit trail maintained

### Payment Flow
- Total payment: Closes session immediately
- Partial payment: Session remains open until total paid >= total amount
- Supports both CASH and TRANSFER methods

## Testing

```bash
# Run all tests
python manage.py test

# Run specific app tests
python manage.py test apps.orders
```

## Admin Panel

Access Django admin at http://localhost:8000/admin

Features:
- User management
- Table management
- Menu items CRUD
- View orders and payments
- Inline editing for order batches and items

## License

MIT
