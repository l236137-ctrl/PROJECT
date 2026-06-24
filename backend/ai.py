import os
from openai import OpenAI

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

def get_answer(question: str, chunks: list[str]) -> str:
    context = "\n\n---\n\n".join(chunks)

    prompt = f"""You are a helpful assistant.
Answer the question based ONLY on the context below.
If the answer is not in the context, say "I couldn't find that in the document."

Context:
{context}

Question: {question}
Answer:"""

    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=500,
    )

    return response.choices[0].message.content.strip()