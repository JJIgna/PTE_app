from sqlalchemy import ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.schema import MetaData, Table

from database import Base, engine

# class TableName(Base):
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


class Pte_User(Base):
    __tablename__ = "pte_user"

    # attributes
    screen_name: Mapped[str] = mapped_column(String, nullable=False)
    slu_id: Mapped[str] = mapped_column(String, primary_key=True)
    account_type: Mapped[str] = mapped_column(String, nullable=False)


class SubmittedFile(Base):
    __tablename__ = "file"

    # attributes
    name: Mapped[str] = mapped_column(String, nullable=False)
    content: Mapped[str] = mapped_column(String, nullable=False)
    owner_id: Mapped[str] = mapped_column(String, ForeignKey("pte_user.slu_id"))
    file_hash: Mapped[str] = mapped_column(String, primary_key=True, index=True)


class Result(Base):
    __tablename__ = "result"

    # attributes
    result_json: Mapped[str] = mapped_column(String, nullable=False)
    image: Mapped[str] = mapped_column(
        String, ForeignKey("environment.image"), primary_key=True
    )
    test_file_hash: Mapped[str] = mapped_column(
        String, ForeignKey("file.file_hash"), primary_key=True
    )
    testee_id: Mapped[str] = mapped_column(
        String, ForeignKey("pte_user.slu_id"), primary_key=True
    )
    score: Mapped[str] = mapped_column(String, nullable=False)


class Environment(Base):
    __tablename__ = "environment"

    # attributes
    image: Mapped[str] = mapped_column(String, primary_key=True, index=True)
    semester: Mapped[str] = mapped_column(String, nullable=False)
    year: Mapped[str] = mapped_column(String, nullable=False)
    assignment_name: Mapped[str] = mapped_column(String, nullable=False)
    point_total: Mapped[int] = mapped_column(Numeric, nullable=False)


# aggregate views
meta = MetaData()

stu_grades = Table("stu_grades", meta, autoload_with=engine)

assingment_avg = Table("assignmnet_avg", meta, autoload_with=engine)

class_avg = Table("class_avg", meta, autoload_with=engine)
