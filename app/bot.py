"""The support assistant: routes each message to the right action.

1. Human request  -> hand-off ticket
2. Order question -> order-status tool (asks for the order ID if missing)
3. Anything else  -> RAG: retrieve policy sections, answer only from them,
                     cite sources, and hand off when nothing relevant is found.
"""
import re
from dataclasses import dataclass, field

from . import config
from .retriever import Retriever
from .tools import find_order_id, format_order, lookup_order

HUMAN_RE = re.compile(r"\b(human|agent|real person|representative|talk to someone|complain)\b", re.I)
ORDER_RE = re.compile(r"\b(where is my order|order status|track|tracking|package|parcel|has my order shipped)\b", re.I)

SYSTEM_PROMPT = """You are the friendly customer-support assistant for {store}.
Answer ONLY using the store information below. If the answer is not in it, say you
are not sure and offer to connect the customer with a human agent. Keep answers
short (2-4 sentences), warm and specific. Never invent prices, dates or policies.

Store information:
{context}"""


@dataclass
class Reply:
    answer: str
    intent: str
    sources: list[str] = field(default_factory=list)
    handoff: bool = False


class SupportBot:
    def __init__(self, llm_client=None):
        self.retriever = Retriever(config.KNOWLEDGE_DIR)
        self.llm = llm_client if llm_client is not None else self._make_client()

    @staticmethod
    def _make_client():
        if not config.LLM_API_KEY:
            return None
        from openai import OpenAI
        return OpenAI(api_key=config.LLM_API_KEY, base_url=config.LLM_BASE_URL)

    def chat(self, message: str, history: list[dict] | None = None) -> Reply:
        history = history or []
        if HUMAN_RE.search(message):
            return Reply("Sure, I've passed your chat to a human agent. They're available "
                         "Mon–Fri, 9 AM–6 PM EST and will reply by email shortly.", "handoff", handoff=True)

        order_id = find_order_id(message)
        if order_id or ORDER_RE.search(message):
            if not order_id:
                return Reply("Happy to check that! What's your order ID? It looks like NG-1001 "
                             "and is in your confirmation email.", "order_status")
            order = lookup_order(order_id, config.ORDERS_CSV)
            if not order:
                return Reply(f"I couldn't find order {order_id}. Could you double-check the ID? "
                             "I can also connect you with a human agent.", "order_status")
            return Reply(format_order(order), "order_status", sources=["orders database"])

        hits = self.retriever.search(message, k=config.TOP_K)
        relevant = [(c, s) for c, s in hits if s >= config.MIN_SCORE]
        if not relevant:
            return Reply("I'm not sure about that one. Would you like me to connect you with "
                         "a human agent?", "unknown", handoff=True)

        sources = [f"{c.source} › {c.section}" for c, _ in relevant]
        if self.llm is None:  # no API key: answer with the best matching policy section
            top = relevant[0][0]
            return Reply(f"{top.section}: {top.text}", "faq", sources[:1])

        context = "\n\n".join(f"[{c.source} › {c.section}]\n{c.text}" for c, _ in relevant)
        messages = [{"role": "system", "content": SYSTEM_PROMPT.format(store=config.STORE_NAME, context=context)}]
        messages += history[-6:] + [{"role": "user", "content": message}]
        resp = self.llm.chat.completions.create(model=config.LLM_MODEL, messages=messages, temperature=0.2)
        return Reply(resp.choices[0].message.content.strip(), "faq", sources)
