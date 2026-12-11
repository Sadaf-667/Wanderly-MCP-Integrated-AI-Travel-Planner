# Wanderly – MCP Integrated AI Travel Planner

Wanderly is an AI-powered travel planning application built with Python. It helps users generate personalized travel itineraries based on their destination and travel preferences.

The project integrates a Streamlit frontend, a FastAPI backend, and the Groq API to generate travel plans.

## Features

- Generate AI-based travel itineraries.
- Customize travel plans based on user inputs.
- Streamlit-based user interface.
- FastAPI backend for handling API requests.
- Groq API integration for AI-generated responses.
- MCP integration as part of the project architecture.

## Tech Stack

- **Language:** Python
- **Frontend:** Streamlit
- **Backend:** FastAPI
- **AI Integration:** Groq API
- **Protocol Integration:** Model Context Protocol (MCP)
- **Deployment:** Railway
- **Containerization:** Docker

## Project Structure

```text
Wanderly/
├── api/              # FastAPI backend
├── ui/               # Streamlit frontend
├── Dockerfile.backend
├── Dockerfile.frontend
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── .gitignore
```

## Setup and Installation

### 1. Clone the repository

```bash
git clone https://github.com/Sadaf-667/Wanderly-MCP-Integrated-AI-Travel-Planner.git
cd Wanderly-MCP-Integrated-AI-Travel-Planner
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

**Windows:**
```bash
venv\Scripts\activate
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root and add the required configuration:

```env
GROQ_API_KEY=your_groq_api_key
WANDERLY_API_URL=http://localhost:8000
```

Use your own API key. Do not commit the `.env` file to GitHub.

### 5. Run the application

Start the backend:

```bash
uvicorn api.main:app --reload --port 8000
```

In a separate terminal, start the frontend:

```bash
streamlit run ui/app.py
```

Open the local Streamlit URL displayed in your terminal.

## Docker Deployment

The project includes separate Dockerfiles for the frontend and backend, along with a Docker Compose configuration for local containerized execution.

```bash
docker compose up --build
```

## Deployment

Wanderly is deployed using Railway, with separate frontend and backend services.

## Author

Developed as a GenAI capstone project.

