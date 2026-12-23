# m2m-settlement-core

M2M settlement and routing engine (<200 lines of Python). Built with FastAPI and Redis Lua (`EVALSHA`).

## Specs

- Redis Lua (`EVALSHA`) two-phase idempotency locking (`LOCK_PENDING` -> `FINALIZE`)
- `Decimal` quantization (`ROUND_HALF_UP`)
- Pydantic v2 strict validation (`extra="forbid"`), sliding window timestamp check (`60s`), SHA-256 actor hashing, HMAC-SHA256 transaction signatures
- Async JSONL persistence (`settlement_ledger.jsonl`)
- Dual runtime: `REDIS_URL` or local `fakeredis[lua]`

## Run

```bash
pip install fastapi uvicorn redis pydantic fakeredis[lua]
python main.py
python test_perf.py
```
