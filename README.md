# Food Order Backend

This is the backend for the Food Order application, built with **Django** and **Django REST Framework**.

## Prerequisites

- Python 3.8+
- SQLite (default) or PostgreSQL

## Installation

1.  **Clone the repository:**
    ```bash
    git clone <repository_url>
    cd food-order-backend
    ```

2.  **Create a virtual environment:**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows use `venv\Scripts\activate`
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Run migrations:**
    ```bash
    python manage.py migrate
    ```

5.  **Create a superuser (optional):**
    ```bash
    python manage.py createsuperuser
    ```

6.  **Run the server:**
    ```bash
    python manage.py runserver
    ```

    The API will be available at `http://localhost:8000/`.

## API Documentation

-   **Admin Panel:** `http://localhost:8000/admin/`
-   **API Root:** `http://localhost:8000/api/`

### Key Endpoints

-   `/api/tables/`: Manage restaurant tables.
-   `/api/sessions/`: Manage order sessions.
-   `/api/items/`: Manage menu items.
-   `/api/payments/`: Handle payments and checkout.

## Project Structure

-   `apps/`: Contains Django apps (orders, tables, etc.).
-   `config/`: Project configuration settings.
