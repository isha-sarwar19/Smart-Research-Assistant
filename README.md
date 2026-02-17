# Smart Research Assistant

A smart research assistant powered by Groq, designed to help you find information quickly and efficiently. It uses local embeddings and a vector database to provide relevant answers.

## Features

- **Multi-Source Research**: Integrates search capabilities with Groq and Wikipedia.
- **Local Embeddings**: Uses `sentence-transformers` and `ChromaDB` for efficient, local vector storage and retrieval.
- **Web Scraping**: extract content from web pages using `requests` and `BeautifulSoup`.
- **CLI Interface**: A user-friendly command-line interface built with `Rich`.
- **Wikipedia Search**: Uses Wikipedia API for factual information retrieval.
- **Web Interface**: A clean web interface built with `Streamlit`.
- **Environment Management**: Secure configuration using `.env` files.
- **Deep Research**: Built-in `WebCrawlerTool` for recursive web crawling and deep research.
- **REST API**: Fully functional `FastAPI` server exposing the agent as a RESTful API.



## Prerequisites

- Python 3.10+
- Groq API Key

## Installation

1.  **Clone the repository:**
    ```bash
    git clone <repository_url>
    cd smart-research-assistant
    ```

2.  **Create a virtual environment (optional but recommended):**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Set up environment variables:**
    Create a `.env` file in the root directory and add your Groq API key:
    ```env
    GROQ_API_KEY=your_api_key_here
    ```

## Usage

### Command Line Interface (CLI)

Run the main application:
```bash
python main.py
```

### Web Interface (Streamlit)

Run the Streamlit app:
```bash
streamlit run streamlit_app.py
```

### API Server (FastAPI)

Run the REST API server:
```bash
uvicorn app.api.main:app --reload
```
The API will be available at `http://localhost:8000`.
- **Documentation**: `http://localhost:8000/docs`
- **Query Endpoint**: `POST /api/v1/query`


