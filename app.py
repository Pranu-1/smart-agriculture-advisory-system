from flask import Flask, render_template, request
import requests
import json

app = Flask(__name__)

# - WEATHER FUNCTION 
def get_weather(district):
    api_key = "494ab2fa70c02d79142e365437c3c94d"   

    url = f"https://api.openweathermap.org/data/2.5/weather?q={district},IN&appid={api_key}&units=metric"

    response = requests.get(url)

    if response.status_code != 200:
        return None, None

    data = response.json()

    temperature = data["main"]["temp"]
    rainfall = data.get("rain", {}).get("1h", 0)

    return temperature, rainfall


# AI FUNCTION 
def generate_ai_advisory(prompt_text):
    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "gemma:2b",
            "prompt": prompt_text,
            "stream": False
        }
    )

    result = response.json()
    return result["response"]


#  HOME ROUTE 
@app.route('/')
def home():
    return render_template('index.html')


#  PREDICT ROUTE
@app.route('/predict', methods=['POST'])
def predict():

    soil_type = request.form['soil_type']
    ph = float(request.form['ph'])
    season = request.form['season']
    district = request.form['district']

    # Get LIVE weather
    temperature, rainfall = get_weather(district)

    if temperature is None:
        return "Invalid district or API error."

    # STRUCTURED PROMPT
    prompt = f"""
You are an agricultural expert AI system.

Farmer Data:
District: {district}
Soil Type: {soil_type}
Soil pH: {ph}
Season: {season}

Live Weather Forecast:
Temperature: {temperature} °C
Rainfall: {rainfall} mm

Based on this data, return your answer ONLY in valid JSON format like this:

{{
  "crop": "Recommended Crop Name",
  "irrigation": "Irrigation advice",
  "fertilizer": "Fertilizer suggestion",
  "pest_risk": "Pest risk level"
}}

Do not write anything outside JSON.
"""

    ai_response = generate_ai_advisory(prompt)

    #  PARSE JSON FROM AI 
    try:
        advisory_data = json.loads(ai_response)
        crop = advisory_data["crop"]
        irrigation = advisory_data["irrigation"]
        fertilizer = advisory_data["fertilizer"]
        pest_risk = advisory_data["pest_risk"]

    except:
        return "AI response error. Try again."

    return render_template(
        "result.html",
        crop=crop,
        irrigation=irrigation,
        fertilizer=fertilizer,
        pest_risk=pest_risk,
        temperature=temperature,
        rainfall=rainfall,
        district=district
    )


if __name__ == "__main__":
    app.run(debug=True)