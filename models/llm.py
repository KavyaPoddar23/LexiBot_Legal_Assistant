from groq import Groq
from config.config import GROQ_API_KEY, GROQ_MODEL, CONCISE_INSTRUCTION, DETAILED_INSTRUCTION


client = Groq(api_key=GROQ_API_KEY)


def get_response(messages, mode="concise"):
    try:
        if mode == "concise":
            system_prompt = CONCISE_INSTRUCTION
        else:
            system_prompt = DETAILED_INSTRUCTION

        full_messages = [{"role": "system", "content": system_prompt}] + messages

        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=full_messages,
            temperature=0.7,
            max_tokens=1024
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"Something went wrong while generating a response: {str(e)}"


def get_rag_response(query, context, mode="concise"):
    try:
        if mode == "concise":
            style = CONCISE_INSTRUCTION
        else:
            style = DETAILED_INSTRUCTION

        system_prompt = f"""You are a helpful legal document assistant. 
Use the following document context to answer the user's question accurately.
If the answer is not found in the context, say so honestly.
{style}

Context:
{context}
"""
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": query}
        ]

        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=messages,
            temperature=0.5,
            max_tokens=1024
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"Something went wrong while generating a response: {str(e)}"