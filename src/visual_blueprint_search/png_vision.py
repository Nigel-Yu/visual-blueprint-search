from google import genai
from dotenv import load_dotenv
import base64

png_prompt = """Read the attached handwritten math page and create a search record
that would help me find this page later.

Return only a valid JSON object with two fields:
- "summary": One or two sentences, at most 35 words. Name the main
  topic and the specific method, formula, or diagram shown on the page.
- "keywords": An array of up to five short search terms. Prefer specific
  phrases like "tangent half-angle identity" over broad ones like "math."

Use only details you can read clearly. Skip unclear symbols.
Do not solve, correct, or complete the work."""

def main():
  load_dotenv()
  client = genai.Client()

  file = client.files.upload(file="./imports/PCH Notes/PCH Notes-1.png")
  interaction = client.interactions.create(
      model="gemini-3.5-flash-lite",
      input=[
        {"type": "text", "text": png_prompt},
        {
            "type": "image",
            "uri": file.uri,
            "mime_type": file.mime_type
        }
    ]
  )
  print(interaction.output_text) # type: ignore

if __name__ == "__main__":
  main()