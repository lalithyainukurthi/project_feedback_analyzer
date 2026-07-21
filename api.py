from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()  # Load environment variables from .env file
client = OpenAI()  # Initialize the OpenAI client

app = FastAPI()

#what the caller must SEND us
class Review(BaseModel):
    text: str


#we keep it small on purpose -> fewer tokens used
class Analysis(BaseModel):
    label: str  #"positive", "negative", "neutral"
    score: int  #1 (very bad) to 5 (excellent)
    theme: str  #one word: what the review is mainly about(e.g. "delivery")


@app.post("/analyze")
def analyze(review: Review):
    response = client.responses.parse(
        model="gpt-5-mini",
        input=[
            {
                "role": "system",
                "content": (
                    "Analyze the customer review. "
                    "Use a label of positive, negative, or neutral; a score from "
                    "1 (very bad) to 5 (excellent); and one lowercase word as the "
                    "main theme, such as delivery, taste, price, service, or quality."
                ),
            },
            {"role": "user", "content": review.text},
        ],
        text_format=Analysis,
    )
    return response.output_parsed
