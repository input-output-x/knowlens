import os,tempfile
from pathlib import Path
from unittest.mock import AsyncMock
import pytest
from fastapi.testclient import TestClient

tmp=tempfile.TemporaryDirectory()
os.environ["DATABASE_URL"]="sqlite:///"+str(Path(tmp.name)/"test.db")
os.environ["AI_MODE"]="mock"
from app.main import app
from app.routers import graphs

@pytest.fixture
def client():
    with TestClient(app) as c: yield c

@pytest.mark.parametrize("question,kind",[("唐代三省六部制是什么？","hierarchy"),("中国古代皇权与相权如何演变？","timeline"),("美联储的组织架构是什么？","relation"),("Transformer 的运行原理是什么？","relation"),("一家公司的股权结构如何理解？","hierarchy")])
def test_workflow(client,question,kind):
    r=client.post("/api/v1/graphs/generate",json={"question":question}).json()
    path="/api/v1/graphs/"+r["id"]
    assert r["mode"]=="mock" and r["graph"]["diagramType"]==kind
    target={"graphId":r["id"],"targetId":"n0","question":"为什么？"}
    assert client.post("/api/v1/graphs/explain",json=target).json()["answer"]
    expanded=client.post("/api/v1/graphs/expand",json=target).json()
    assert len(expanded["graph"]["nodes"])==len(r["graph"]["nodes"])+1
    expanded.update(favorite=True,category="测试")
    assert client.put(path,json=expanded).status_code==200
    assert client.get(path).json()["favorite"]
    expanded["graph"]["edges"][0]["target"]="unknown"
    assert client.put(path,json=expanded).status_code==422
    assert client.delete(path).status_code==204 and client.get(path).status_code==404

def test_live_invalid_model(client,monkeypatch):
    monkeypatch.setenv("AI_MODE","live")
    monkeypatch.setattr(graphs,"retrieve",AsyncMock(return_value=[]))
    monkeypatch.setattr(graphs,"complete",AsyncMock(return_value='{"nodes":[]}'))
    assert client.post("/api/v1/graphs/generate",json={"question":"test"}).status_code==502

def test_live_graph_repair(client, monkeypatch):
    import json
    from app.services.catalog import mock_graph
    good = mock_graph("三省")
    invalid = dict(good, diagramType="tree")
    provider = AsyncMock(side_effect=[json.dumps(invalid), json.dumps(good)])
    monkeypatch.setenv("AI_MODE", "live")
    monkeypatch.setattr(graphs, "retrieve", AsyncMock(return_value=[]))
    monkeypatch.setattr(graphs, "complete", provider)
    result = client.post("/api/v1/graphs/generate", json={"question":"三省"})
    assert result.status_code == 200
    assert result.json()["mode"] == "live"
    correction = json.loads(provider.await_args.args[1])["correction"]
    assert correction[0]["field"] == ["diagramType"]
