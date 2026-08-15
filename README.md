# SQL-Based AI Chatbot

An AI-powered chatbot developed to make organizational data easier to search, organize, and access.

## Overview

The SQL-Based AI Chatbot connects a conversational AI interface to a structured SQL database. Instead of manually searching through large amounts of organizational information, users can ask questions in natural language and receive relevant information from the database.

The project was designed to improve the accessibility and organization of the contact and participant information while prioritizing reliable database queries and accurate responses.

## Features

* Natural-language chatbot interface
* SQL database integration
* AI-assisted database querying
* Contact and participant information retrieval
* Streamlit-based web interface
* Structured database architecture
* Designed for organizational use

## How It Works

The chatbot follows a general pipeline:

**User Question → AI Layer → SQL Query → Database → Retrieved Information → Chatbot Response**

The AI interprets the user's question and determines what information needs to be retrieved from the SQL database. The resulting information is then presented through the chatbot interface.

## Technology Stack

* **Python** — Core programming language
* **Streamlit** — Web application and user interface
* **SQL** — Database and data querying
* **AI/LLM** — Natural-language interaction and query generation

## Project Structure

```text
├── app.py
├── database.py
├── requirements.txt
├── README.md
└── .gitignore
```

### `app.py`

Contains the Streamlit application and chatbot interface.

### `database.py`

Contains the database connection and database-related functionality.

### `requirements.txt`

Lists the Python dependencies required to run the project.

## Running the Project Locally

### 1. Clone the repository

```bash
git clone <YOUR-GITHUB-REPOSITORY-URL>
cd <YOUR-REPOSITORY-NAME>
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file containing the required API keys and configuration values.

**Do not commit `.env` or other credentials to GitHub.**

### 4. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## Demo Data

This public repository is intended for demonstration purposes. No personal data is shown and all data shown is fake.

## Privacy & Security

This project was developed for use with organizational information. Sensitive information, credentials, API keys, and private databases are not included in the public repository. This demo uses sample/fake data.

## Future Improvements

Potential future improvements include:

* More advanced access control and authentication
* Expanded database functionality
* Improved query validation
* Additional organizational workflows
* Production deployment
* Enhanced user interface and accessibility

## License

This project is provided for demonstration and educational purposes.

