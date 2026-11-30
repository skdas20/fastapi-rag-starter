# How do I configure an answer provider?

The default extractive provider returns the best matching passage. The sparse vector store uses token overlap and cosine similarity. It stores the corpus in memory and does not install a database, download a model, or persist content.

To use the included chat adapter, set RAG_PROVIDER=chat, RAG_CHAT_URL to the full trusted HTTPS chat-completions endpoint, RAG_MODEL, RAG_PROVIDER_TOKEN, and a separate RAG_ACCESS_KEY. Query clients send the access key as an Authorization Bearer credential. The chat provider receives the question and selected passages. Keep sensitive data out of the corpus and configure an appropriate data-handling policy for the backend.

Implement the async AnswerProvider protocol to provide another adapter. The application passes the question and ranked documents and expects answer text. Citations list the passages supplied to the provider. They do not independently validate its output.

The defaults bind local development to loopback. For an internet-facing deployment, apply authentication, request size limits, rate limits and HTTPS at the gateway. Use a trusted sample corpus. The app does not serve the checkout or provide a document-upload endpoint.
