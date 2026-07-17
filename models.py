from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base

#class TableName(Base):
#    __tablename__ = "table name"
#
#    attributename: Mapped[type] = mapped_column(spl_type, 
#                                                primary_key=, 
#                                                index, 
#                                                unique, 
#                                                nullable,
#                                                ForeignKey(table.att))
#
#     define a relationship as att mapped to table rows (1 to 1, 1 to many)  
#        # mapped[name of class of other table]
#     use relationship instead of mapped_column can say what att it maps to
#        # with back_populates="name of att in other table"
#     

class User(Base):
    __tablename__ = "user"

    #attributes
    name: Mapped[str] = mapped_column(String, nullable=False)
    id: Mapped[str] = mapped_column(String, primary_key=True, index=True)

    results: Mapped[list[Result]] = relationship(back_populates="testee")

class Result(Base):
    __tablename__ = "result"

    #attributes
    id: Mapped[str] = mapped_column(String, primary_key=True, index=True)
    json: Mapped[str] = mapped_column(String, nullable=False)
    testeeId: Mapped[str] = mapped_column(String, ForeignKey("user.id"), index=True)
    test: Mapped[str] = mapped_column(String, ForeignKey("test.image"))
    
    testee: Mapped[User] = relationship(back_populates="results")

class Test(Base):
    __tablename__ = "test"

    #attributes
    image: Mapped[str] = mapped_column(String, primary_key=True, index=True)