from fastapi import FastAPI, Query
from fastapi.responses import JSONResponse
from fast_flights import FlightData, Passengers, get_flights
import traceback

app = FastAPI(title="Tigerair Flight Query API")

@app.get("/")
def root():
    return {"status": "ok", "service": "Tigerair Flight Query API"}

@app.get("/flights")
def query_flights(
    from_airport: str = Query(..., description="出發機場 IATA 代碼，例如 TPE"),
    to_airport: str = Query(..., description="目的地機場 IATA 代碼，例如 NRT"),
    date: str = Query(..., description="查詢日期，格式 YYYY-MM-DD"),
):
    try:
        result = get_flights(
            flight_data=[FlightData(date=date, from_airport=from_airport, to_airport=to_airport)],
            trip="one-way",
            seat="economy",
            passengers=Passengers(adults=1),
            max_stops=None,
        )

        it_flights = []
        for f in result.flights:
            name = getattr(f, "name", "") or ""
            if "IT" in name or "Tiger" in name or "虎航" in name:
                it_flights.append({
                    "airline": name,
                    "departure": getattr(f, "departure", None),
                    "arrival": getattr(f, "arrival", None),
                    "duration": getattr(f, "duration", None),
                    "stops": getattr(f, "stops", None),
                    "price": getattr(f, "price", None),
                })

        return {
            "from": from_airport,
            "to": to_airport,
            "date": date,
            "current_price": getattr(result, "current_price", None),
            "tigerair_flights": it_flights,
            "total_found": len(it_flights),
        }

    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e), "detail": traceback.format_exc()})
