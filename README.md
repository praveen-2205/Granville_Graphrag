# Granville_Graphrag
# Graphrag_Granville
# Real-Time Graph Recommendation Engine

This project is a real-time recommendation system that suggests user connections based on shared professional and personal attributes. It leverages the power of graph databases with Neo4j and is designed to eventually integrate GraphRAG for advanced, context-aware recommendations.

The system continuously monitors an input JSON file (`a.json`) for new user profiles. When a new user is added, the engine adds them to the Neo4j knowledge graph and immediately generates a prioritized list of recommended connections in an output file (`b.json`).

## Architecture Overview

The system operates on a real-time, event-driven architecture. A Python listener script monitors the input file, and upon detecting a new user, it orchestrates the process of updating the graph, querying for recommendations, and generating the output.

## File Structure

For better organization, all data files should be placed in a `data` subdirectory.

```
/recommendation-project/
│
├── data/
│   ├── a.json         # Input file with all user profiles (continuously updated)
│   └── b.json         # Output file with prioritized recommendations (regenerated for each new user)
│
├── recommendation_engine.py # The main Python script that runs the service
├── requirements.txt         # A list of all required Python libraries
├── .gitignore               # To exclude unnecessary files from Git
└── README.md                # This file
```

## Requirements

### Software

* **Neo4j Desktop**: The graph database environment.
* **Python**: Version 3.8 or newer.

### Python Libraries

All required libraries are listed in the `requirements.txt` file.
* `neo4j`: The official Neo4j database driver.
* `watchdog`: For monitoring file system events in real-time.
* `graphrag`: The core library for graph-based RAG (used conceptually for now).

## Setup and Installation

Follow these steps to get the project running on a new machine.

### 1. Clone the Repository

First, get the project files from GitHub.

```bash
git clone <your-repository-url>
cd recommendation-project
```

### 2. Create `requirements.txt` and `.gitignore`

Create the following two files in the main project directory.

**`requirements.txt`:**

```
neo4j
watchdog
graphrag
```

**`.gitignore`:**

```
# Python
__pycache__/
*.pyc
venv/
.env

# IDE
.idea/
.vscode/
```

### 3. Set Up Neo4j

1. **Install Neo4j Desktop** from the official website.
2. **Create a New Instance**: Launch the application, click **"Create instance"**, and create a new "Local DBMS".
3. **Name and Password**: Name the instance (e.g., `graphrag-db`) and set a secure password. **You will need this password.**
4. **Start the Database**: Click the **"Start"** button next to your new instance.

### 4. Set Up Python Environment

It's a best practice to use a virtual environment to manage project dependencies.

1. **Create a Virtual Environment**:
   ```bash
   python -m venv venv
   ```

2. **Activate the Environment**:
   * On Windows (Command Prompt): `venv\Scripts\activate`
   * On Mac/Linux (bash): `source venv/bin/activate`

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

### 5. Configure the Script

Open the `recommendation_engine.py` script and update the database credentials to match the password you set in Neo4j Desktop.

```python
# --- Database Connection Details ---
URI = "bolt://localhost:7687"
AUTH = ("neo4j", "your_password_here") # <-- UPDATE THIS PASSWORD
```

## How to Run

1. Make sure your Neo4j database instance is **running** in Neo4j Desktop.
2. Activate your Python virtual environment (`venv\Scripts\activate` or `source venv/bin/activate`).
3. Run the main script from your terminal:
   ```bash
   python recommendation_engine.py
   ```

The script will first perform an initial data load from `a.json` into Neo4j. After that, it will enter a listening state, printing `👂 Now watching for changes...`. The script is now running continuously.

To test it, add a new user object to the `data/a.json` file and save it. You will see the script process the new user in the terminal and a `b.json` file will be created or updated in the `data/` folder.

**To stop the script**, press `Ctrl+C` in the terminal.
