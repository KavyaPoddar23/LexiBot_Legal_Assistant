# LexiBot — Legal Document Assistant

An intelligent chatbot built with Streamlit that helps users understand legal documents and get real-time legal information.

## Use Case
Legal documents are complex and hard to understand for most people. LexiBot lets users upload any legal PDF — contracts, agreements, loan forms — and ask plain English questions about it. It also fetches live legal information from the web when needed.

## Features
- RAG (Retrieval-Augmented Generation) — ask questions about uploaded legal PDFs
- Live web search — fetches real-time legal updates via Tavily
- Concise / Detailed response modes
- Clean dark UI built with Streamlit

## Tech Stack
- Streamlit — UI framework
- Groq (LLaMA 3.3) — LLM for generating responses
- Sentence Transformers — text embeddings
- FAISS — vector similarity search
- Tavily — live web search
- PyMuPDF — PDF text extraction

## Project Structure
legal_chatbot/
├── config/config.py       
├── models/llm.py          
├── models/embeddings.py   
├── utils/rag_utils.py     
├── utils/search_utils.py  
└── app.py                 

## Setup
1. Clone the repository
2. Create a virtual environment: python -m venv venv
3. Activate it: venv\Scripts\activate
4. Install dependencies: pip install -r requirements.txt
5. Create a .env file with your API keys:
   GROQ_API_KEY=your_groq_key
   TAVILY_API_KEY=your_tavily_key
6. Run: streamlit run app.py