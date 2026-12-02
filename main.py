
from fastapi import FastAPI , Depends , HTTPException
from models import Expense , ExpenseCreate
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

@app.get("/expenses" , response_model=list[Expense])
def get_expenses(db : Session = Depends(get_db)):
    list = db.query(database_models.Expense).all()
    return list

@app.get("/expenses/{id}" ,response_model=Expense)
def get_expenses_id(id : int , db : Session = Depends(get_db)):

    req = db.query(database_models.Expense).filter(database_models.Expense.id == id).first()

    if req : 
        return req

    raise HTTPException(status_code=404 , detail="Expense Not Found")



@app.post("/expenses" , response_model=Expense)
def add_expense(expense : ExpenseCreate , db : Session = Depends(get_db)):

    new_expense = database_models.Expense(**expense.model_dump())
    db.add(new_expense)
    db.commit()
    db.refresh(new_expense)


    return new_expense

@app.put("/expenses/{id}" , response_model=Expense)
def update_expense(id : int , nexpense : ExpenseCreate , db : Session = Depends(get_db)):

    ud = db.query(database_models.Expense).filter(database_models.Expense.id == id).first()

    if ud :
        ud.title = nexpense.title
        ud.amount = nexpense.amount
        ud.description = nexpense.description
        ud.date = nexpense.date
        ud.note = nexpense.note
        db.commit()
        return ud


    raise HTTPException(status_code=404 , detail="Expense Not Found")

@app.delete("/expenses/{id}")
def delete_expense(id : int , db : Session = Depends(get_db)):

    dt = db.query(database_models.Expense).filter(database_models.Expense.id == id).first()

    if dt : 
        db.delete(dt)
        db.commit()
        return dt
    
    raise HTTPException(status_code=404 , detail="Expense Not Found")
            