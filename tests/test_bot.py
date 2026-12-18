from types import SimpleNamespace

from app.bot import SupportBot


class FakeLLM:
    """Stands in for the LLM so tests run offline and check what the bot sends."""
    def __init__(self):
        self.last_messages = None
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self._create))

    def _create(self, model, messages, temperature):
        self.last_messages = messages
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="ok"))])


bot = SupportBot(llm_client=None)


def test_order_status_shipped():
    r = bot.chat("Where is my order NG-1001?")
    assert r.intent == "order_status" and "shipped" in r.answer and "1Z999AA10123456784" in r.answer


def test_order_asks_for_id():
    r = bot.chat("can you track my package")
    assert r.intent == "order_status" and "order ID" in r.answer


def test_unknown_order():
    assert "couldn't find" in bot.chat("status of ng 9999").answer


def test_handoff():
    assert bot.chat("I want to talk to a human").handoff


def test_rag_returns_policy():
    r = bot.chat("can I return earbuds I already opened?")
    assert r.intent == "faq" and any("returns.md" in s for s in r.sources)


def test_rag_shipping_typo():
    r = bot.chat("do u ship internationaly to canada")
    assert any("shipping.md" in s for s in r.sources)


def test_off_topic_hands_off():
    r = bot.chat("what's the weather on mars tomorrow")
    assert r.intent == "unknown" and r.handoff


def test_llm_gets_only_retrieved_context():
    fake = FakeLLM()
    b = SupportBot(llm_client=fake)
    b.chat("how long do refunds take?")
    system = fake.last_messages[0]["content"]
    assert "Refunds" in system and "Answer ONLY using the store information" in system
