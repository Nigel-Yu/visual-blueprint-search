from google import genai
from dotenv import load_dotenv
import base64

pdf_prompt = """Index the attached notes PDF for search. Return only valid JSON without
Markdown fences, using this structure:

{
  "document_summary": "",
  "pages": [
    {
      "page_number": 1,
      "summary": "",
      "chunks": [
        {"heading": "", "search_text": ""}
      ]
    }
  ]
}

Briefly summarize what the document covers and how it is organized.

Include every page once, in PDF order, numbered from 1. Give each page
a one-sentence summary of its main topics. For a blank or unreadable
page, use an empty summary and an empty chunks array.

Read each page to the bottom. Create chunks in reading order using the
visible headings and subheadings. Split broad sections into topics
someone might search for separately. Keep each chunk on one page and
keep related explanations and examples together.

Use a short heading path with levels separated by " / ". Preserve
visible parent headings when a section clearly continues across pages.
Add a descriptive topic label when the original heading is missing
or too broad.

Write 1–2 compact sentences per chunk. Include the details someone
would search for, such as names, dates, events, causes, definitions,
formulas, reactions, conditions, or methods. Include diagram or table
details when they help identify the topic. Avoid repeating the heading.

Use only content visible on the assigned page. If embedded PDF text
disagrees with the visible notes, trust the visible notes. Copy exact
wording or notation only when clear. Skip unclear details."""

def main():
  load_dotenv()
  client = genai.Client()
  with open("./imports/PCH Notes.pdf", 'rb') as f:
    pdf_bytes = f.read()

  interaction = client.interactions.create(
    model="gemini-3.5-flash-lite",
    input=[
        {
            "type": "document",
            "data": base64.b64encode(pdf_bytes).decode('utf-8'),
            "mime_type": "application/pdf"
        },
        {"type": "text", "text": pdf_prompt}
    ]
)
  print(interaction.output_text)

if __name__ == "__main__":
  main()