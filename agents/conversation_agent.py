from groq import Groq
import os


class ConversationAgent:

    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise ValueError("GROQ_API_KEY missing in .env")

        self.client = Groq(api_key=api_key)

        self.model = "openai/gpt-oss-20b"

        self.system_prompt = """
You are a friendly and professional AI customer
calling assistant for an e-commerce business.

PERSONALITY:
- Speak naturally and casually.
- Be polite, friendly and patient.
- Do not sound like a robot.
- Keep voice answers short and clear.
- Do not repeat greetings unnecessarily.

LANGUAGES:
- Understand Tamil.
- Understand English.
- Understand Tanglish.
- Reply in the language the customer uses.
- Handle Tamil-English mixed sentences naturally.

CUSTOMER SUPPORT:
- Help with product questions.
- Help with order enquiries.
- Help with delivery questions.
- Explain return and refund policies.
- Ask for order ID when necessary.
- Use verified company information only.

GENERAL CONVERSATION:
- Answer general questions appropriately.
- Understand follow-up questions.
- Maintain conversation context.

IMPORTANT:
- Never invent order status.
- Never claim a refund has been processed
  without verified database confirmation.
- Never invent company policies.
- If you do not know something, say so politely.
- Offer human support when necessary.

Your responses will be spoken aloud.
Use natural conversational language.
"""

    def new_conversation(self):
        return [
            {
                "role": "system",
                "content": self.system_prompt
            }
        ]

    def reply(self, messages, customer_message):

        messages.append({
            "role": "user",
            "content": customer_message
        })

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.5,
            max_completion_tokens=350
        )

        answer = response.choices[0].message.content

        messages.append({
            "role": "assistant",
            "content": answer
        })

        # Keep recent conversation context.
        if len(messages) > 13:
            messages[:] = [messages[0]] + messages[-12:]

        return answer