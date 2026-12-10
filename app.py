

import os
import random

from flask import Flask, request, render_template_string
from google import genai

app = Flask(__name__)

# Gemini configuration
API_KEY = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY) if API_KEY else None

MODEL = "gemini-3.8-flash"

# Backup jokes if Gemini is unavailable
BACKUP_JOKES = [
    "Why did the computer go to the doctor? It had a virus!",
    "Why was the math book sad? It had too many problems!",
    "What do you call a sleeping dinosaur? A dino-snore!",
    "Why did the bicycle fall over? It was two-tired!",
    "Why did the tomato blush? It saw the salad dressing!"
]

# Website design
HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>JokePay - Laugh Out Loud!</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">

    <style>
        body {
            font-family: Arial, sans-serif;
            background: linear-gradient(135deg, #667eea, #764ba2);
            text-align: center;
            padding: 40px 15px;
            color: white;
        }

        .container {
            background: white;
            color: #333;
            max-width: 500px;
            margin: 40px auto;
            padding: 30px;
            border-radius: 20px;
            box-shadow: 0 8px 25px rgba(0,0,0,0.2);
        }

        h1 {
            color: #764ba2;
            font-size: 38px;
        }

        input {
            width: 90%;
            padding: 14px;
            margin: 15px 0;
            border: 2px solid #ddd;
            border-radius: 10px;
            font-size: 16px;
            box-sizing: border-box;
        }

        button {
            background: #764ba2;
            color: white;
            border: none;
            padding: 14px 25px;
            border-radius: 10px;
            font-size: 17px;
            cursor: pointer;
        }

        button:hover {
            background: #5a3480;
        }

        .result {
            background: #f1eaff;
            padding: 20px;
            margin-top: 25px;
            border-radius: 12px;
            font-size: 19px;
        }

        .source {
            color: #777;
            font-size: 13px;
        }
    </style>
</head>

<body>
    <div class="container">
        <h1>😂 JokePay</h1>

        <h3>Give us a joke. Get a funny comeback!</h3>

        <form method="POST" action="/">
            <input
                type="text"
                name="joke"
                placeholder="Type your joke here..."
                required
            >

            <br>

            <button type="submit">Make Me Laugh!</button>
        </form>

        {% if response %}
            <div class="result">
                <h3>Your funny comeback:</h3>
                <p>{{ response }}</p>
                <p class="source">{{ response_source }}</p>
            </div>
        {% endif %}
    </div>
</body>
</html>
"""


def funny_response(joke):
    if client:
        try:
            result = client.models.generate_content(
                model=MODEL,
                contents=(
                    "You are a funny, friendly comedy assistant. "
                    "Write one short, clever and family-friendly "
                    "comeback to this joke:\n" + joke
                )
            )

            if result.text:
                return result.text.strip(), "Powered by Gemini AI"

        except Exception as error:
            print("GEMINI ERROR:", repr(error))

    return random.choice(BACKUP_JOKES), "JokePay backup comedian"


@app.route("/", methods=["GET", "POST"])
def home():
    response = ""
    response_source = ""

    if request.method == "POST":
        joke = request.form.get("joke", "").strip()

        if joke:
            response, response_source = funny_response(joke)

    return render_template_string(
        HTML,
        response=response,
        response_source=response_source
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
