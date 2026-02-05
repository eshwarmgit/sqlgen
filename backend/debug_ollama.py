import httpx
import asyncio
import json

async def test_endpoint(url, payload, name):
    print(f"\n--- Testing {name} ---")
    print(f"URL: {url}")
    print(f"Payload: {json.dumps(payload)}")
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(url, json=payload)
            print(f"Status: {resp.status_code}")
            print(f"Response: {resp.text}")
    except Exception as e:
        print(f"Error: {e}")

async def main():
    model = "mistral:latest"
    
    # 1. Native Generate
    await test_endpoint(
        "http://localhost:11434/api/generate",
        {"model": model, "prompt": "hi", "stream": False},
        "Native Generate"
    )

    # 2. Native Chat
    await test_endpoint(
        "http://localhost:11434/api/chat",
        {"model": model, "messages": [{"role": "user", "content": "hi"}], "stream": False},
        "Native Chat"
    )

    # 3. OpenAI Compat
    await test_endpoint(
        "http://localhost:11434/v1/chat/completions",
        {"model": model, "messages": [{"role": "user", "content": "hi"}]},
        "OpenAI Compat"
    )
    
    # 4. IP check
    await test_endpoint(
         "http://127.0.0.1:11434/api/generate",
        {"model": model, "prompt": "hi", "stream": False},
        "Native Generate (127.0.0.1)"
    )

if __name__ == "__main__":
    asyncio.run(main())
