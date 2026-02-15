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

## Project Structure


├── app
│   ├── core          # Core logic (Agent, Orchestrator)
│   ├── memory        # Memory management (Embeddings, Vector DB)
│   ├── tools         # Tools (Web Scraper, Search, etc.)
│   └── utils         # Utilities (Logger, etc.)
├── config            # Configuration settings
├── data              # Data storage (Logs, Vector DB)
├── tests             # Unit tests
├── main.py           # CLI Entry point
├── streamlit_app.py  # Streamlit App Entry point
├── requirements.txt  # Project dependencies
└── README.md         # Project documentation
```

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


