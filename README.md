# Mini-Claude – AI Coding Agent

An interactive, terminal-based AI coding agent built using **LangChain, DeepAgents, and LangGraph**. Mini-Claude can plan coding tasks, manage files, execute terminal commands, and request human approval before performing sensitive operations.

## Features

- **AI-Powered Coding Agent:** Uses LangChain's `create_agent()` to build an interactive coding assistant.
- **Task Planning:** Uses `TodoListMiddleware` to break complex tasks into manageable steps.
- **Filesystem Operations:** Uses `FilesystemMiddleware` and `FilesystemBackend` to read and modify project files.
- **Shell Execution:** Uses `ShellToolMiddleware` to execute terminal commands.
- **Human-in-the-Loop:** Requests user approval before executing shell commands and modifying files.
- **State Management:** Uses LangGraph's `InMemorySaver` to maintain agent state during interruptions.
- **Interactive Terminal UI:** Displays agent responses, tool activities, and task progress.
- **Thinking Spinner:** Includes an animated terminal spinner with dynamically changing status messages.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| LangChain | AI agent creation and orchestration |
| DeepAgents | Filesystem backend and middleware |
| LangGraph | Agent state management and interruptions |
| Gemini API | Language model integration |
| Groq API | API configuration for additional model integration |
| Python-dotenv | Environment variable management |
| Threading | Background spinner animation |

## Project Architecture

1. **User Input:** The user enters a coding task through the terminal.
2. **Task Planning:** The agent creates a todo list for multi-step tasks.
3. **File Management:** The filesystem middleware handles file operations.
4. **Command Execution:** The shell middleware executes terminal commands.
5. **Human Approval:** The user reviews and approves sensitive operations.
6. **State Management:** LangGraph manages agent state and resumes interrupted tasks.
7. **Output Rendering:** The renderer displays new messages and updated todo lists.

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/shyamsankar9248/coding-agent_langchain.git
```

### 2. Navigate to the Project

```bash
cd coding-agent_langchain
```

### 3. Create a Virtual Environment

```bash
python -m venv env
```

### 4. Activate the Environment (Windows)

```bash
env\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure Environment Variables

Create a `.env` file in the project root:

```env
GEMINI_API=your_gemini_api_key
GROQ_API=your_groq_api_key
```

Never upload your `.env` file or expose API keys publicly.

### 7. Run the Application

```bash
python main.py
```

## Example Usage

Start the application and enter a task:

```text
you > Create a Python calculator with addition and subtraction.
```

The agent can then:
- Plan the task using todos.
- Create the required Python file.
- Request approval before file modifications.
- Request approval before shell execution.
- Run the code and address errors.
- Display the completed task status.

## Key Concepts Learned

- Building AI
