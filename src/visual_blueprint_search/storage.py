import json
from pathlib import Path
import hashlib
import uuid
from shutil import copyfile
from datetime import datetime as dt

folder_path = Path("data/documents")
# saved = PDF copied; extracted = vision done; indexed = embedding done; failed = failed
statuses = ["saved", "extracted", "indexed", "failed"]

def add_to_documents(document_name):
  document_path = Path("imports") / document_name
  hash = get_hash(document_path)
  old_id = get_document_id_by_hash(hash)
  if (old_id is not None): # prevent duplicate document creation
    print("Document already exists.")
    return old_id;
  
  document_id = uuid.uuid4() # generates random uuid for each document
  new_document_path = get_new_document_path(document_id)
  new_document_path.mkdir(parents=True) # makes new folder for each document, creates parent directories if missing

  # original.pdf
  copyfile(document_path, new_document_path / "original.pdf")
  
  # metadata.json
  data = {"document_id": str(document_id),
          "file_hash": hash,
          "original_file_name": document_name,
          "created_at": str(dt.now()),
          "status": "saved" 
          } 
  with open(new_document_path / "metadata.json", "w", encoding="utf-8") as f:
    json.dump(data, f, indent=4)
    
  return str(document_id)
  
# returns document id by searching for matching hash codes, returns none if not found
def get_document_id_by_hash(hash):
  for path in folder_path.glob("*/metadata.json"):
    data = json.load(path.open())
    if (data["file_hash"] == hash):
      return data["document_id"]
  return None

def edit_document_status(document_id, new_status):
  if (new_status not in statuses):
    print("Invalid status.")
    return False
  path = get_new_document_path(document_id) / "metadata.json"
  with open(path, "r", encoding="utf-8") as f:
    data = json.load(f)
  data["status"] = new_status
  with open(path, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=4)

def get_document_status(document_id):
  with open(get_new_document_path(document_id) / "metadata.json", "r", encoding="utf-8") as f:
    return json.load(f)["status"]

# saves vision extraction json
def save_extraction(document_id, extracted_document):
  with open(get_new_document_path(document_id) / "extraction.json", "w", encoding="utf-8") as f:
    json.dump(extracted_document, f, indent=4)
    edit_document_status(document_id, "extracted")

def get_extraction(document_id):
  with open(get_new_document_path(document_id) / "extraction.json", "r", encoding="utf-8") as f:
    return json.load(f)
  
def get_hash(path):
  with open(path, "rb") as f: # read only binary mode
    digest = hashlib.file_digest(f, "sha256")
    return digest.hexdigest()

# returns subfoler path to document with id
def get_new_document_path(id):
  return folder_path / Path(str(id))

 
if __name__ == "__main__":
  add_to_documents("Test 1.pdf")