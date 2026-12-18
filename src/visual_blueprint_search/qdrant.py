from qdrant_client import QdrantClient, models
from qdrant_client.models import Distance, VectorParams, PointStruct
from typing import List, Final
from fastembed import TextEmbedding
from fastembed.rerank.cross_encoder import TextCrossEncoder

embedder_name = "BAAI/bge-small-en"
reranker_name = "Xenova/ms-marco-MiniLM-L-6-v2"
reranker = TextCrossEncoder(reranker_name)
collection_name = "collection_1"


class Qdrant:
  def __init__(self):
    self.client = QdrantClient(":memory:") # running from RAM
    
  def create_collection(self):
    # client = QdrantClient(url="http://localhost:6333")
    self.client.create_collection(
      collection_name=collection_name,
      vectors_config=models.VectorParams(size=self.client.get_embedding_size(embedder_name), distance=models.Distance.COSINE)
    )

  def embed(self, embed_text, payload):
    self.client.upload_collection(
      collection_name=collection_name,
      vectors=[models.Document(text=text, model=embedder_name) for text in embed_text],
      payload=payload
      )
    print("Embedding finished.")
    
  def search (self, text):
    initial_ranking = self.client.query_points( # semantic search from embeddings to narrow down possible candidates
      collection_name=collection_name,
      query=models.Document(
        text=text,
        model=embedder_name
      ),
      limit=5
    )
    initial_list = [
      point.payload["search_text"]
      for point in initial_ranking.points
      if point.payload is not None and "search_text" in point.payload
    ]
    new_scores = list(
    reranker.rerank(text, initial_list)
    )  # returns scores between query and each document

    ranking = [
        (i, score) for i, score in enumerate(new_scores)
    ]  # saving document indices
    ranking.sort(
        key=lambda x: x[1], reverse=True
    )  # sorting them in order of relevance defined by reranker
    return initial_list[ranking[0][0]]
