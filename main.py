
from fastapi import FastAPI , Depends
from models import Expense
from datetime import date
import database_models
from database import engine
from database import SessionLocal
from sqlalchemy.orm import Session


app = FastAPI()

database_models.Base.metadata.create_all(bind = engine)

expenses_list = [
    Expense(id = 1 , title = "Dinner" , amount=19.99, description="Night Dinner" , date=date(2026,12,12)) ,
    Expense(id = 2 , title = "Movie" , amount =10.00 , description = "Movie Night" , date=date(2026,12,12))
]

def init_db():
    db = SessionLocal()

    count = db.query(database_models.Expense).count()

    if count == 0:
        for expense in expenses_list:
            db.add(database_models.Expense(**expense.model_dump()))
    db.commit()
    db.close()

init_db()


def get_db():
    try:
        db = SessionLocal()
        yield db
    finally :
        db.close()


@app.get("/")
def welcome():
    return "Welcome To The Expense Manager"

@app.get("/expenses")
def get_expenses(db : Session = Depends(get_db)):
    list = db.query(database_models.Expense).all()
    return list

@app.get("/expenses/{id}")
def get_expenses_id(id : int , db : Session = Depends(get_db)):

    req = db.query(database_models.Expense).filter(database_models.Expense.id == id).first()

    if req : 
        return req

    return "Not Found"



@app.post("/expenses")
def add_expense(expense : Expense , db : Session = Depends(get_db)):

    new_expense = database_models.Expense(**expense.model_dump(exclude={"id"}))
    db.add(new_expense)
    db.commit()
    db.refresh(new_expense)


    return new_expense

@app.put("/expenses/{id}")
def update_expense(id : int , nexpense : Expense , db : Session = Depends(get_db)):

    ud = db.query(database_models.Expense).filter(database_models.Expense.id == id).first()

    if ud :
        ud.title = nexpense.title
        ud.amount = nexpense.amount
        ud.description = nexpense.description
        ud.date = nexpense.date
        ud.note = nexpense.note
        db.commit()
        return ud


    return "Not Found"

@app.delete("/expenses/{id}")
def delete_expense(id : int , db : Session = Depends(get_db)):

    dt = db.query(database_models.Expense).filter(database_models.Expense.id == id).first()

    if dt : 
        db.delete(dt)
        db.commit()
        return dt
    
    return "Not Found"
            