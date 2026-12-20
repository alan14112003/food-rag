# Food RAG System

A modular RAG system for food recipe retrieval with English support and AI-powered response generation.

## Features
- **English Support**: Optimized for English queries.
- **AI Response**: Generates natural language suggestions using Google's Gemini LLM (`gemini-1.5-flash`).
- **Ingredient Prioritization**: Ranks recipes based on ingredient availability (Exact Match > Partial Match > Semantic Match).
- **Modular Architecture**: Clean code structure with separated concerns.

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Set API Key:
   You need a Google API Key to use the AI features.
   - **Windows (PowerShell)**: `$env:GOOGLE_API_KEY = "your_api_key"`
   - **Linux/Mac**: `export GOOGLE_API_KEY="your_api_key"`

3. Ensure data file exists:
   - Place `cleaned_food_recipes.csv` in the project root.

## Usage

### Interactive Mode
Run the system in interactive mode to ask multiple questions:
```bash
python main.py
```

### Single Query
Run a single query directly from the command line:
```bash
python main.py --query "chicken and tomato"
```

### Rebuild Index
Force rebuild the FAISS index (useful if data changes):
```bash
python main.py --rebuild
```

## Project Structure
```
project/
├── core/
│   ├── config.py           # Configuration
│   ├── utils.py            # Text processing
│   ├── data_loader.py      # Data loading (optimized)
│   ├── embedding.py        # Embedding model wrapper
│   ├── vector_store.py     # FAISS index management
│   ├── retriever.py        # Search & ranking logic
│   └── llm.py              # Gemini LLM wrapper
├── main.py                 # Entry point
├── requirements.txt        # Dependencies
└── README.md               # Documentation
```
