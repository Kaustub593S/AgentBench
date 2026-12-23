from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from typing import Literal
from .core import ROOT, run_suite, history, get_run, load_cases

app = FastAPI(title='AgentBench', version='1.0')


class RunRequest(BaseModel):
    provider: Literal['rules', 'gemini'] = 'rules'
    version: Literal['v1', 'v2'] = 'v2'
    limit: int = Field(default=20, ge=1, le=200)


@app.get('/')
def home(): return FileResponse(ROOT / 'static/index.html')


@app.get('/api/cases')
def cases(): return load_cases()


@app.get('/api/runs')
def runs(): return history()


@app.get('/api/runs/{id}')
def detail(id: str):
    r = get_run(id)
    if r is None: raise HTTPException(404, 'Run not found')
    return r


@app.post('/api/runs')
def start(req: RunRequest):
    try:
        return run_suite(req.provider, req.version, req.limit)
    except ValueError as e:
        raise HTTPException(400, str(e))
