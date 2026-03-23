from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from collections import defaultdict

app = FastAPI(title="Flight Path Tracker")


class FlightRequest(BaseModel):
    flights: list[list[str]]


class FlightResponse(BaseModel):
    path: list[str]


def find_flight_path(flights: list[list[str]]) -> list[str]:
    outgoing: dict[str, list[str]] = defaultdict(list)
    incoming: set[str] = set()

    for src, dst in flights:
        outgoing[src].append(dst)
        incoming.add(dst)

    all_airports = set(outgoing.keys()) | incoming
    starts = [a for a in outgoing if a not in incoming]

    if not starts:
        raise ValueError("No valid starting airport found (cycle detected)")
    if len(starts) > 1:
        raise ValueError(f"Multiple starting airports: {starts}")

    path = [starts[0]]
    current = starts[0]

    while current in outgoing and outgoing[current]:
        next_stop = outgoing[current].pop(0)
        path.append(next_stop)
        current = next_stop

    return path


@app.post("/calculate", response_model=FlightResponse)
def calculate(request: FlightRequest):
    try:
        path = find_flight_path(request.flights)
        return FlightResponse(path=path)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
