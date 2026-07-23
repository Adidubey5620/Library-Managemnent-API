from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()


class BookCreate(BaseModel):
    title: str
    author: str
    category: str
    price: int
    copies: int

class BookResponse(BaseModel):
    id: int
    title: str
    author: str
    category: str
    price: int
    copies: int

class BookUpdate(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    category: Optional[str] = None
    price: Optional[int] = None
    copies: Optional[int] = None


books = {
    1: {
        "title": "Atomic Habits",
        "author": "James Clear",
        "category": "Self Help",
        "price": 599,
        "copies": 8
    },
    2: {
        "title": "Deep Work",
        "author": "Cal Newport",
        "category": "Productivity",
        "price": 699,
        "copies": 5
    },
    3: {
        "title": "Clean Code",
        "author": "Robert C. Martin",
        "category": "Programming",
        "price": 999,
        "copies": 10
    }
}


# @app.get("/books", response_model=list[BookResponse])
# def get_all_books():

#     result = []

#     for book_id, book in books.items():
#         result.append(
#             {
#                 "id": book_id,
#                 **book
#             }
#         )

#     return result


def validate_book(title: str, author: str, category: str, price: int, copies: int):

    if not title.strip():
        raise HTTPException(
            status_code=400,
            detail="Book Title required"
        )

    if not author.strip():
        raise HTTPException(
            status_code=400,
            detail="Book Author required"
        )

    if not category.strip():
        raise HTTPException(
            status_code=400,
            detail="Book Category required"
        )

    if price <= 0:
        raise HTTPException(
            status_code=400,
            detail="Book Price must be greater than 0"
        )

    if copies <= 0:
        raise HTTPException(
            status_code=400,
            detail="Book Copies must be greater than 0"
        )



@app.get("/books", response_model=list[BookResponse], status_code=200)
def get_all_books(
    category: Optional[str] = None,
    author: Optional[str] = None,
    min_price: Optional[int] = None,
    max_price: Optional[int] = None,
    min_copies: Optional[int] = None,

    search: Optional[str] = None,

    sort_by: Optional[str] = None,
    order: str = "asc",

    page: int = 1,
    limit: int = 5
):

    # Pagination of books
    if page < 1:
        raise HTTPException(
            status_code = 400,
            detail="Page must be greater than 0"
    )

    if limit < 1:
        raise HTTPException(
            status_code = 400,
            detail="Limit must be atleast 1"
        )

    result = []

    # Filtering books

    for book_id, book in books.items():


        # Category Filter
        if category is not None:
            if book["category"].lower() != category.lower():
                continue

        # Author Filter
        if author is not None:
            if book["author"].lower()!= author.lower():
                continue

        # min price
        if min_price is not None:
            if book["price"] < min_price:
                continue

        # max price
        if max_price is not None:
            if book["price"] > max_price:
                continue

        # min copies
        if min_copies is not None:
            if book["copies"] < min_copies:
                continue

        
        # Search by title
        if search is not None:
            if search.lower() not in book["title"].lower():
                continue

        result.append(
            {
                "id": book_id,
                **book
            }
        )

        # Sorting

    if sort_by is not None:
        if sort_by not in ["title", "author", "category", "price", "copies"]:
            raise HTTPException(status_code=400, detail="Invalid sort field")

        reverse = order.lower() == "desc"

        result.sort(
            key=lambda book: book[sort_by],
            reverse=reverse
        )

    start = (page - 1) * limit
    end = start + limit

    return result[start:end]

@app.post("/books")
def create_book(book: BookCreate):

    validate_book(
        book.title, 
        book.author, 
        book.category, 
        book.price, 
        book.copies
    )

    new_book = max(books.keys()) + 1

    books[new_book] = {
        "title": book.title,
        "author": book.author,
        "category": book.category,
        "price": book.price,
        "copies": book.copies
    }

    return {
        "id": new_book,
        **books[new_book]
    }

@app.get("/books/count")
def get_books_count():
    if not books:
        raise HTTPException(
            status_code=404,
            detail="No books available"
    )
    return {
        "total_books": len(books)
    }


@app.get("/books/cheapest", response_model=BookResponse)
def get_cheapest_book():
    book_id = min(books, key=lambda id: books[id]["price"])
    return {
        "id": book_id,
        **books[book_id]
    }

@app.get("/books/most-expensive", response_model=BookResponse)
def get_most_expensive_book():
    book_id = max(books, key=lambda id: books[id]["price"])
    return {
        "id": book_id,
        **books[book_id]
    }

@app.get("/books/average-price")
def get_average_price():

    if not books:
        raise HTTPException(
            status_code=404,
            detail="No books available"
        )
    total_price = sum(book["price"] for book in books.values())
    average_price = total_price / len(books)
    return {
        "average_price": average_price
    }


@app.get ("/books/inventory-value")
def get_inventory_value():
    if not books:
        raise HTTPException(
            status_code=400,
            detail="No books available"
        )
    total_value = sum(book["price"] * book["copies"] for book in books.values())

    return{
        "inventory_value": total_value
    }

@app.get("/books/out-of-stock")
def get_out_of_stock_books():

    result = []

    for book_id, book in books.items():

        if book["copies"] == 0:

            result.append(
                {
                    "id": book_id,
                    **book
                }
            )

    return result

@app.get("/books/categories")
def get_categories():
    categories = set()

    for book in books.values():
        categories.add(book["category"])

    return {
        "categories": list(categories)
    }



@app.get("/books/statistics")
def get_statistics():

    if not books:

        raise HTTPException(
            status_code=404,
            detail="No books available"
        )

    total_books = len(books)

    total_categories = len(
        set(book["category"] for book in books.values())
    )

    total_price = sum(
        book["price"]
        for book in books.values()
    )

    average_price = total_price / total_books

    highest_price = max(
        book["price"]
        for book in books.values()
    )

    lowest_price = min(
        book["price"]
        for book in books.values()
    )

    total_copies = sum(
        book["copies"]
        for book in books.values()
    )

    inventory_value = sum(
        book["price"] * book["copies"]
        for book in books.values()
    )

    return {
        "total_books": total_books,
        "total_categories": total_categories,
        "average_price": average_price,
        "highest_price": highest_price,
        "lowest_price": lowest_price,
        "total_copies": total_copies,
        "inventory_value": inventory_value
    }

@app.get("/books/{book_id}", response_model=BookResponse)
def get_book(book_id: int):

    
    if book_id not in books:
        raise HTTPException(
            status_code=400,
            detail="Book not found"
        )

    return{
        "id": book_id,
        **books[book_id]
    }




@app.put("/books/{book_id}")
def update_book(book_id: int, book: BookUpdate):
    if book_id not in books:
        raise HTTPException(status_code=404, detail="Book not found")

    updates = book.model_dump(exclude_unset=True)

    books[book_id].update(updates)

    return {
        "id": book_id,
        **books[book_id]
    }

@app.patch("/books/{book_id}", response_model=BookResponse)
def patch_book(book_id: int, book: BookUpdate):

    if book_id not in books:
        raise HTTPException(
            status_code=400,
            detail="Book not found"
        )

    if (
        book.title is None and 
        book.author is None and 
        book.category is None and 
        book.price is None and 
        book.copies is None
    ):
        raise HTTPException(
            status_code=400,
            detail="At least one field must be updated"
        )

    def validate_title(title: str):
        if not title.strip():
            raise HTTPException(status_code=400, detail="Book title required")

        books[book_id]["title"] = book.title

    def validate_author(author: str):
        if not author.strip():
            raise HTTPException(status_code=400, detail="Book author required")

        books[book_id]["author"] = book.author


    def validate_category(category: str):
        if not category.strip():
            raise HTTPException(status_code=400, detail="Book category required")
        books[book_id]["category"] = book.category

    def validate_price(price: int):
        if price <= 0:
            raise HTTPException(status_code=400, detail="Price must be greater than 0")
        books[book_id]["price"] = book.price

    def validate_copies(copies: int):
        if copies <= 0:
            raise HTTPException(status_code=400, detail="Copies must be greater than 0")
        books[book_id]["copies"] = book.copies
    
    return {
        "id": book_id,
        **books[book_id]
    }


@app.delete("/books/{book_id}")
def delete_books(book_id: int):
    if book_id not in books:
        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )
    deleted_book = books.pop(book_id)
    
    return {
        "message": "Book deleted successfully",
        "books": {
            "book_id": book_id,
            **deleted_book
        }
    }


@app.post(
    "/books/{book_id}/borrow",
    response_model=BookResponse
)
def borrow_book(book_id: int):

    if book_id not in books:

        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )

    if books[book_id]["copies"] == 0:

        raise HTTPException(
            status_code=400,
            detail="Book not available"
        )

    books[book_id]["copies"] -= 1

    return {
        "id": book_id,
        **books[book_id]
    }

@app.post(
    "/books/{book_id}/borrow",
    response_model=BookResponse
)
def borrow_book(book_id: int):

    if book_id not in books:

        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )

    if books[book_id]["copies"] == 0:

        raise HTTPException(
            status_code=400,
            detail="Book not available"
        )

    books[book_id]["copies"] -= 1

    return {
        "id": book_id,
        **books[book_id]
    }

@app.post(
    "/books/{book_id}/borrow",
    response_model=BookResponse
)
def borrow_book(book_id: int):

    if book_id not in books:

        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )

    if books[book_id]["copies"] == 0:

        raise HTTPException(
            status_code=400,
            detail="Book not available"
        )

    books[book_id]["copies"] -= 1

    return {
        "id": book_id,
        **books[book_id]
    }

@app.post(
    "/books/{book_id}/return",
    response_model=BookResponse
)
def return_book(book_id: int):

    if book_id not in books:

        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )

    books[book_id]["copies"] += 1

    return {
        "id": book_id,
        **books[book_id]
    }

@app.get("/books/statistics")
def get_statistics():

    if not books:

        raise HTTPException(
            status_code=404,
            detail="No books available"
        )

    total_books = len(books)

    total_categories = len(
        set(book["category"] for book in books.values())
    )

    total_price = sum(
        book["price"]
        for book in books.values()
    )

    average_price = total_price / total_books

    highest_price = max(
        book["price"]
        for book in books.values()
    )

    lowest_price = min(
        book["price"]
        for book in books.values()
    )

    total_copies = sum(
        book["copies"]
        for book in books.values()
    )

    inventory_value = sum(
        book["price"] * book["copies"]
        for book in books.values()
    )

    return {
        "total_books": total_books,
        "total_categories": total_categories,
        "average_price": average_price,
        "highest_price": highest_price,
        "lowest_price": lowest_price,
        "total_copies": total_copies,
        "inventory_value": inventory_value
    }