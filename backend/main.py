from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import time

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage
vehicles = {}   # vehicle_id -> {lat, lng, speed, ts}
incidents = {}  # id -> {lat, lng, desc, ts}

@app.post("/update")
async def update_position(payload: Request):
    data = await payload.json()
    vid = data.get("vehicle_id", "veh-1")
    vehicles[vid] = {
        "lat": float(data.get("lat", 0)),
        "lng": float(data.get("lng", 0)),
        "speed": float(data.get("speed", 0)),
        "ts": time.time(),
        "status": data.get("status", "active"),
        "vehicle_id": vid
    }
    return {"ok": True}

@app.get("/vehicles")
async def get_vehicles():
    features = []
    for vid, v in vehicles.items():
        features.append({
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [v["lng"], v["lat"]]},
            "properties": {"vehicle_id": vid, "status": v.get("status","active"), "speed": v.get("speed",0)}
        })
    return {"type":"FeatureCollection", "features": features}

@app.get("/incidents")
async def get_incidents():
    features = []
    for iid, inc in incidents.items():
        features.append({
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [inc["lng"], inc["lat"]]},
            "properties": {"id": iid, "desc": inc.get("desc","")}
        })
    return {"type":"FeatureCollection", "features": features}

@app.post("/incident")
async def post_incident(payload: Request):
    data = await payload.json()
    iid = data.get("id") or f"incident-{int(time.time())}"
    incidents[iid] = {"lat": float(data.get("lat")), "lng": float(data.get("lng")), "desc": data.get("desc","")}
    return {"ok": True, "id": iid}

@app.delete("/incidents")
async def delete_incidents():
    incidents.clear()
    return {"ok": True}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)
