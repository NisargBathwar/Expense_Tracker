
from sqlalchemy.orm import declarative_base
from sqlalchemy import Column , String , Integer , Float , Date , ForeignKey

Base = declarative_base()

class Expense(Base):

    __tablename__ = "expenses" 

    id = Column(Integer , primary_key=True , index=True)
    user_id = Column(Integer , ForeignKey  ("users.id"))
    title = Column(String)
    amount = Column(Float)
    description= Column(String)
    date = Column(Date)
    note = Column(String)
    category = Column(String)

class User(Base):

    __tablename__ = "users"
    
    id = Column(Integer , primary_key=True)
    email = Column(String , unique=True)
    hashed_password = Column(String)
