import os
import httpx
from fastapi import HTTPException

async def complete(system, payload):
    if not os.getenv("AI_API_KEY"):
        raise HTTPException(503,"AI_API_KEY missing")
    try:
        async with httpx.AsyncClient(timeout=90) as client:
            r=await client.post(os.getenv("AI_BASE_URL","https://api.openai.com/v1").rstrip("/")+"/chat/completions",headers={"Authorization":"Bearer "+os.environ["AI_API_KEY"]},json={"model":os.getenv("AI_MODEL","gpt-4o-mini"),"messages":[{"role":"system","content":system},{"role":"user","content":payload}]})
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"]
    except (httpx.HTTPError,KeyError,ValueError,IndexError):
        raise HTTPException(502,"Model service failed")

async def retrieve(question):
    url=os.getenv("RETRIEVAL_URL")
    if not url: return []
    from app.schemas.graph import Source
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            r=await client.get(url,params={"q":question,"format":"json"})
            r.raise_for_status()
            return [Source(id=f"s{i}",title=item["title"],url=item["url"]).model_dump(mode="json") | {"snippet":item.get("content","")[:1600]} for i,item in enumerate(r.json()["results"][:5])]
    except (httpx.HTTPError,KeyError,ValueError,TypeError):
        raise HTTPException(502,"Retrieval service failed")
