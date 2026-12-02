import pymupdf as pdf
def main() -> None:
    doc = pdf.open("imports/PCH Notes.pdf")
    with open("output.text", "w", encoding="utf-8") as out:
        for page in doc:
            text = page.get_text()
            out.write(str(text))
            out.write("\f") # page delimitter
            print(text)
    doc.close()

model_name = "qwen3-vl:2b-instruct"
if __name__ == "__main__":
    main()