# Project Structure

```
.
├── app
│   ├── core
│   │   ├── __init__.py
│   │   ├── groq_agent.py
│   │   └── orchestrator.py
│   ├── memory
│   │   ├── __init__.py
│   │   ├── embeddings.py
│   │   └── long_term.py
│   ├── tools
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── web_scraper.py
│   │   └── web_search.py
│   ├── utils
│   │   ├── __init__.py
│   │   └── logger.py
│   └── __init__.py
├── config
│   ├── __init__.py
│   └── settings.py
├── data
│   ├── log
│   │   └── agent.log
│   └── vector_db
│       └── chroma.sqlite3
├── tests
│   ├── __init__.py
│   └── test_search.py
├── main.py
├── requirements.txt
└── requirements_freeze.txt
```
