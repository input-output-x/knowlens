from typing import Literal
from pydantic import BaseModel, Field, HttpUrl, model_validator

Kind = Literal["hierarchy", "relation", "timeline"]
class Point(BaseModel):
    x: float = Field(allow_inf_nan=False)
    y: float = Field(allow_inf_nan=False)

class Evidence(BaseModel):
    sourceIds: list[str] = Field(default_factory=list)
    timeRange: str | None = None
    uncertain: bool = False

class Node(Evidence):
    id: str = Field(min_length=1)
    label: str = Field(min_length=1)
    type: str
    description: str
    expandable: bool = True
    position: Point | None = None

class Edge(Evidence):
    id: str
    source: str
    target: str
    label: str
    type: Literal["authority","election","oversight","containment","causal","temporal","workflow","ownership","association"]

class Source(BaseModel):
    id: str
    title: str
    url: HttpUrl

class Graph(BaseModel):
    schemaVersion: Literal["1.0"]
    title: str
    description: str
    diagramType: Kind
    nodes: list[Node] = Field(min_length=1, max_length=200)
    edges: list[Edge]
    sources: list[Source] = Field(default_factory=list)
    verificationStatus: Literal["unverified","partial","verified"] = "unverified"
    suggestedQuestions: list[str] = Field(default_factory=list)
    extensions: dict = Field(default_factory=dict)

    @model_validator(mode="after")
    def references(self):
        for items in (self.nodes,self.edges,self.sources):
            if len({i.id for i in items}) != len(items):
                raise ValueError("Duplicate ID")
        nodes = {n.id for n in self.nodes}
        sources = {s.id for s in self.sources}
        if any(e.source not in nodes or e.target not in nodes for e in self.edges):
            raise ValueError("Unknown endpoint")
        if any(set(i.sourceIds)-sources for i in [*self.nodes,*self.edges]):
            raise ValueError("Unknown source")
        return self
