import json, os
from datetime import datetime, timezone
from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel,Field,ValidationError
from sqlalchemy import select
from app.models.db import Record, Owner, session
from app.schemas.graph import Graph,Node,Edge
from app.providers.model import complete,retrieve
from app.prompts import GRAPH_TASK
from app.services.catalog import mock_graph

api=APIRouter(prefix="/api/v1")
class Query(BaseModel):
    question:str=Field(min_length=1,max_length=2000,pattern=r"\S")
class Target(BaseModel):
    graphId:str
    targetId:str
    question:str=Field(default="",max_length=2000)
class Update(BaseModel):
    graph:Graph
    favorite:bool=False
    category:str=Field(default="",max_length=100)

def record(db,id):
    if "visitor" in db.info:
        owner=db.get(Owner,id)
        if owner is None or owner.visitor!=db.info["visitor"]: raise HTTPException(404,"Graph not found")
    row=db.get(Record,id)
    if not row: raise HTTPException(404,"Graph not found")
    return row

def output(row):
    return {k:getattr(row,k) for k in ("id","question","graph","mode","favorite","category","created")}

@api.get("/health")
def health(): return {"status":"ok","mode":os.getenv("AI_MODE","mock")}

@api.post("/graphs/generate")
async def generate(q:Query,db=Depends(session)):
    mode=os.getenv("AI_MODE","mock")
    if mode=="mock": graph=Graph.model_validate(mock_graph(q.question))
    elif mode=="live":
        docs=await retrieve(q.question)
        raw=await complete(GRAPH_TASK+json.dumps(Graph.model_json_schema()),json.dumps({"question":q.question,"documents":docs},ensure_ascii=False))
        try:
            data=json.loads(raw.strip().removeprefix("```json").removesuffix("```").strip())
            data.update(sources=docs,verificationStatus="unverified")
            graph=Graph.model_validate(data)
        except (ValueError,AttributeError): raise HTTPException(502,"Invalid model graph")
    else: raise HTTPException(503,"Invalid AI_MODE")
    row=Record(id=str(uuid4()),question=q.question,mode=mode,created=datetime.now(timezone.utc).isoformat(),graph=graph.model_dump(mode="json"))
    if "visitor" in db.info: db.add(Owner(id=row.id,visitor=db.info["visitor"]))
    db.add(row);db.commit()
    return output(row)

@api.get("/graphs")
def history(db=Depends(session)):
    query=select(Record)
    if "visitor" in db.info: query=query.join(Owner,Owner.id==Record.id).where(Owner.visitor==db.info["visitor"])
    return [output(r) for r in db.scalars(query.order_by(Record.created.desc()))]

@api.get("/graphs/{id}")
def get(id:str,db=Depends(session)): return output(record(db,id))

@api.put("/graphs/{id}")
def save(id:str,u:Update,db=Depends(session)):
    r=record(db,id)
    r.graph=u.graph.model_dump(mode="json");r.category=u.category;r.favorite=u.favorite
    db.commit()
    return output(r)

@api.delete("/graphs/{id}",status_code=204)
def delete(id:str,db=Depends(session)):
    db.delete(record(db,id))
    owner=db.get(Owner,id)
    if owner: db.delete(owner)
    db.commit()

def target(items,id):
    for i in items:
        if i.id==id:return i
    raise HTTPException(404,"Unknown target")

@api.post("/graphs/explain")
async def explain(t:Target,db=Depends(session)):
    r=record(db,t.graphId);g=Graph.model_validate(r.graph)
    item=target([*g.nodes,*g.edges],t.targetId)
    if r.mode=="mock":
        answer=item.description if isinstance(item,Node) else f"{target(g.nodes,item.source).label} → {item.label} → {target(g.nodes,item.target).label}"
        mentioned=[n for n in g.nodes if n.label.casefold() in t.question.casefold()]
        if mentioned:
            answer="\n".join(f"{n.label}：{n.description}" for n in mentioned)
        if t.question:answer=f"Mock · {t.question}\n{answer}"
    else: answer=await complete("Answer the user's actual question in its language. When it names another entity, prioritize that entity. Use the selected item as context for implicit references. Indicate uncertainty. Do not invent sources.",g.model_dump_json()+t.model_dump_json())
    return {"answer":answer,"mode":r.mode}

@api.post("/graphs/expand")
async def expand(t:Target,db=Depends(session)):
    r=record(db,t.graphId);g=Graph.model_validate(r.graph);n=target(g.nodes,t.targetId)
    if not n.expandable:return output(r)
    if r.mode=="mock":
        children=[Node(id="detail-"+n.id,label=n.label+" · 说明",type="concept",description=n.description,expandable=False)]
    else:
        raw=await complete("Return JSON array of 1-4 new related nodes, each with label, type and description. Use graph language and do not invent citations.",g.model_dump_json()+t.model_dump_json())
        try: children=[Node(id=str(uuid4()),label=c["label"],type=c["type"],description=c["description"]) for c in json.loads(raw)]
        except (TypeError,ValueError,KeyError):raise HTTPException(502,"Invalid expansion")
        if not 1<=len(children)<=4:raise HTTPException(502,"Invalid expansion size")
    n.expandable=False
    for child in children:
        g.nodes.append(child);g.edges.append(Edge(id=str(uuid4()),source=n.id,target=child.id,label="相关",type="association"))
    try:r.graph=Graph.model_validate(g.model_dump()).model_dump(mode="json")
    except ValidationError:raise HTTPException(422,"Graph size or references invalid")
    db.commit()
    return output(r)
