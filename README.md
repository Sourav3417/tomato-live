# Tomato Live – Order Dispatch & Tracking API

A backend MVP built with FastAPI and PostgreSQL for managing users, delivery riders, and orders.

## Features

- User registration and login
- JWT-based authentication
- User profile endpoint
- Rider creation and management
- Rider availability updates
- Order creation and retrieval
- Order status updates
- Order cancellation
- PostgreSQL database integration

## Tech Stack

- Python
- FastAPI
- SQLAlchemy
- PostgreSQL (Neon)
- Pydantic
- JWT Authentication
- Pytest

## Project Structure

```text
tomato-live/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── auth.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   └── init_db.py
├── tests/
│   └── test_api.py
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup Instructions

1. Clone the repository.
2. Create and activate a virtual environment.
3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Create a `.env` file with:

```env
DATABASE_URL=your_database_url
SECRET_KEY=your_secret_key
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

5. Start the application:

```bash
uvicorn app.main:app --reload
```

## API Documentation

After starting the server, open:

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## Run Tests

```bash
python -m pytest -v
```

## Project Status

This is a backend MVP developed for learning and demonstration purposes. It is not yet production-ready.





