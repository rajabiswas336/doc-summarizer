import os
import google.generativeai as genai

genai.configure(
    api_key=os.getenv("GEMINI_API_KEY")
)

model = genai.GenerativeModel("gemini-2.5-flash")


def summarize_text(text, filename):

    prompt = f"""
    Summarize the following document in 5-10 sentences.

    Document Name: {filename}

    Document Content:
    {text[:10000]}
    """

    response = model.generate_content(prompt)

    return response.text