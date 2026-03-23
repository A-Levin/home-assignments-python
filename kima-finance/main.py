import asyncio
import httpx
from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional
import time

app = FastAPI(title="Currency Conversion Service")

# In-memory rate store
_rates: dict[str, float] = {}
_last_updated: float = 0
CACHE_TTL = 60  # seconds


class ConvertRequest(BaseModel):
    from_currency: str
    to_currency: str
    amount: float


class ConvertResponse(BaseModel):
    from_currency: str
    to_currency: str
    amount: float
    result: float
    rate: float


class RatesResponse(BaseModel):
    base: str
    rates: dict[str, float]
    updated_at: float


async def fetch_rates_from_api() -> dict[str, float]:
    """Fetch live rates from open.er-api.com (free, no key needed)."""
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            r = await client.get("https://open.er-api.com/v6/latest/USD")
            data = r.json()
            return data.get("rates", {})
    except Exception:
        return {}


async def sync_rates():
    global _last_updated
    rates = await fetch_rates_from_api()
    if rates:
        _rates.update(rates)
        _last_updated = time.time()


@app.on_event("startup")
async def startup():
    await sync_rates()
    asyncio.create_task(periodic_sync())


async def periodic_sync():
    while True:
        await asyncio.sleep(CACHE_TTL)
        await sync_rates()


@app.post("/convert", response_model=ConvertResponse)
async def convert(req: ConvertRequest):
    if not _rates:
        await sync_rates()

    from_rate = _rates.get(req.from_currency.upper())
    to_rate = _rates.get(req.to_currency.upper())

    if not from_rate:
        raise HTTPException(404, f"Currency not found: {req.from_currency}")
    if not to_rate:
        raise HTTPException(404, f"Currency not found: {req.to_currency}")

    rate = to_rate / from_rate
    return ConvertResponse(
        from_currency=req.from_currency.upper(),
        to_currency=req.to_currency.upper(),
        amount=req.amount,
        result=round(req.amount * rate, 6),
        rate=round(rate, 6),
    )


@app.get("/rates", response_model=RatesResponse)
async def get_rates(page: int = 1, per_page: int = 20):
    if not _rates:
        await sync_rates()
    items = list(_rates.items())
    start = (page - 1) * per_page
    paginated = dict(items[start : start + per_page])
    return RatesResponse(base="USD", rates=paginated, updated_at=_last_updated)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
