import cv2
import numpy as np
from google import genai
from google.genai import types
from app.config.config import API_KEY

# Khởi tạo client
client = genai.Client(api_key=API_KEY)

def analyze_image(image_array: np.ndarray, prompts: list[str]) -> str:
    """
    Hàm phân tích ảnh bằng Gemini, đầu vào là numpy array và nhiều prompt.
    """
    success, encoded_image = cv2.imencode(".jpg", image_array)
    if not success:
        raise ValueError("Không thể mã hóa ảnh sang JPEG")
    
    image_bytes = encoded_image.tobytes()
    image_part = types.Part.from_bytes(data=image_bytes, mime_type="image/jpeg")

    contents = prompts + [image_part]

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=contents,
    )

    return response.text
