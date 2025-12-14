import socketio
import eventlet
import json 
import time
import requests


#server setup
sio = socketio.Server(cors_allowed_origins='*')
app = socketio.WSGIApp(sio)

#radar sınırı
BOUNDING_BOX = "lamin=40.0&lamax=42.0&lomin=26.0&lomax=30.0"
URL = f"https://opensky-network.org/api/states/all?{BOUNDING_BOX}"

def radar_sweep():
    print("Starting radar sweep...")

    while True:
        try:
            response = requests.get(URL, timeout=5)
            data = response.json()


            aircraft_list = []

            if data["states"] is not None:
                for state in data["states"]:
                    callsign = state[1].strip() if state[1] else "UNKNOWN"
                    lat = state[6]
                    lon = state[5]
                    heading = state[10] if state[10] else 0

                    if lat is None or lon is None:
                        continue

                    aircraft = {
                        "id": state[0],       
                        "callsign": callsign, 
                        "country": state[2],  
                        "lat": lat,           
                        "lng": lon,           
                        "alt": state[7],      
                        "vel": state[9],      
                        "hdg": heading        
                    }
                    aircraft_list.append(aircraft)

                sio.emit('radar_update', aircraft_list)
                print(f"PİNG: {len(aircraft_list)} targets detected and emitted.")
            else:
                print("PING: NO ACTİVE FLİGHTS DETECTED.")
        except Exception as e:
            print(f"ERROR: Could not connect to OpenSky API. {e}")
        sio.sleep(10)

@sio.event
def connect(sid, environ):
    print(f"Client connected: {sid}")

@sio.event
def disconnect(sid):
    print(f"Client disconnected: {sid}")

if __name__ == '__main__':
    sio.start_background_task(radar_sweep)
    eventlet.wsgi.server(eventlet.listen(('', 5000)), app)