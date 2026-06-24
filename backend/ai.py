import os
import google.generativeai as genai

# ── Gemini Setup ─────────────────────────────────────
genai.configure(api_key=os.environ.get("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-1.5-flash")  # free model


def get_answer(question: str, chunks: list) -> str:
    context = "\n\n---\n\n".join(chunks)

    prompt = f"""You are a helpful assistant.
Answer the question based ONLY on the context below.
If the answer is not in the context, say "I couldn't find that in the document."

Context:
{context}

Question: {question}
Answer:"""

    response = model.generate_content(prompt)
    return response.text.strip()