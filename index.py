from flask import Flask, request, jsonify
import requests
from bs4 import BeautifulSoup
from collections import OrderedDict

app = Flask(__name__)

# Proper emoji/unicode JSON output
app.config["JSON_AS_ASCII"] = False

COPYRIGHT_STRING = "@BOT_CLONER"

DESIRED_ORDER = [
    "Owner Name", "Father's Name", "Owner Serial No", "Model Name", "Maker Model",
    "Vehicle Class", "Fuel Type", "Fuel Norms", "Registration Date", "Insurance Company",
    "Insurance No", "Insurance Expiry", "Insurance Upto", "Fitness Upto", "Tax Upto",
    "PUC No", "PUC Upto", "Financier Name", "Registered RTO", "Address", "City Name", "Phone"
]

def get_vehicle_details(rc_number: str) -> dict:
    rc = rc_number.strip().upper()
    url = f"https://vahanx.in/rc-search/{rc}"

    headers = {
        "User-Agent": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/130.0.0.0 Mobile Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        "Referer": "https://vahanx.in/rc-search",
        "Accept-Language": "en-US,en;q=0.9"
    }

    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
    except requests.exceptions.RequestException as e:
        return {"error": f"Network error: {e}"}
    except Exception as e:
        return {"error": str(e)}

    def get_value(label):
        try:
            span = soup.find("span", string=label)
            if not span:
                return None
            div = span.find_parent("div")
            if not div:
                return None
            p = div.find("p")
            return p.get_text(strip=True) if p else None
        except Exception:
            return None

    return {
        "Owner Name": get_value("Owner Name"),
        "Father's Name": get_value("Father's Name"),
        "Owner Serial No": get_value("Owner Serial No"),
        "Model Name": get_value("Model Name"),
        "Maker Model": get_value("Maker Model"),
        "Vehicle Class": get_value("Vehicle Class"),
        "Fuel Type": get_value("Fuel Type"),
        "Fuel Norms": get_value("Fuel Norms"),
        "Registration Date": get_value("Registration Date"),
        "Insurance Company": get_value("Insurance Company"),
        "Insurance No": get_value("Insurance No"),
        "Insurance Expiry": get_value("Insurance Expiry"),
        "Insurance Upto": get_value("Insurance Upto"),
        "Fitness Upto": get_value("Fitness Upto"),
        "Tax Upto": get_value("Tax Upto"),
        "PUC No": get_value("PUC No"),
        "PUC Upto": get_value("PUC Upto"),
        "Financier Name": get_value("Financier Name"),
        "Registered RTO": get_value("Registered RTO"),
        "Address": get_value("Address"),
        "City Name": get_value("City Name"),
        "Phone": get_value("Phone")
    }

@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "status": True,
        "message": "🚗 Vehicle Info API is running!",
        "developer": COPYRIGHT_STRING,
        "endpoint": "/lookup?rc=TN01AB1234"
    })

@app.route("/lookup", methods=["GET"])
def lookup_vehicle():
    rc_number = request.args.get("rc")
    if not rc_number:
        return jsonify({
            "status": False,
            "error": "Please provide ?rc= parameter",
            "example": "/lookup?rc=TN01AB1234",
            "copyright": COPYRIGHT_STRING
        }), 400

    details = get_vehicle_details(rc_number)

    if "error" in details:
        return jsonify({
            "status": False,
            "error": details["error"],
            "copyright": COPYRIGHT_STRING
        }), 500

    ordered_details = OrderedDict()
    ordered_details["status"] = True

    for key in DESIRED_ORDER:
        ordered_details[key] = details.get(key)

    ordered_details["copyright"] = COPYRIGHT_STRING
    return jsonify(ordered_details)

# For local testing only. Vercel uses the `app` object above.
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
