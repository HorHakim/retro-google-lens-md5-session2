from groq import Groq
from dotenv import load_dotenv

import base64
import os


class Agent:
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
