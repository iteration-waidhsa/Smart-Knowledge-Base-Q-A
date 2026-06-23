from model2vec import StaticModel
from langchain_core.embeddings import Embeddings
from typing import List


class Model2VecEmbeddings(Embeddings):
    def __init__(self, model_name: str = "minishlab/potion-base-8M"):
        self.model = StaticModel.from_pretrained(model_name)

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return self.model.encode(texts).tolist()

    def embed_query(self, text: str) -> List[float]:
        return self.model.encode([text])[0].tolist()


def get_embeddings() -> Model2VecEmbeddings:
    return Model2VecEmbeddings()
