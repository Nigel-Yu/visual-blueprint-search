import json
from pathlib import Path
import hashlib
import uuid
from shutil import copyfile
from datetime import datetime as dt

folder_path = Path("data/documents")

def get_hash(path):
  with open(path, "rb") as f: # read only binary mode
    digest = hashlib.file_digest(f, "sha256")
    return digest.hexdigest()
  
# returns subfoler path to document with id
def get_new_document_path(id):
  return folder_path / Path(str(id))

def add_to_documents(document_name):
  document_path = Path("imports") / document_name
  hash = get_hash(document_path)
  if (get_document_id_by_hash(hash) is not None): # prevent duplicate document creation
    print("Document already exists.")
    return;
  
  document_id = uuid.uuid4() # generates random uuid for each document
  new_document_path = get_new_document_path(document_id)
  new_document_path.mkdir() # makes new folder for each document

  # original.pdf
  copyfile(document_path, new_document_path / "original.pdf")
  
  # metadata.json
  data = {"document_id": str(document_id),
          "file_hash": get_hash(document_path),
          "original_file_name": document_name,
          "created_at": str(dt.now()),
          "status": "saved" # saved = PDF copied; extracted = vision done; indexed = embedding done; failed = failed
          } 
  with open(new_document_path / "metadata.json", "w", encoding="utf-8") as f:
    json.dump(data, f, indent=4)
  
# returns document id by searching for matching hash codes, returns none if not found
def get_document_id_by_hash(hash):
  for path in folder_path.glob("*/metadata.json"):
    data = json.load(path.open())
    if (data["file_hash"] == hash):
      return data["document_id"]
  return None

# returns document id by searching for matching file names, returns none if not found
def get_document_id_by_name(name):
  for path in folder_path.glob("*/metadata.json"):
    data = json.load(path.open())
    if (data["original_file_name"] == name):
      return data["document_id"]

# saves vision extraction json
def save_extraction(document_name, extracted_document):
  document_id = get_document_id_by_name(document_name)
  with open(get_new_document_path(document_id) / "extraction.json", "w", encoding="utf-8") as f:
    json.dump(extracted_document, f, indent=4)
   
  
if __name__ == "__main__":
  add_to_documents("Test 1.pdf")