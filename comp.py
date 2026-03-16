import requests
from math import radians, sin, cos, sqrt, atan2
from twilio.rest import Client

# ===============================
# MODE SWITCH
# ===============================

USE_HARDWARE = False

# ===============================
# TWILIO CONFIG
# ===============================

ACCOUNT_SID = "AC2f2e8c0551923e3b881b896956d59a07"
AUTH_TOKEN = "a149aaae11469282626abfa2cf56e7bb"
TWILIO_NUMBER = "+12296007446"
PHONE_NUMBER = "+919380802034"

# ===============================
# DEMO SENSOR DATA
# ===============================

demo_lat = 13.3145
demo_lon = 76.9132

demo_heart_rate = 135
demo_spo2 = 88
demo_eyes_closed = True

# ===============================
# HARDWARE FUNCTIONS (placeholders)
# ===============================

def read_gps():
    return 0, 0

def read_heart_rate():
    return 0

def read_spo2():
    return 0

def read_eye_sensor():
    return False

# ===============================
# GET SENSOR DATA
# ===============================

def get_sensor_data():

    if USE_HARDWARE:
        lat, lon = read_gps()
        heart_rate = read_heart_rate()
        spo2 = read_spo2()
        eyes_closed = read_eye_sensor()

    else:
        lat = demo_lat
        lon = demo_lon
        heart_rate = demo_heart_rate
        spo2 = demo_spo2
        eyes_closed = demo_eyes_closed

    return lat, lon, heart_rate, spo2, eyes_closed

# ===============================
# EMERGENCY DETECTION
# ===============================

def detect_emergency(hr, spo2, eyes):

    if eyes:
        return "Driver Drowsiness Detected"

    if hr > 120:
        return "Possible Heart Attack"

    if hr < 40:
        return "Critical Low Heart Rate"

    if spo2 < 90:
        return "Low Oxygen Level"

    return "Driver Health Emergency"

# ===============================
# HAVERSINE DISTANCE
# ===============================

def haversine(lat1, lon1, lat2, lon2):

    R = 6371

    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)

    a = sin(dlat/2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1-a))

    return R * c

# ===============================
# FIND NEAREST HOSPITAL
# ===============================

def find_hospital(lat, lon):

    query = f"""
    [out:json];
    (
      node["amenity"="hospital"](around:20000,{lat},{lon});
      way["amenity"="hospital"](around:20000,{lat},{lon});
      relation["amenity"="hospital"](around:20000,{lat},{lon});
    );
    out center;
    """

    url = "https://overpass-api.de/api/interpreter"

    response = requests.get(url, params={'data': query})
    data = response.json()

    nearest_name = None
    nearest_url = None
    nearest_distance = float('inf')

    for place in data["elements"]:

        tags = place.get("tags", {})

        if "name" not in tags:
            continue

        if "lat" in place:
            h_lat = place["lat"]
            h_lon = place["lon"]
        else:
            h_lat = place["center"]["lat"]
            h_lon = place["center"]["lon"]

        distance = haversine(lat, lon, h_lat, h_lon)

        if distance < nearest_distance:
            nearest_distance = distance
            nearest_name = tags["name"]
            nearest_url = f"https://www.google.com/maps?q={h_lat},{h_lon}"

    if nearest_name is None:
        return "Hospital not found nearby", None

    return nearest_name, nearest_url

# ===============================
# BUILD ALERT MESSAGE
# ===============================

def build_message(lat, lon, hospital_name, hospital_url, status, hr, spo2):

    map_link = f"https://www.google.com/maps?q={lat},{lon}"
    
    hospital_info = f"{hospital_name}\nLocation: {hospital_url}" if hospital_url else hospital_name

    msg = f"""
DRIVER EMERGENCY ALERT
Status:
{status}
Heart Rate: {hr} bpm
SpO2: {spo2} %
Location:
{map_link}
Nearest Hospital:
{hospital_info}
Immediate assistance required.
"""

    return msg

# ===============================
# SEND SMS
# ===============================

def send_sms(message):

    client = Client(ACCOUNT_SID, AUTH_TOKEN)

    msg = client.messages.create(
        body=message,
        from_=TWILIO_NUMBER,
        to=PHONE_NUMBER
    )

    print("Message SID:", msg.sid)

# ===============================
# MAIN SYSTEM
# ===============================

def main():

    print("Reading sensors...")

    lat, lon, hr, spo2, eyes = get_sensor_data()

    print("Location:", lat, lon)
    print("Heart Rate:", hr)
    print("SpO2:", spo2)

    status = detect_emergency(hr, spo2, eyes)

    print("Status:", status)

    hospital_name, hospital_url = find_hospital(lat, lon)

    print("Nearest Hospital:", hospital_name)

    message = build_message(lat, lon, hospital_name, hospital_url, status, hr, spo2)

    print("\nSending alert...\n")

    print(message)

    send_sms(message)

    print("Alert Sent")

if __name__ == "__main__":
    main()