import os
import base64
from dotenv import load_dotenv
from google import genai
from google.genai.types import GenerateContentConfig, Modality

print("🚀 Starting Image Summarization...")

# Load environment variables
load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("❌ Missing GOOGLE_API_KEY in .env file!")

print("✅ API Key loaded successfully.")

# Initialize client
client = genai.Client(api_key=api_key)

# Image file path
image_path = "sample.jpg"  # make sure this image exists in same folder
if not os.path.exists(image_path):
    raise FileNotFoundError(f"❌ Image file not found: {image_path}")

print(f"🖼️ Using image: {image_path}")

# Read & encode image
with open(image_path, "rb") as f:
    img_data = base64.b64encode(f.read()).decode("utf-8")

prompt = "Summarize the contents of this image briefly."

print("📤 Sending request to Gemini API...")

try:
    response = client.models.generate_content(
        model="gemini-1.5-flash",
        contents=[
            {
                "role": "user",
                "parts": [
                    {"mime_type": "image/jpeg", "inline_data": {"data": img_data}},
                    {"mime_type": "text/plain", "text": prompt}
                ]
            }
        ],
        config=GenerateContentConfig(
            response_modalities=[Modality.TEXT],
            temperature=0.2
        )
    )

    print("\n✅ RESPONSE RECEIVED:")
    print(response.candidates[0].content.parts[0].text)

except Exception as e:
    print(f"❌ Error: {e}")
