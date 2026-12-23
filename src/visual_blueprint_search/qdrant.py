from qdrant_client import QdrantClient, models
from qdrant_client.models import Distance, VectorParams, PointStruct
from typing import List, Final
from fastembed import TextEmbedding
from fastembed.rerank.cross_encoder import TextCrossEncoder

embedder_name = "BAAI/bge-small-en"
reranker_name = "Xenova/ms-marco-MiniLM-L-6-v2"
reranker = TextCrossEncoder(reranker_name)
collection_name = "collection_1"
reranker_threshold = -2

class Qdrant:
  def __init__(self):
    # TODO: change to local host
    # self.client = QdrantClient(":memory:") # running from RAM
    self.client = QdrantClient(host="localhost", port=6333)

  def create_collection(self):
    if not self.client.collection_exists(collection_name):
      self.client.create_collection(
        collection_name=collection_name,
        vectors_config=models.VectorParams(
          size=self.client.get_embedding_size(embedder_name),
          distance=models.Distance.COSINE) # dot product of 2 vectors (similarity in angle, not magnitude)
      )

  def embed(self, embed_text, payload):
    self.client.upload_collection(
      collection_name=collection_name,
      vectors=[models.Document(text=text, model=embedder_name) for text in embed_text],
      payload=payload,
      wait=True
      )
    print("Embedding finished.")
    
  def search(self, text, id):
    # semantic first stage retrieval search
    initial_ranking = self.client.query_points( 
      collection_name=collection_name,
      query=models.Document(
        text=text,
        model=embedder_name
      ),
      query_filter=models.Filter(must=[models.FieldCondition(key="document_id", match=models.MatchValue(value=str(id)))]),
      limit=15
    )
    payloads = [
      point.payload
      for point in initial_ranking.points
      if point.payload is not None
    ]

    search_texts = [payload["search_text"] for payload in payloads]
    final_ranking = [ # final filtered ranking
      {"score": float(score), "payload": payload}
      for payload, score in zip(payloads, reranker.rerank(text, search_texts))
      if score > reranker_threshold
    ]
    final_ranking.sort(key=lambda result: result["score"], reverse=True) # sort ranking, starting with highest score / most relevant answer
    return final_ranking
