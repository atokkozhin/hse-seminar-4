import asyncio
import json
from aiokafka import AIOKafkaConsumer, AIOKafkaProducer

from .settings import KAFKA_BOOTSTRAP, TOPIC, DLQ_TOPIC, PG_DSN, CONSUMER_GROUP
from .db import connect, ensure_idempotency, write_like

async def main():
    conn = await connect(PG_DSN)

    consumer = AIOKafkaConsumer(
        TOPIC,
        bootstrap_servers=KAFKA_BOOTSTRAP,
        group_id=CONSUMER_GROUP,
        enable_auto_commit=False,  # commit only after successful handling
        auto_offset_reset="earliest",
    )

    await consumer.start()

    print(f"[worker] consuming {TOPIC} as group={CONSUMER_GROUP}")

    try:
        async for msg in consumer:
            try:
                event = json.loads(msg.value.decode("utf-8"))
                event_id = event["event_id"]
                user_id = event["user_id"]
                item_id = event["item_id"]

                print(f'Consuming event: {event}')

                # === demo DLQ ===
                if item_id == 13:
                    raise ValueError("Poison message: item_id=13")

                first_time = await ensure_idempotency(conn, event_id)
                if first_time:
                    await write_like(conn, user_id, item_id)

                await consumer.commit()
            except Exception as e:
                payload = {
                    "error": str(e),
                    "topic": TOPIC,
                    "original": msg.value.decode("utf-8", errors="replace"),
                }
                print(f'Got bad messsage: {payload}')

                # TODO записывать необработанные события в dlq

                await consumer.commit()  # avoid poison-message loop
    finally:
        await consumer.stop()
        await dlq.stop()
        await conn.close()

if __name__ == "__main__":
    asyncio.run(main())
