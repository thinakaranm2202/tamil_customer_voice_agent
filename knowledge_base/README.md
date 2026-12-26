# TamilCart Demo Knowledge Base

These six UTF-8 text files are fictional sample data for the TamilCart voice-agent project.

Files:
- company_info.txt
- products.txt
- delivery_policy.txt
- return_refund_policy.txt
- faq.txt
- support_policy.txt

Important:
All prices, delivery estimates, warranties, and policies are fictional test values.
Do not present them as real commercial commitments.

Suggested next development step:
1. Load and chunk these files in Python.
2. Create multilingual embeddings.
3. Store embeddings in ChromaDB.
4. Retrieve relevant chunks for each recognized customer question.
5. Pass retrieved context to Groq before generating a spoken response.
