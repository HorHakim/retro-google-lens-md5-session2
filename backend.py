from agent import Agent

from urllib.parse import urlencode
import json



class GoogleLensAgent(Agent):
    def __init__(self):
        super().__init__()

    def ask_vlm(self, image_path):
        base64_image = Agent.encode_image(image_path)

        chat_completion = self.client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": Agent.read_file(file_path="./prompt_system.txt")},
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


    def get_google_lens_outputs(self, image_path):
        image_description = self.ask_vlm(image_path=image_path)

        description, confiance = image_description["description"], image_description["confiance"]
        url = "https://www.google.com/search?" + urlencode({"q": description})
        return description, confiance, url

if __name__ == "__main__":
    image_path = "example.jpeg"
    google_lens_agent_object = GoogleLensAgent()
    description, confiance, url = google_lens_agent_object.get_google_lens_outputs(image_path=image_path)
    print(url)