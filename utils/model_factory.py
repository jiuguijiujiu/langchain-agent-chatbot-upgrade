from abc import ABC, abstractmethod
from langchain_community.chat_models.tongyi import ChatTongyi
from langchain_core.embeddings import Embeddings
from langchain_core.language_models import BaseChatModel
from utils.config_handler import model_config
from langchain_community.embeddings import DashScopeEmbeddings


class BaseModelFactory(ABC):
    @abstractmethod
    def get_model(self):
        pass


class ChatModelFactory(BaseModelFactory):
    def get_model(self) -> BaseChatModel:
        return ChatTongyi(model=model_config['chat_model_name'], max_retries=3, streaming=True)


class EmbeddingModelFactory(BaseModelFactory):
    def get_model(self) -> Embeddings:
        return DashScopeEmbeddings(model=model_config['embedding_model_name'], max_retries=3)


# chat_model对象
chat_model = ChatModelFactory().get_model()
# embedding_model对象
embedding_model = EmbeddingModelFactory().get_model()