<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:6366f1,100:06b6d4&height=200&section=header&text=E-commerce%20Support%20Chatbot&fontSize=40&fontColor=ffffff&animation=fadeIn&fontAlignY=38" />

<a href="https://git.io/typing-svg"><img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=22&pause=1000&color=6366F1&center=true&vCenter=true&width=650&lines=24%2F7+AI+Support+for+Online+Stores;RAG+answers+with+cited+sources;Live+order+tracking+by+ID;Smart+human+handoff+%E2%80%94+no+made-up+policies" alt="Typing SVG" /></a>

<p>
<img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" />
<img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" />
<img src="https://img.shields.io/badge/scikit--learn-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white" />
<img src="https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black" />
<img src="https://img.shields.io/badge/pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white" />
</p>

</div>

A 24/7 AI support assistant for an online store. It answers shipping, returns, payment and product questions **only from the store's own policies** (RAG, with sources shown), checks **live order status** by order ID, and **hands off to a human agent** when it isn't sure, so it never makes up a policy.

Comes with a **FastAPI backend** and a **one-line embeddable chat widget** that works on Shopify, WordPress/WooCommerce or any website.

> Demo uses a fictional store ("NovaGear") and sample orders.

## Features
- **RAG over store knowledge:** Markdown policy files are split by section, so every answer cites the exact policy it used.
- **Order-status tool:** detects order IDs like `NG-1001` and looks them up (CSV stands in for the Shopify/WooCommerce API).
- **Safe fallback:** low-confidence or off-topic questions trigger a human handoff and are not answered with a guess.
- **Any LLM provider:** works with any OpenAI-compatible API (Groq free tier, OpenAI, OpenRouter). Without an API key it still runs and replies with the best matching policy section.
- **Embeddable widget:** vanilla JS, no framework, mobile friendly.
- **Tested:** 8 pytest tests cover routing, retrieval, handoff and the LLM prompt.

## Architecture
```
Website widget (widget.js) ──POST /chat──► FastAPI (app/api.py)
                                              │
                                        SupportBot (app/bot.py)
                     ┌────────────────────────┼─────────────────────────┐
              human request?           order question?              anything else
                     │                        │                          │
               handoff ticket        tools.lookup_order()       Retriever (TF-IDF, cited)
                                                                         │
                                                              LLM answers from context only
```

## Run it
```bash
pip install -r requirements.txt
cp .env.example .env          # add an LLM key (optional)
uvicorn app.api:app --reload
```
Open http://127.0.0.1:8000, click the chat bubble, and try:
- "Where is my order NG-1001?"
- "Can I return earbuds I already opened?"
- "Do you ship to Canada and how much?"
- "I want to talk to a human"

Tests: `python -m pytest -q`

## Adapting it to a real store
1. Replace the files in `data/knowledge/` with the store's FAQ and policies.
2. Swap `tools.lookup_order()` for the Shopify Admin API or WooCommerce REST API.
3. Point the handoff to email, Slack, Zendesk or Gorgias.
4. Deploy (Render, Railway or a VPS) and paste the `<script>` tag into the site theme.

## Tech
Python · FastAPI · scikit-learn (TF-IDF retrieval) · OpenAI-compatible LLM API · JavaScript widget · pytest

<div align="center">
<img src="https://capsule-render.vercel.app/api?type=waving&color=0:06b6d4,100:6366f1&height=120&section=footer" />
</div>
