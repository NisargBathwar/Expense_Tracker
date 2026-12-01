
from sqlalchemy.orm import declarative_base
from sqlalchemy import Column , String , Integer , Float , Date

Base = declarative_base()

class Expense(Base):

    __tablename__ = "expenses"

    id = Column(Integer , primary_key=True , index=True)
    title = Column(String)
    amount = Column(Float)
    description= Column(String)
    date = Column(Date)
    note = Column(String)
    