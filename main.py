from typing import Optional
from fastapi import FastAPI, Path, Query, HTTPException
from pydantic import BaseModel, Field
from starlette import status

app = FastAPI()


class Book:
    id: int
    title: str
    author: str
    description: str
    rating: int
    published_date: int

    def __init__(self, id, title, author, description, rating, published_date):
        self.id = id
        self.title = title
        self.author = author
        self.description = description
        self.rating = rating
        self.published_date = published_date


class BookRequest(BaseModel):
    id: Optional[int] = Field(default=None, description="ID not required on create")
    title: str = Field(min_length=3)
    author: str = Field(min_length=1)
    description: str = Field(min_length=1, max_length=100)
    rating: int = Field(gt=0, lt=6)
    published_date: int = Field(gt=1999, lt=2031)

    model_config = {
        "json_schema_extra": {
            "example": {
                "title": "A new book",
                "author": "codingwithroby",
                "description": "A new description",
                "rating": 5,
                "published_date": 2029
            }
        }
    }


BOOKS = [
    Book(1, 'Computer Science Pro', 'codingwithroby', 'A very nice book!', 5, 2030),
    Book(2, 'Be Fast with FastAPI', 'codingwithroby', 'A great book!', 5, 2030),
    Book(3, 'Master Endpoints', 'codingwithroby', 'A awesome book!', 5, 2029),
    Book(4, 'HP1', 'Author 1', 'Book Description', 2, 2028),
    Book(5, 'HP2', 'Author 2', 'Book Description', 3, 2027),
    Book(6, 'HP3', 'Author 3', 'Book Description', 1, 2026)
]


def generate_book_id():
    return 1 if len(BOOKS) == 0 else BOOKS[-1].id + 1


@app.get("/books", status_code=status.HTTP_200_OK)
async def read_all_books():
    return BOOKS


@app.get("/books/{book_id}", status_code=status.HTTP_200_OK)
async def read_book(book_id: int = Path(gt=0)):
    for book in BOOKS:
        if book.id == book_id:
            return book
    raise HTTPException(status_code=404, detail="Book not found")


@app.get("/books/filter", status_code=status.HTTP_200_OK)
async def filter_books(
    book_id: Optional[int] = Query(default=None, gt=0),
    title: Optional[str] = Query(default=None, min_length=1),
    author: Optional[str] = Query(default=None, min_length=1),
    rating: Optional[int] = Query(default=None, gt=0, lt=6),
    published_date: Optional[int] = Query(default=None, gt=1999, lt=2031)
):
    result = BOOKS

    if book_id is not None:
        result = [book for book in result if book.id == book_id]

    if title:
        result = [book for book in result if book.title.lower() == title.lower()]

    if author:
        result = [book for book in result if book.author.lower() == author.lower()]

    if rating is not None:
        result = [book for book in result if book.rating == rating]

    if published_date is not None:
        result = [book for book in result if book.published_date == published_date]

    if result:
        return result

    raise HTTPException(status_code=404, detail="No books found")


@app.post("/create-book", status_code=status.HTTP_201_CREATED)
async def create_book(book_request: BookRequest):
    book_data = book_request.model_dump()
    book_data.pop("id")  
    book_data["id"] = generate_book_id()  
    new_book = Book(**book_data)
    BOOKS.append(new_book)
    return new_book


@app.put("/books/update_book", status_code=status.HTTP_204_NO_CONTENT)
async def update_book(book: BookRequest):
    for i in range(len(BOOKS)):
        if BOOKS[i].id == book.id:
            updated_book = Book(**book.model_dump())
            BOOKS[i] = updated_book
            return

    raise HTTPException(status_code=404, detail="Book not found")


@app.delete("/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(book_id: int = Path(gt=0)):
    for i in range(len(BOOKS)):
        if BOOKS[i].id == book_id:
            BOOKS.pop(i)
            return

    raise HTTPException(status_code=404, detail="Book not found")