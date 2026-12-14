# Python + FastAPI Backend Development Internship

Backend API implementations built using FastAPI, Pydantic, and JWT authentication.

## Project Files
- **`task1_bookstore.py`** — Asynchronous CRUD REST API for managing a book catalog with Pydantic request validation, genre query filtering, proper HTTP status codes, and interactive Swagger docs (`/docs`).
- **`task2_auth.py`** — User registration and OAuth2 login service using `bcrypt` password hashing, signed JWT tokens (`python-jose`), and role-based access control (`Depends`).

## Local Setup & Running

1. Install dependencies:
   ```bash
   pip install fastapi uvicorn pydantic python-jose passlib bcrypt python-multipart