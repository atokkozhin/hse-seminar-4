import argparse
import json
import sys

import requests


def main() -> int:
    parser = argparse.ArgumentParser(description="Send example requests to the API service.")
    parser.add_argument("--base-url", default="http://localhost:8000", help="API base URL")
    parser.add_argument("--user-id", type=int, default=4, help="user_id")
    parser.add_argument("--item-id", type=int, default=13, help="item_id")
    parser.add_argument("--event-id", default=None, help="optional event_id (for idempotency demo)")
    parser.add_argument("--timeout", type=float, default=10.0, help="request timeout in seconds")
    args = parser.parse_args()

    url = args.base_url.rstrip("/") + "/likes"
    payload: dict[str, object] = {"user_id": args.user_id, "item_id": args.item_id}
    if args.event_id is not None:
        payload["event_id"] = args.event_id

    try:
        resp = requests.post(url, json=payload, timeout=args.timeout)
    except requests.RequestException as e:
        print(f"Request failed: {e}", file=sys.stderr)
        return 1

    print(f"POST {url}")
    print(f"Status: {resp.status_code}")
    try:
        data = resp.json()
    except ValueError:
        print(resp.text)
        return 0

    print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
