from dify_plugin.entities.model import EmbeddingInputType
from dify_plugin.entities.model.text_embedding import TextEmbeddingResult
from dify_plugin.interfaces.model.openai_compatible.text_embedding import (
    OAICompatEmbeddingModel,
)

from models.clod_common import with_clod_endpoint


class ClodEmbeddingModel(OAICompatEmbeddingModel):
    """CLoD embedding models over the OpenAI-compatible /v1/embeddings endpoint."""

    def _invoke(
        self,
        model: str,
        credentials: dict,
        texts: list[str],
        user: str | None = None,
        input_type: EmbeddingInputType = EmbeddingInputType.DOCUMENT,
    ) -> TextEmbeddingResult:
        return super()._invoke(
            model=model,
            credentials=with_clod_endpoint(credentials),
            texts=texts,
            user=user,
            input_type=input_type,
        )

    def validate_credentials(self, model: str, credentials: dict) -> None:
        super().validate_credentials(model, with_clod_endpoint(credentials))
