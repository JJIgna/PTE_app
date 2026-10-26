from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.schema import PrimaryKeyConstraint

from database import Base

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
    slu_name: Mapped[str] = mapped_column(String, primary_key=True, index=True)


class SubmittedFile(Base):
    __tablename__ = "file"

    # attributes
    name: Mapped[str] = mapped_column(String, nullable=False)
    content: Mapped[str] = mapped_column(String, nullable=False)
    owner: Mapped[str] = mapped_column(String, ForeignKey("pte_user.slu_name"))
    file_hash: Mapped[str] = mapped_column(String, primary_key=True, index=True)


class Result(Base):
    __tablename__ = "result"

    # attributes
    result_json: Mapped[str] = mapped_column(String, nullable=False)
    env: Mapped[str] = mapped_column(
        String, ForeignKey("environment.image"))
    test_file: Mapped[str] = mapped_column(
        String, ForeignKey("file.file_hash"))
    testee: Mapped[str] = mapped_column(
        String, ForeignKey("pte_user.slu_name"))
    score: Mapped[str] = mapped_column(String, nullable=False)

    __table_args__ = (
        PrimaryKeyConstraint("env", "test_file", "testee", name="result_pk"),
    )


class Environment(Base):
    __tablename__ = "environment"

    # attributes
    image: Mapped[str] = mapped_column(String, primary_key=True, index=True)
