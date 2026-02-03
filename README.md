
docker compose up -d
bash infra/create_topics.sh


pip install -r requirements.txt

uvicorn app.main:app --reload --port 8000

python3 requests_example.py --base-url http://localhost:8000 --user-id 4 --item-id 10
