# NEXORA AI — Project Report

## 1. Project Title
NEXORA AI: Python-Based Interactive AI Assistant

## 2. Problem Statement
Users often switch between separate tools for conversational help, writing support, programming guidance and finding information in documents. This project explores a single interface that brings these tasks together.

## 3. Objectives
- Build a user-friendly AI assistant interface using Python.
- Provide separate workspaces for chat, writing, code guidance and document search.
- Demonstrate text processing and file extraction.
- Store chat records and user context using SQLite.
- Support optional integration with a generative AI API.

## 4. Technologies Used
Python, Streamlit, SQLite, regular expressions, pypdf, python-docx and optional Google Gemini API.

## 5. Modules
1. Overview dashboard
2. AI Chat with selectable assistant modes
3. Writing Studio
4. Code Assistant
5. Document Intelligence
6. Settings and personal memory

## 6. Implementation
The interface is developed using Streamlit. SQLite stores chat records and a small user memory field. The document module extracts text from supported files and ranks passages using keyword overlap. The assistant has an offline demo mode and an optional Gemini integration.

## 7. Testing Checklist
- [ ] App opens successfully.
- [ ] Overview dashboard loads.
- [ ] Chat accepts a message and returns a response.
- [ ] Writing Studio generates a draft.
- [ ] Code Assistant accepts code text.
- [ ] TXT file upload and search work.
- [ ] PDF and DOCX extraction work.
- [ ] Memory can be saved and retrieved.
- [ ] Optional API mode works when a valid key is configured.

## 8. Limitations
Offline responses are rule-based. Document search is keyword-based rather than semantic retrieval. Code is not executed. Voice interaction, authentication and a cloud database are not included.

## 9. Future Scope
- Add semantic search and retrieval-augmented generation (RAG).
- Add secure user authentication and cloud database storage.
- Add speech-to-text and text-to-speech.
- Add conversation export and richer analytics.
- Add automated tests and deployment monitoring.

## 10. Conclusion
NEXORA AI demonstrates how Python can be used to create a multi-workspace assistant application. It combines user interaction, text handling, document extraction, database operations and optional generative AI integration.
