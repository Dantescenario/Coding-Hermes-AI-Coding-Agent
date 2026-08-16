from app.services.retriever import Retriever
from app.services.prompt_builder import PromptBuilder
from app.services.llm_service import LLMService


class CodingHermesAgent:

    def __init__(
        self,
        retriever: Retriever,
        prompt_builder: PromptBuilder,
        llm_service: LLMService,
    ):

        self.retriever = retriever
        self.prompt_builder = prompt_builder
        self.llm_service = llm_service

    def ask(
        self,
        query: str,
        top_k: int = 5,
    ) -> str:

        # 1. Retrieve relevant code
        results = self.retriever.search(
            query=query,
            top_k=top_k,
        )

        # 2. Build prompt with code context
        prompt = self.prompt_builder.build(
            query=query,
            results=results,
        )

        # 3. Ask the LLM
        response = self.llm_service.generate(
            prompt=prompt,
        )

        return response