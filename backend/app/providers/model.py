import os
from collections import deque
from time import monotonic
import httpx

recent_calls: deque[float] = deque()
from fastapi import HTTPException

async def complete(system, payload, *, graph_json=False):
    if not os.getenv("AI_API_KEY"):
        raise HTTPException(503,"AI_API_KEY missing")
    if os.getenv("PUBLIC_ORIGIN"):
        now=monotonic()
        while recent_calls and recent_calls[0] <= now-3600:
            recent_calls.popleft()
        if len(recent_calls) >= 60:
            raise HTTPException(429,"每小时体验额度已用完，请稍后再试")
        recent_calls.append(now)
    try:
        options = {}
        if graph_json and os.getenv("AI_BASE_URL", "").rstrip("/") in {"https://api.deepseek.com", "https://api.deepseek.com/v1"}:
            options = {"response_format":{"type":"json_object"}, "thinking":{"type":"disabled"}}
        async with httpx.AsyncClient(timeout=90) as client:
            r=await client.post(os.getenv("AI_BASE_URL","https://api.openai.com/v1").rstrip("/")+"/chat/completions",headers={"Authorization":"Bearer "+os.environ["AI_API_KEY"]},json={**options,"max_tokens":4096,"model":os.getenv("AI_MODEL","gpt-4o-mini"),"messages":[{"role":"system","content":system},{"role":"user","content":payload}]})
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"]
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code == 402:
            raise HTTPException(503,"模型服务账户额度不足，请联系站点管理员。")
        if exc.response.status_code in (401,403):
            raise HTTPException(502,"模型服务拒绝了服务端凭据。")
        if exc.response.status_code == 429:
            raise HTTPException(429,"模型服务繁忙，请稍后重试。")
        raise HTTPException(502,"模型服务返回错误，请稍后重试。")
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
