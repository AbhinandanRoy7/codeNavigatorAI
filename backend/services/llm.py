import os


def answer_with_llm(question: str, context: str) -> str:
    """Use Gemeni API (google-genai) when `GEMINI_API_KEY` is set, otherwise fallback to a simple aggregator."""
    if os.getenv('GEMINI_API_KEY'):
        try:
            from google import genai
            client = genai.Client()
            prompt = (
                "You are a codebase assistant. Use ONLY the provided context to answer the question. "
                "Be concise, reference file paths, and explain the flow when applicable.\n\n"
                f"Context:\n{context}\n\nQuestion: {question}"
            )
            resp = client.models.generate_content(
                model="gemini-3-flash-preview",
                contents=prompt,
            )
            # response.text contains the generated text
            return getattr(resp, 'text', str(resp))
        except Exception:
            # On any generation error (quota, etc.) fall back to a deterministic summary using the retrieved context
            pass

    # Fallback: simple aggregator (no external LLM available or generation failed)
    parts = context.split("\n\n")[:5]
    files = set()
    for p in parts:
        for line in p.splitlines():
            if line.startswith("File:"):
                files.add(line.replace("File:", "").strip())
    summary = f"Found files: {', '.join(sorted(files))}\n\nTop snippets:\n" + "\n\n---\n\n".join(parts)
    return summary
