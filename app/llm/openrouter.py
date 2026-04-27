from openai import OpenAI

from app.rag.loader import KnowledgeDoc


class OpenRouterClient:
    def __init__(
        self,
        api_key: str,
        model: str,
        base_url: str,
        temperature: float,
        timeout: int,
        use_stub: bool = False,
    ) -> None:
        self.api_key = api_key
        self.model = model
        self.temperature = temperature
        self.timeout = timeout
        self.use_stub = use_stub
        self.client = None
        if not use_stub and api_key:
            self.client = OpenAI(api_key=api_key, base_url=base_url, timeout=timeout)

    def generate(
        self,
        question: str,
        context_docs: list[KnowledgeDoc],
        history: list[dict[str, str]],
    ) -> str:
        if self.use_stub:
            return self._stub_answer(question, context_docs)
        if not self.client:
            raise RuntimeError("OPENROUTER_API_KEY не настроен")
        context = "\n\n".join([f"[{doc.source}] {doc.text}" for doc in context_docs])
        history_text = "\n".join(
            [f"{item['role']}: {item['content']}" for item in history[-6:]]
        )
        messages = [
            {
                "role": "system",
                "content": (
                    "Ты консультант по программе CdekStart. "
                    "Отвечай только фактами из блока КОНТЕКСТ. "
                    "Если факта нет, ответь: 'В базе знаний нет данных по этому вопросу.' "
                    "Не добавляй сведения от себя."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"ИСТОРИЯ ДИАЛОГА:\n{history_text or 'нет'}\n\n"
                    f"ВОПРОС:\n{question}\n\n"
                    f"КОНТЕКСТ:\n{context}"
                ),
            },
        ]
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=self.temperature,
        )
        content = response.choices[0].message.content
        if not content:
            return "В базе знаний нет данных по этому вопросу."
        return content.strip()

    def _stub_answer(self, question: str, context_docs: list[KnowledgeDoc]) -> str:
        if not context_docs:
            return "В базе знаний нет данных по этому вопросу."
        joined = " ".join(doc.text for doc in context_docs)
        return f"Ответ по базе знаний: {joined}"
