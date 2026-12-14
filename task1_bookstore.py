from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from typing import List, Optional

app = FastAPI(title="BookStore REST API", version="1.0.0")


class BookCreate(BaseModel):
    title: str = Field(..., min_length=1, examples=["The Housemaid"])
    author: str = Field(..., min_length=1, examples=["Freida McFadden"])
    price: float = Field(..., gt=0, examples=[350.0])
    genre: Optional[str] = "Thriller"


class Book(BookCreate):
    id: int


# Sample initial catalog
catalog: List[Book] = [
    Book(id=1, title="The Housemaid", author="Freida McFadden", price=350.0, genre="Thriller"),
    Book(id=2, title="One of Us Is Lying", author="Karen M. McManus", price=420.0, genre="Mystery"),
]


@app.get("/books", response_model=List[Book])
def list_books(genre: Optional[str] = None):
    if genre:
        return [book for book in catalog if book.genre and book.genre.lower() == genre.lower()]
    return catalog


@app.get("/books/{book_id}", response_model=Book)
def get_book_by_id(book_id: int):
    for book in catalog:
        if book.id == book_id:
            return book
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")


@app.post("/books", response_model=Book, status_code=status.HTTP_201_CREATED)
def add_book(payload: BookCreate):
    next_id = max((b.id for b in catalog), default=0) + 1
    new_entry = Book(id=next_id, **payload.model_dump())
    catalog.append(new_entry)
    return new_entry


@app.put("/books/{book_id}", response_model=Book)
def update_book(book_id: int, payload: BookCreate):
    for index, existing in enumerate(catalog):
        if existing.id == book_id:
            updated_book = Book(id=book_id, **payload.model_dump())
            catalog[index] = updated_book
            return updated_book
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")


@app.delete("/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_book(book_id: int):
    for index, existing in enumerate(catalog):
        if existing.id == book_id:
            catalog.pop(index)
            return
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")