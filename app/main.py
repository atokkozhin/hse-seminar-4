import uuid
from fastapi import FastAPI
from pydantic import BaseModel

from .settings import KAFKA_BOOTSTRAP, TOPIC
from .kafka import KafkaProducer
from .celery_client import celery_app

app = FastAPI(title="Producer API")
producer = KafkaProducer(KAFKA_BOOTSTRAP)

class LikeIn(BaseModel):
    user_id: int
    item_id: int
    event_id: str | None = None

@app.on_event("startup")
async def on_startup():
    await producer.start()

@app.on_event("shutdown")
async def on_shutdown():
    await producer.stop()

@app.post("/likes")
async def create_like(inp: LikeIn):
    event_id = inp.event_id or str(uuid.uuid4())
    event = {
        "event_id": event_id,
        "type": "like.created",
        "user_id": inp.user_id,
        "item_id": inp.item_id,
    }
    await producer.send_json(TOPIC, event)
    return {"status": "queued", "event_id": event_id, "topic": TOPIC}


class AddIn(BaseModel):
    a: int
    b: int
    delay_s: float = 2.0


@app.post("/celery/add")
async def celery_add(inp: AddIn):
    task = celery_app.send_task("worker.tasks.slow_add", args=[inp.a, inp.b], kwargs={"delay_s": inp.delay_s})
    return {"task_id": task.id}


class FlakyIn(BaseModel):
    p_fail: float = 0.5


@app.post("/celery/flaky")
async def celery_flaky(inp: FlakyIn):
    task = celery_app.send_task("worker.tasks.flaky", kwargs={"p_fail": inp.p_fail})
    return {"task_id": task.id}


@app.get("/celery/tasks/{task_id}")
async def celery_task_status(task_id: str):
    res = celery_app.AsyncResult(task_id)
    payload = {"task_id": task_id, "state": res.state}
    if res.successful():
        payload["result"] = res.result
    elif res.failed():
        payload["error"] = str(res.result)
    return payload
