import concurrent.futures
import hashlib
import json
import time
import urllib.error
import urllib.request
import uuid

TARGET_URL = "http://localhost:8080/v2/settle"
VALID_JWT = "MOCK_GOOGLE_IAM_JWT_TOKEN_VALID"


def send_request(token: str, idempotency_key: str, src: str, dst: str, amount: str):
    payload = json.dumps({"src": src, "dst": dst, "amt": amount}).encode("utf-8")
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}",
        "X-Idempotency-Key": idempotency_key,
        "X-Timestamp": str(time.time()),
    }
    req = urllib.request.Request(TARGET_URL, data=payload, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode("utf-8"))
    except Exception as e:
        return 999, {"error": str(e)}


if __name__ == "__main__":
    print("=== M2M SETTLEMENT ENGINE BENCHMARK ===\n")

    print("[1] Sending 10,000,000.00 institutional settlement...")
    code, res = send_request(VALID_JWT, uuid.uuid4().hex, "node_alpha_01", "node_beta_02", "10000000.00")
    print(f"HTTP Status: {code}")
    print(json.dumps(res, indent=4))
    print("-" * 60)

    print("\n[2] Testing idempotency replay protection...")
    fixed_key = f"idem_{uuid.uuid4().hex}"
    send_request(VALID_JWT, fixed_key, "agent_01", "agent_02", "500000.00")
    replay_code, replay_res = send_request(VALID_JWT, fixed_key, "agent_01", "agent_02", "500000.00")
    print(f"Replay HTTP Status: {replay_code} | Cached Tx ID: {replay_res.get('transaction_id')}")
    print("-" * 60)

    print("\n[3] Running 50 concurrent settlement requests...")
    start = time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        futures = [
            executor.submit(send_request, VALID_JWT, uuid.uuid4().hex, "bot_src", "bot_dst", "25000.00")
            for _ in range(50)
        ]
        success_count = sum(1 for f in concurrent.futures.as_completed(futures) if f.result()[0] == 200)

    elapsed = time.perf_counter() - start
    print(f"Result: {success_count}/50 settlements completed in {elapsed:.4f}s")
