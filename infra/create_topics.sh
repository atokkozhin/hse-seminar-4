#!/usr/bin/env bash
set -e

docker compose exec -T redpanda rpk topic create events.likes --brokers redpanda:9092 || true
docker compose exec -T redpanda rpk topic create events.likes.dlq --brokers redpanda:9092 || true

echo "Topics created: events.likes, events.likes.dlq"
