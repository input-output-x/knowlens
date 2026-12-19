import os
from sqlalchemy import JSON, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

class Base(DeclarativeBase): pass

class Record(Base):
    __tablename__="graphs"
    id: Mapped[str]=mapped_column(String,primary_key=True)
    question: Mapped[str]
    mode: Mapped[str]
    favorite: Mapped[bool]=mapped_column(default=False)
    category: Mapped[str]=mapped_column(default="")
    graph: Mapped[dict]=mapped_column(JSON)
    created: Mapped[str]

engine=create_engine(os.getenv("DATABASE_URL","sqlite:///./knowlens.db"),connect_args={"check_same_thread":False})
Session=sessionmaker(engine)
def session():
    with Session() as db:
        yield db
