from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi import Body
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field
from typing import List

app = FastAPI()
templates = Jinja2Templates(directory="templates")

library = {}  
templates = Jinja2Templates(directory="templates")

class Book(BaseModel):
    title: str = Field(..., min_length=1)
    author: str = Field(..., min_length=3, max_length=30)
    pages: int = Field(..., ge=10)


@app.get("/html/all", response_class=HTMLResponse)
def html_all_books(request: Request):
    if not library:
        return templates.TemplateResponse("all_books.html", {
            "request": request,
            "books": {}
        })
    return templates.TemplateResponse("all_books.html", {
        "request": request,
        "books": library
    })

@app.post("/book/add")
def add_book(book: Book):
    if book.author not in library:
        library[book.author] = []
    for b in library[book.author]:
        if b["title"].lower() == book.title.lower():
            raise HTTPException(status_code=400, detail="Книга вже існує в цього автора")
    library[book.author].append(book.dict())
    return {"message": "Книгу додано"}

@app.get("/book/{author}", response_model=List[Book])
def get_books_by_author(author: str):
    if author not in library or not library[author]:
        raise HTTPException(status_code=404, detail="Книг цього автора не знайдено")
    return library[author]


@app.put("/book/update")
def update_book(book: Book = Body(...)):
    if book.author not in library:
        raise HTTPException(status_code=404, detail="Автор не знайдений")
    for i, b in enumerate(library[book.author]):
        if b["title"].lower() == book.title.lower():
            library[book.author][i] = book.dict()
            return {"message": "Книгу оновлено успішно"}
    raise HTTPException(status_code=404, detail="Книга не знайдена у автора")

@app.delete("/book/delete")
def delete_book(author: str, title: str):
    if author not in library:
        raise HTTPException(status_code=404, detail="Автор не знайдений")
    for i, b in enumerate(library[author]):
        if b["title"].lower() == title.lower():
            library[author].pop(i)
            return {"message": "Книгу видалено"}
    raise HTTPException(status_code=404, detail="Книга не знайдена у автора")


@app.get("/html/{author}", response_class=HTMLResponse)
def html_books(author: str, request: Request):
    if author not in library or not library[author]:
        raise HTTPException(status_code=404, detail="Книг цього автора не знайдено")
    return templates.TemplateResponse("index.html", {
        "request": request,
        "author": author,
        "books": library[author]
    })



@app.get("/", response_class=HTMLResponse)
def root():
    return HTMLResponse("<a href='/docs'>/docs</a>")


#python -m uvicorn main:app --reload



