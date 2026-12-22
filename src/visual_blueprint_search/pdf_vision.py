from google import genai
from dotenv import load_dotenv
import base64
import json

pdf_prompt = """Analyze the provided document and extract structured information optimized for semantic search, keyword search, and precise visual retrieval.
The objective is to help users locate specific information in their notes, even when their search queries use different terminology from the original document or describe a problem without naming the underlying concept.

Return only valid JSON using the following structure:

{
  "document_summary": "",
  "pages": [
    {
      "page_number": 1,
      "summary": "",
      "chunks": [
        {
          "heading": "",
          "topic": "",
          "search_text": "",
          "box_2d": [0, 0, 0, 0]
        }
      ]
    }
  ]
}

DOCUMENT AND PAGE SUMMARIES

- Summarize the entire document in 1–2 concise sentences.
- Include every page in its original order, starting from 1.
- Summarize each page in one concise sentence covering its major topics.
- Use an empty chunks array for blank pages.

CHUNKING AND ORGANIZATION

- Identify headings and subheadings using the document's visual structure.
- Preserve the original heading hierarchy using " / " as a separator.
- If no heading exists, infer a concise descriptive heading from the visible content.
- Divide each heading into independently searchable concepts.
- Create a separate chunk for each distinct concept, formula, theorem, definition, method, event, relationship, or application.
- If two pieces of information could answer different search queries independently, separate them into different chunks.
- Multiple chunks may share the same heading.
- Keep directly related explanations, supporting examples, diagrams, and derivation steps together.
- Avoid combining multiple concepts simply because they belong to the same subject or heading.
- Avoid creating excessively small chunks that lose their meaning without surrounding context.
- Keep each chunk within a single page.
- Preserve the parent heading when content clearly continues onto another page.
- Group chunks by heading in reading order and sort topics alphabetically within each heading.
- Avoid duplicate or substantially overlapping chunks.

TOPIC

- Assign each chunk a short, specific, descriptive topic.
- Use the most recognizable name of the concept.
- Include enough context to distinguish it from closely related concepts.
- Avoid vague topic names such as "Definitions and properties", "General formulas", or "Other information".
- Avoid combining unrelated topics into a single topic name.

SEARCH TEXT

The search_text field will be converted into a vector embedding and compared against natural-language search queries.

- Write 1–3 concise, information-dense sentences per chunk, preferably 30–70 words.
- Make each chunk understandable independently of the rest of the document.
- Prioritize information that distinguishes the concept from other closely related topics.
- Include the formal name, common synonyms, alternative terminology, and relevant abbreviations.
- Explain what the concept describes, what it accomplishes, and when it applies.
- Include the type of problem, question, or situation the concept can help address.
- Anticipate how someone unfamiliar with the formal terminology might describe or search for the concept.
- Include both technical and intuitive descriptions where useful.
- Preserve important formulas, mathematical expressions, symbols, names, dates, reactions, conditions, and relationships.
- Preserve symbolic expressions in their original mathematical form alongside concise natural-language explanations.
- Describe meaningful information contained in diagrams, graphs, tables, illustrations, and annotations.
- Include relevant causes, effects, comparisons, mechanisms, and dependencies where applicable.
- Use specific and distinctive vocabulary to improve differentiation between similar topics.
- Avoid generic introductory phrases such as "This section discusses" or "Notes about".
- Avoid repetitive wording, excessive synonyms, keyword stuffing, and unnecessary background information.
- Exclude page numbers, spatial positions, and document metadata from search_text.
- Do not introduce unsupported facts when generating alternative descriptions.

SPATIAL POSITION

- Provide a bounding box identifying the exact location of each chunk on its page.
- Use the format [y_min, x_min, y_max, x_max].
- Normalize coordinates to integers between 0 and 1000 relative to the full page.
- The top-left corner is (0, 0) and the bottom-right corner is (1000, 1000).
- y_min represents the top edge.
- x_min represents the left edge.
- y_max represents the bottom edge.
- x_max represents the right edge.
- Use the smallest rectangle that fully contains the relevant content.
- Include associated formulas, explanations, examples, and diagrams.
- Exclude unrelated neighboring content, empty space, and shared parent headings.
- Distinguish between separate columns and adjacent sections.
- Avoid excessive overlap between bounding boxes.
- Create separate chunks for spatially disconnected content when combining them would include unrelated information.
- Return null if the position cannot be determined reliably.

ACCURACY AND CONSISTENCY

- Treat the visible document as the primary source of information.
- Prioritize visible handwriting and printed content over inaccurate embedded OCR text.
- Preserve mathematical signs, inequalities, exponents, subscripts, fractions, and chemical notation accurately.
- Do not silently correct the author's work.
- Do not invent missing information, examples, formulas, or conclusions.
- Omit illegible details rather than guessing.
- Use consistent terminology and formatting throughout the document.
- Ensure every meaningful searchable concept is represented.
- Before returning the result, verify that each chunk represents one independently searchable concept, contains distinctive search text, and has an appropriate bounding box.

OUTPUT

- Return valid JSON only.
- Follow the specified structure exactly.
- Escape special characters correctly for JSON.
- Do not include Markdown, code fences, explanations, or additional fields."""

def get_json(name):
  path = "imports/" + name
  load_dotenv()
  client = genai.Client()
  with open(path, 'rb') as f:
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
    ],
    response_format={
      "type": "text",
      "mime_type": "application/json"
    }
  )
  # print(interaction.output_text)
  try:
    return json.loads(interaction.output_text) # type: ignore
  except:
    print("Error encountered in vision pipeline: Retrying...")
    return get_json(path)

# if __name__ == "__main__":
#   get_json()