import os
from uuid import UUID
from fastapi import Request, HTTPException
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

class Owner(Base):
    __tablename__="graph_owners"
    id: Mapped[str]=mapped_column(String,primary_key=True)
    visitor: Mapped[str]=mapped_column(index=True)

engine=create_engine(os.getenv("DATABASE_URL","sqlite:///./knowlens.db"),connect_args={"check_same_thread":False})
Session=sessionmaker(engine)
def session(request: Request):
    with Session() as db:
        if os.getenv("PUBLIC_ORIGIN"):
            try:
                visitor = UUID(request.headers.get("X-KnowLens-Session",""))
                if visitor.version != 4:
                    raise ValueError()
            except ValueError:
                raise HTTPException(401,"Missing browser session")
            db.info["visitor"] = str(visitor)
        yield db
