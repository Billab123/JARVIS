import json
import random
import datetime
import requests
import wikipedia
import os
import re
from dotenv import load_dotenv
import nltk
nltk.download('punkt')
nltk.download('wordnet')
nltk.download('omw-1.4')
from nltk.tokenize import word_tokenize
from nltk.stem import PorterStemmer, WordNetLemmatizer


# Load API keys from .env
load_dotenv()
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")
NEWS_API_KEY = os.getenv("NEWS_API_KEY")

# Load intents
with open("backend/intents.json", "r", encoding="utf-8") as file:
    intents = json.load(file)["intents"]

stemmer = PorterStemmer()
lemmatizer = WordNetLemmatizer()

# ===== Helper functions =====
def fetch_weather(city):
    if not OPENWEATHER_API_KEY:
        return "Weather API key not set."
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={OPENWEATHER_API_KEY}&units=metric"
    response = requests.get(url).json()
    if "main" in response:
        temp = response["main"]["temp"]
        desc = response["weather"][0]["description"]
        return f"{desc.capitalize()}, {temp}°C"
    return f"Couldn't fetch weather for {city}."

def fetch_news():
    if not NEWS_API_KEY:
        return "News API key not set."
    url = f"https://newsapi.org/v2/top-headlines?country=in&apiKey={NEWS_API_KEY}"
    response = requests.get(url).json()
    if "articles" in response:
        headlines = [article["title"] for article in response["articles"][:3]]
        return " | ".join(headlines)
    return "Couldn't fetch news right now."

def fetch_definition(query):
    try:
        summary = wikipedia.summary(query, sentences=2)
        return summary
    except:
        return "Sorry, I couldn't find a definition for that."

def calculate_expression(expression):
    try:
        result = eval(expression, {"__builtins__": None}, {})
        return str(result)
    except:
        return "Sorry, I couldn't calculate that."

def get_code_snippet(query):
    code_samples = {
        "python loop": "for i in range(5):\n    print(i)",
        "reverse string in java": "String str = \"hello\";\nString reversed = new StringBuilder(str).reverse().toString();",
        "sql select all": "SELECT * FROM table_name;"
    }
    for key, snippet in code_samples.items():
        if key in query.lower():
            return snippet
    return "Sorry, I don't have a code snippet for that yet."

# ===== Extract city dynamically =====
def extract_city(query):
    match = re.search(r'weather in (\w+)', query.lower())
    if match:
        return match.group(1).title()
    return None

def preprocess_input(user_input):
    user_input = user_input.lower()
    tokens = word_tokenize(user_input)
    stemmed = [stemmer.stem(token) for token in tokens]
    lemmatized = [lemmatizer.lemmatize(token) for token in tokens]
    return {"tokens": tokens, "stemmed": stemmed, "lemmatized": lemmatized}

# ===== Main chatbot function =====
def get_response(user_input):
    processed_input = preprocess_input(user_input)
    user_tokens = set(processed_input["lemmatized"])  # use set for faster lookup

    for intent in intents:
        for pattern in intent["patterns"]:
            pattern_tokens = set(preprocess_input(pattern)["lemmatized"])
            # Remove common stopwords to focus on keywords
            stopwords = {"the", "is", "a", "an", "in", "on", "at", "for", "me", "you", "of"}
            pattern_keywords = pattern_tokens - stopwords

            # Match if any keyword is in user input
            if pattern_keywords & user_tokens:
                response = random.choice(intent["responses"])

                # ===== Dynamic placeholders =====
                if "{time}" in response:
                    response = response.replace("{time}", datetime.datetime.now().strftime("%H:%M:%S"))

                if "{date}" in response:
                    response = response.replace("{date}", str(datetime.date.today()))

                if "{city}" in response and "{temp}" in response:
                    city = extract_city(user_input) or "Delhi"
                    weather_info = fetch_weather(city)
                    response = response.replace("{city}", city).replace("{temp}", weather_info)

                if "{news}" in response:
                    response = response.replace("{news}", fetch_news())

                if "{definition}" in response:
                    topic = re.sub(r'define', '', user_input, flags=re.IGNORECASE).strip()
                    response = response.replace("{definition}", fetch_definition(topic))

                if "{calculation}" in response:
                    expr = "".join([c for c in user_input if c.isdigit() or c in "+-*/."])
                    response = response.replace("{calculation}", calculate_expression(expr))

                if "{code}" in response:
                    response = response.replace("{code}", get_code_snippet(user_input))

                return response

    return "I'm not sure about that. Can you try rephrasing?"


