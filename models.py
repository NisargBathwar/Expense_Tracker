from pydantic import BaseModel
from typing import Optional
from datetime import date

class Expense(BaseModel):
    id : int 
    title : str 
    amount : float
    description : str  
    date : date
    note : Optional[str] = None
    category : str

class ExpenseCreate(BaseModel):
    title : str
    amount : float
    description : str
    date : date
    note : Optional[str] = None
    category : str 

class UserCreate(BaseModel):
    email : str
    password : str

class UserLogin(BaseModel):
    email : str
    password : str
    