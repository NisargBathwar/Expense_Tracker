
from fastapi import FastAPI , Depends , HTTPException
from models import Expense , ExpenseCreate , UserCreate , UserLogin
from datetime import date , datetime
import database_models
from database import engine
from database import SessionLocal
from sqlalchemy.orm import Session
from auth import verify_password , hash_password , create_access_token , SECRET_KEY , ALGORITHM
from fastapi.security import OAuth2PasswordBearer , OAuth2PasswordRequestForm
import jwt
from jwt.exceptions import InvalidTokenError
from sqlalchemy import func , extract


app = FastAPI()

database_models.Base.metadata.create_all(bind = engine)

expenses_list = [
    Expense(id = 1   , title = "Dinner" , amount=19.99, description="Night Dinner" , date=date(2026,12,12), category="Entertainment") ,
    Expense(id = 2 , title = "Movie" , amount =10.00 , description = "Movie Night" , date=date(2026,12,12) , category="Entertainment")
]

def init_db():
    db = SessionLocal()

    count = db.query(database_models.Expense).count()

    if count == 0:
        for expense in expenses_list:
            data = expense.model_dump(exclude={"id"})
            db.add(database_models.Expense(**data))
    db.commit()
    db.close()

init_db()


def get_db():
    try:
        db = SessionLocal()
        yield db
    finally :
        db.close()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def get_current_user(token : str = Depends(oauth2_scheme) , db : Session = Depends(get_db)):

    try : 
        payload = jwt.decode(token , SECRET_KEY , algorithms=[ALGORITHM])

        email = payload.get("sub")

        if email is None : 
            raise HTTPException(status_code= 401 , detail="Could not validate")
    except : 
        raise HTTPException(status_code=401 , detail="Could not validate")

    user = db.query(database_models.User).filter(database_models.User.email == email).first()

    if user is None : 
        raise HTTPException(status_code=401 , detail="Could not validate")

    return user


@app.get("/expense/summary")
def expense_summary(db : Session = Depends(get_db) , cu : database_models.User = Depends(get_current_user)):

    now = datetime.now()

    base_filter = (
        database_models.Expense.user_id == cu.id , 
        extract("year" , database_models.Expense.date) == now.year , 
        extract("month" , database_models.Expense.date) == now.month 
    )

    rows = (
        db.query(database_models.Expense.category , func.sum(database_models.Expense.amount)) 
        .filter(*base_filter)
        .group_by(database_models.Expense.category)
        .all()
    )

    monthly_total = (
        db.query(func.sum(database_models.Expense.amount))
        .filter(*base_filter)
        .scalar()
    ) or 0 

    return {
        "month" : now.strftime("%B %Y") , 
        "monthly_total" : monthly_total , 
        "categories" : [
            {"category" : category , "total" : total or 0} for category ,total in rows
        ]
    } 

@app.get("/expense/current_user")
def current_user(cu : database_models.User = Depends(get_current_user)):
    return {"id" : cu.id , "Name" : cu.email}

@app.get("/")
def welcome():
    return "Welcome To The Expense Manager"

@app.get("/expenses" , response_model=list[Expense] )
def get_expenses(db : Session = Depends(get_db) , cu : database_models.User = Depends(get_current_user)):
    list = db.query(database_models.Expense).filter(database_models.Expense.user_id == cu.id).all()
    return list

@app.get("/expenses/{id}" ,response_model=Expense)
def get_expenses_id(id : int , db : Session = Depends(get_db) , cu : database_models.User = Depends(get_current_user)):

    req = db.query(database_models.Expense).filter(database_models.Expense.id == id , database_models.Expense.user_id == cu.id).first()

    if req : 
        return req

    raise HTTPException(status_code=404 , detail="Expense Not Found")



@app.post("/expenses" , response_model=Expense)
def add_expense(expense : ExpenseCreate , db : Session = Depends(get_db), current_user : database_models.User = Depends(get_current_user)):

    new_expense = database_models.Expense(**expense.model_dump() , user_id = current_user.id)
    db.add(new_expense)
    db.commit()
    db.refresh(new_expense)


    return new_expense

@app.put("/expenses/{id}" , response_model=Expense)
def update_expense(id : int , nexpense : ExpenseCreate , db : Session = Depends(get_db) , cu : database_models.Expense = Depends(get_current_user)):

    ud = db.query(database_models.Expense).filter(database_models.Expense.id == id , database_models.Expense.user_id == cu.id).first()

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
def delete_expense(id : int , db : Session = Depends(get_db) , cu : database_models.Expense = Depends(get_current_user)):

    dt = db.query(database_models.Expense).filter(database_models.Expense.id == id , database_models.Expense.user_id == cu.id).first()

    if dt : 
        db.delete(dt)
        db.commit()
        return dt
    
    raise HTTPException(status_code=404 , detail="Expense Not Found")

@app.post("/register")
def register_user(user : UserCreate , db : Session = Depends(get_db)):

    exits = db.query(database_models.User).filter(database_models.User.email == user.email).first()

    if exits : 
        raise HTTPException(
            status_code=400 , 
            detail="Email Already Exits"
        )

    new_user = database_models.User(
        email = user.email,
        hashed_password = hash_password(user.password)
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return "User Registered Sucessfully"

@app.post("/login")
def login_user(form_date : OAuth2PasswordRequestForm = Depends() , db : Session = Depends(get_db)):

    exists = db.query(database_models.User).filter(database_models.User.email == form_date.username).first()

    if not exists : 
        raise HTTPException(
            status_code=401 , 
            detail="Wrong Email Or Password"
        )

    verify = verify_password(
        form_date.password , 
        exists.hashed_password
    )

    if not verify : 
        raise HTTPException(
            status_code=401 , 
            detail="Wrong Email or Password"
        )

    token = create_access_token({"sub" : form_date.username})

    return {"access_token" : token , "Token_type" : "bearer"}



    

    
            