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

class ExpenseCreate(BaseModel):
    title : str
    amount : float
    description : str
    date : date
    note : Optional[str] = None