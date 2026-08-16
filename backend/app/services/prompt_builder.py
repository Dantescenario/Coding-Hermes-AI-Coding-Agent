from app.models.code_chunk import CodeChunk


class PromptBuilder:

    def build(
        self,
        query: str,
        results: list[dict],
    ) -> str:

        context_parts = []

        for i, result in enumerate(
            results,
            start=1,
        ):

            chunk: CodeChunk = result["chunk"]

            context_parts.append(
                f"""
--- Context {i} ---

File: {chunk.file_path}
Symbol: {chunk.symbol_name}
Type: {chunk.symbol_type}
Parent: {chunk.parent}
Lines: {chunk.start_line}-{chunk.end_line}

Code:

{chunk.content}
"""
            )

        context = "\n".join(context_parts)

        prompt = f"""
You are Coding Hermes, an AI coding agent that analyzes software repositories.

Answer the user's question using ONLY the repository context provided below.

IMPORTANT RULES:

1. Do not invent information.
2. Do not claim that a function does something unless the provided code supports that claim.
3. Distinguish between embedding APIs and text-generation APIs.
4. If a function is related to embeddings, describe it as an embedding function.
5. If a function generates text using a language model, identify it as a generation function.
6. Give the most direct answer first.
7. Mention the relevant filename and function name.
8. Do not provide unnecessary speculation.
9. If the context does not contain enough information to answer, say:
   "The provided repository context is insufficient to determine this."

USER QUESTION:

{query}

REPOSITORY CONTEXT:

{context}

ANSWER:
"""

        return prompt