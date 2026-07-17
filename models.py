from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base

class TableName(Base):
    __tablename__ = "table name"

    attributename: Mapped[type] = mapped_column(spl_type, 
                                                primary_key=, 
                                                index, 
                                                unique, 
                                                nullable,
                                                ForeignKey(table.att))

    # define a relationship as att mapped to table rows (1 to 1, 1 to many)  
        # mapped[name of class of other table]
    # use relationship instead of mapped_column can say what att it maps to
        # with back_populates="name of att in other table"
    # 
