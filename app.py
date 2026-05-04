from flask import Flask, request, jsonify 
from flask_cors import CORS
import pymysql
import os

app = Flask(__name__)

CORS(app)
app.config["UPLOAD_FOLDER"] = "static/images"

# Defining the route 
@app.route("/api/signup" , methods=["POSt"])
# Definig the function 
def signup():
    username = request.form["username"]
    email = request.form["email"]
    password = request.form["password"]
    phone = request.form["phone"]
    # establishing connection to database
    connection = pymysql.connect(user="root" , host="localhost" , password="" , database="higgs_muthama")
    # definig the cursor 
    cursor = connection.cursor()
    # inserting the data 
    sql = "INSERT INTO users(username, email , password , phone)VALUES(%s,%s,%s,%s)"
    # defining the data 
    data = (username , email , password , phone)
    # executing the data 
    cursor.execute(sql,data)
    # save changes 
    connection.commit()
    # return 
    return jsonify({"message": "Signup successful"})


# signin 
@app.route("/api/signin", methods =["POST"])
# def keyword 
def signin():
    email = request.form["email"]
    password = request.form["password"]
     # establishing connection to database
    connection = pymysql.connect(user="root" , host="localhost" , password="" , database="higgs_muthama")
    # definig the cursor 
    cursor = connection.cursor(pymysql.cursors.DictCursor)
    # definig sql to select 
    sql = "SELECT * from users where email=%s and password=%s"
    # definig the data 
    data = (email , password)
    # executing data 
    cursor.execute(sql,data)
    # if statement 
    if cursor.rowcount==0:
        return jsonify({"message" : "Login failed"})
    else:
        user = cursor.fetchone()
        return jsonify({"message" : "Login success" , "user" :user})
    

# adding product 
@app.route("/api/addcar" ,methods=["POST"])
def addcar():
    car_name = request.form["car_name"]
    car_brand = request.form["car_brand"]
    car_description = request.form["car_description"]
    price_per_day = request.form["price_per_day"]
    car_image = request.files["car_image"]
    # Get filename 
    filename = car_image.filename
    photopath = os.path.join(app.config["UPLOAD_FOLDER"] , filename)
    car_image.save(photopath)
     # establishing connection to database
    connection = pymysql.connect(user="root" , host="localhost" , password="" , database="higgs_muthama")
    # definig the cursor 
    cursor = connection.cursor()
    # defining sql to insert 
    sql = "INSERT INTO cars(car_name , car_brand ,car_description, price_per_day , car_image)VALUES(%s , %s , %s , %s , %s)"
    # definig the data 
    data = (car_name , car_brand , car_description , price_per_day , filename)
    # executing the data 
    cursor.execute(sql,data)
    # saving changes 
    connection.commit()
    # return jsonify 
    return jsonify({"message" : "Car added successfully"})


# bOOKING 
@app.route("/api/bookings" , methods=["POST"])
def booking():
    user_id = request.form["user_id"]
    car_id = request.form["car_id"]
    start_date = request.form["start_date"]
    end_date = request.form["end_date"]
    total_price = request.form["total_price"]
    connection = pymysql.connect(user="root" , host="localhost" , password="" , database="higgs_muthama")
    cursor = connection.cursor()
    sql = "INSERT INTO bookings (user_id, car_id , start_date , end_date, total_price) VALUES(%s,%s,%s,%s,%s)"
    data = (user_id, car_id, start_date , end_date , total_price )
    cursor.execute(sql, data)
    connection.commit()
    return jsonify ({"message" : "Booking successfully added"})


# get products 
@app.route("/api/getproducts" )
def getproducts():
    connection = pymysql.connect(user="root" , host="localhost" , password="" , database="higgs_muthama")
    cursor = connection.cursor(pymysql.cursors.DictCursor)
    sql = "SELECT * FROM cars "
    cursor.execute(sql)
    allproducts = cursor.fetchall()
    return jsonify(allproducts)

# get bookings 
@app.route("/api/getbookings")
def getbookings():
    connection = pymysql.connect(user="root" , host="localhost" , password="" , database="higgs_muthama")
    cursor = connection.cursor(pymysql.cursors.DictCursor)
    sql = """
    SELECT 
        b.bookings_id,
        b.user_id,
        b.car_id,
        b.start_date,
        b.end_date,
        b.total_price,

        c.car_name,
        c.price_per_day,
        c.car_image

    FROM bookings b
    JOIN cars c ON b.car_id = c.car_id
    """

    cursor.execute(sql)
    allproducts = cursor.fetchall()
    return jsonify(allproducts)


#mpesa payment
import requests
import datetime
import base64
from requests.auth import HTTPBasicAuth



@app.route('/api/mpesa_payment', methods=['POST'])
def mpesa_payment():
    if request.method == 'POST':
        amount = request.form['amount']
        phone = request.form['phone']
        # GENERATING THE ACCESS TOKEN
        # create an account on safaricom daraja
        consumer_key = "GTWADFxIpUfDoNikNGqq1C3023evM6UH"
        consumer_secret = "amFbAoUByPV2rM5A"
 
        api_URL = "https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials"  # AUTH URL
        r = requests.get(api_URL, auth=HTTPBasicAuth(consumer_key, consumer_secret))
 
        data = r.json()
        access_token = "Bearer" + ' ' + data['access_token']
 
        #  GETTING THE PASSWORD
        timestamp = datetime.datetime.today().strftime('%Y%m%d%H%M%S')
        passkey = 'bfb279f9aa9bdbcf158e97dd71a467cd2e0c893059b10f78e6b72ada1ed2c919'
        business_short_code = "174379"
        data = business_short_code + passkey + timestamp
        encoded = base64.b64encode(data.encode())
        password = encoded.decode('utf-8')
 
        # BODY OR PAYLOAD
        payload = {
            "BusinessShortCode": "174379",
            "Password": "{}".format(password),
            "Timestamp": "{}".format(timestamp),
            "TransactionType": "CustomerPayBillOnline",
            "Amount": amount,  # use 1 when testing
            "PartyA": phone,  # change to your number
            "PartyB": "174379",
            "PhoneNumber": phone,
            "CallBackURL": "https://modcom.co.ke/api/confirmation.php",
            "AccountReference": "account",
            "TransactionDesc": "account"
        }
 
        # POPULAING THE HTTP HEADER
        headers = {
            "Authorization": access_token,
            "Content-Type": "application/json"
        }
 
        url = "https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest"  # C2B URL
 
        response = requests.post(url, json=payload, headers=headers)
        print(response.text)
        return jsonify({"message": "Please Complete Payment in Your Phone and we will deliver in minutes"})


import pandas as pd
import re


import os

# ===============================
# LOAD CSV SAFELY
# ===============================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(BASE_DIR, "Carschat.csv")

df = pd.read_csv(csv_path, encoding="cp1252")
df.columns = df.columns.str.strip()

# Clean missing values
df = df.fillna("")

# Normalize text
df["Cars Names"] = df["Cars Names"].astype(str).str.lower()
df["Company Names"] = df["Company Names"].astype(str).str.lower()

# ===============================
# CLEAN PRICE
# ===============================
def clean_price(price):
    price = re.sub(r"[^\d.]", "", str(price))
    try:
        return float(price)
    except:
        return 0

df["price_clean"] = df["Cars Prices"].apply(clean_price)

# ===============================
# CHAT KEYWORDS
# ===============================
greetings = ["hello", "hi", "hey"]
goodbyes = ["bye", "goodbye", "see you"]

# ===============================
# CHAT ENDPOINT
# ===============================
@app.route("/chat", methods=["POST"])
def chat():
    user_input = request.json.get("message", "").lower().strip()

    # -----------------------
    # GREETINGS
    # -----------------------
    if any(g in user_input for g in greetings):
        return jsonify({
            "type": "text",
            "reply": "Hi 👋Welcome to Safari Wheels! Ask me about any car like Nissan Titan, Ferrari, Toyota, etc."
        })

    # -----------------------
    # GOODBYE
    # -----------------------
    if any(g in user_input for g in goodbyes):
        return jsonify({
            "type": "text",
            "reply": "Goodbye 👋 Happy driving!"
        })

    # -----------------------
    # SMART SEARCH FIX 🔥
    # -----------------------
    keywords = user_input.split()

    def match_row(row):
        car = str(row["Cars Names"])
        company = str(row["Company Names"])
        return any(k in car or k in company for k in keywords)

    found = df[df.apply(match_row, axis=1)]

    # -----------------------
    # FALLBACK FILTERS
    # -----------------------
    if found.empty:
        if "fast" in user_input:
            found = df.sort_values(by="HorsePower", ascending=False).head(5)

        elif "cheap" in user_input:
            found = df.sort_values(by="price_clean").head(5)

        elif "luxury" in user_input:
            found = df.sort_values(by="price_clean", ascending=False).head(5)

    # -----------------------
    # FORMAT RESPONSE
    # -----------------------
    if not found.empty:
        cars = []

        for _, row in found.head(5).iterrows():
            cars.append({
                "company": row["Company Names"].title(),
                "car_name": row["Cars Names"].title(),
                "engine": row["Engines"],
                "cc_battery": row["CC/Battery Capacity"],
                "horsepower": row["HorsePower"],
                "top_speed": row["Total Speed"],
                "performance": row["Performance(0 - 100 )KM/H"],
                "price": row["Cars Prices"],
                "fuel": row["Fuel Types"],
                "seats": row["Seats"],
                "torque": row["Torque"]
            })

        return jsonify({
            "type": "cars",
            "reply": cars
        })

    # -----------------------
    # FALLBACK MESSAGE
    # -----------------------
    return jsonify({
        "type": "text",
        "reply": "🤖 I couldn’t find that car.\nTry: Nissan, Toyota, Ferrari, or 'fast car'"
    })
































































































if __name__ == "__main__":
    app.run(debug=True)