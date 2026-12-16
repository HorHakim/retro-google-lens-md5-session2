from groq import Groq
import base64
import os

import json

from dotenv import load_dotenv

class GoogleLensAgent:
    def __init__(self):
        load_dotenv()
        self.client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

    @staticmethod
    def encode_image(image_path):
      with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')


    @staticmethod
    def read_file(file_path):
        with open(file_path, "r") as file:
            return file.read()


    def ask_vlm(self, image_path):
        base64_image = GoogleLensAgent.encode_image(image_path)

        chat_completion = self.client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": GoogleLensAgent.read_file(file_path="./prompt_system.txt")},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{base64_image}",
                            },
                        },
                    ],
                }
            ],
            model="qwen/qwen3.8-27b",
            response_format={"type": "json_object"},
            temperature=0,

        )
        image_description = json.loads(chat_completion.choices[0].message.content)
        
        return image_description


if __name__ == "__main__":
    image_path = "example.jpeg"
    google_lens_agent_object = GoogleLensAgent()
    image_description = google_lens_agent_object.ask_vlm(image_path=image_path)
    print(image_description)