Multi-Agent RAG Assistant

Author: Harsha CB

About the Project

Multi-Agent RAG Assistant is an AI-powered application that uses multiple AI agents to retrieve information, process user queries, and generate intelligent responses.

The project combines Retrieval-Augmented Generation (RAG) with AI agents to provide more accurate and context-aware results.

Technologies Used

- Python
- Groq LLM
- CrewAI
- RAG (Retrieval-Augmented Generation)
- Vector Database
- n8n Automation
- IMAP and SMTP Email Integration
- A2A Agent Communication

Key Features

- Multi-agent AI architecture.
- Intelligent document retrieval.
- Context-aware AI responses.
- Groq LLM integration.
- Automated workflows using n8n.
- Email verification and notifications.
- Agent-to-agent communication.

Installation

1. Clone the repository.

2. Install the required dependencies:
   
   "pip install -r requirements.txt"

3. Create your environment file:
   
   "Copy-Item .env.example .env"

4. Add your API keys and configuration details to ".env".

5. Run the connectivity test:
   
   "python scripts/groq_connectivity.py"

Environment Variables

Configure the following in your ".env" file:

- GROQ_API_KEY
- GROQ_MODEL
- N8N_WEBHOOK_URL
- N8N_APPROVAL_WEBHOOK_URL
- TEST_INBOX_EMAIL
- TEST_INBOX_PASSWORD
- SMTP_USER
- SMTP_PASSWORD

Author

Harsha CB

AI Developer | Python | Generative AI | Multi-Agent Systems
