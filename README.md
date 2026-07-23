# Library Management API

A simple FastAPI-based library management system for managing books, browsing inventory, and tracking basic library statistics.

## Features

- Create, read, update, and delete books
- Search and filter books by title, author, category, price, and copies
- Paginate book listings
- View inventory summaries and statistics
- Borrow and return books
- Interactive API documentation via Swagger UI

## Project Structure

- `app/app.py` - FastAPI application and API routes
- `main.py` - Startup script for running the server
- `pyproject.toml` - Project dependencies and metadata

## Requirements

- Python 3.12+
- FastAPI
- Uvicorn

## Installation

1. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Install dependencies:

   ```bash
    uv init .
   ```

## Running the API

Start the server with:

```bash
uv run python main.py
```

The API will be available at:

- http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs

## Main Endpoints

### Books

- `GET /books` - List all books with optional filters, search, sorting, and pagination
- `GET /books/{book_id}` - Get a specific book
- `POST /books` - Create a new book
- `PUT /books/{book_id}` - Update a book
- `PATCH /books/{book_id}` - Partially update a book
- `DELETE /books/{book_id}` - Delete a book

### Inventory Actions

- `POST /books/{book_id}/borrow` - Borrow a book
- `POST /books/{book_id}/return` - Return a book

### Statistics

- `GET /books/count` - Total number of books
- `GET /books/cheapest` - Cheapest book
- `GET /books/most-expensive` - Most expensive book
- `GET /books/average-price` - Average book price
- `GET /books/inventory-value` - Total inventory value
- `GET /books/out-of-stock` - Books with zero copies
- `GET /books/categories` - All available categories
- `GET /books/statistics` - Overall inventory statistics

## Example

A sample request to list books:

```bash
curl http://127.0.0.1:8000/books
```

## Notes

This project uses an in-memory book store, so data will reset when the server restarts.
