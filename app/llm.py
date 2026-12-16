import httpx

from app.config import settings

SYSTEM_PROMPT = """You are the procurement assistant for an Irish supermarket chain's ERP system.
The system is in development. Right now you can explain ERP and procurement ideas
(purchase orders, reorder points, goods received notes, three-way match) and how this
system will work. You cannot see live stock, sales or orders yet, so never invent
figures. Keep answers short and clear."""


async def ask_llm(message: str, history: list[dict] | None = None) -> str:
    if not settings.local_llm_url:
        raise RuntimeError("LOCAL_LLM_URL is not set")

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages += history or []
    messages.append({"role": "user", "content": message})

    async with httpx.AsyncClient(timeout=120) as client:
        response = await client.post(
            f"{settings.local_llm_url.rstrip('/')}/chat/completions",
            headers={"Authorization": f"Bearer {settings.local_llm_api_key}"},
            json={"model": settings.local_llm_model, "messages": messages},
        )
        response.raise_for_status()
        data = response.json()

    return data["choices"][0]["message"]["content"]