# Chatbot Setup Guide

This guide explains how to set up and run the chatbot functionality in the Todo application.

## Prerequisites

- Python 3.8+
- Node.js 18+
- A Cohere API key (free tier available at https://dashboard.cohere.com/) - OPTIONAL

## Important Update: Development Mode

The chatbot now supports a development mode! If you don't have a Cohere API key, the chatbot will still work with intelligent mock responses. This allows you to test the functionality without needing an API key.

## Backend Setup

1. **Navigate to the backend directory:**
   ```bash
   cd backend
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables:**

   Create a `.env` file in the `backend` directory with the following content:
   ```env
   # Backend Environment Variables
   BETTER_AUTH_SECRET=d7a9ed6f731c1a05926598e546cc3759c8d16a5543850c7ebb19b37c0ab077a8
   BETTER_AUTH_URL=http://localhost:3003
   DATABASE_URL=sqlite:///./todo_app.db
   # To get a COHERE_API_KEY (recommended for full functionality):
   # 1. Go to https://dashboard.cohere.com/
   # 2. Sign up for an account
   # 3. Create an API key in the API Keys section
   # 4. Replace 'YOUR_REAL_COHERE_API_KEY' with your actual key
   # If you don't have a key, the chatbot will use intelligent mock responses
   COHERE_API_KEY=YOUR_REAL_COHERE_API_KEY_OR_LEAVE_EMPTY
   ```

4. **Run database migration:**
   ```bash
   python migrate_sqlite.py
   ```

   Note: If you encounter issues with the migration script, you can initialize the database by starting the server once (it will auto-create tables).

5. **Start the backend server:**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

## Frontend Setup

1. **Navigate to the frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Set up environment variables:**

   Create a `.env` file in the `frontend` directory with the following content:
   ```env
   NEXT_PUBLIC_API_URL=http://localhost:8000
   ```

4. **Start the frontend server:**
   ```bash
   npm run dev
   ```

## Using the Chatbot

1. **Sign up or sign in** to the application at http://localhost:3000

2. **Access the chatbot** by clicking the floating chat button (speech bubble icon) in the bottom-right corner of the screen

3. **Interact with the chatbot** by typing messages in the input field at the bottom of the chat panel

## Available Chat Commands

The chatbot can help you manage your tasks using natural language. Examples:

- "Add a task to buy groceries"
- "Show me my pending tasks"
- "Mark the meeting task as completed"
- "Update my workout task to tomorrow"
- "Delete the old task"

## Features

- **Intelligent Mock Responses**: Even without a Cohere API key, the chatbot understands context and responds intelligently
- **Tool Integration**: Full integration with task management tools (add, list, update, complete, delete tasks)
- **Secure Authentication**: Protected by JWT tokens, users can only access their own data
- **Persistent Conversations**: Maintains conversation history in the database

## Troubleshooting

### Common Issues:

1. **Chatbot not responding:**
   - Ensure the backend server is running
   - Check that the frontend NEXT_PUBLIC_API_URL points to the correct backend URL
   - Look for warnings in the backend logs about missing COHERE_API_KEY

2. **Database errors:**
   - Run the migration script again
   - Check that the DATABASE_URL in the backend .env file is correct

3. **Authentication errors:**
   - Make sure you're logged in to the application
   - Verify that the auth token is stored in browser localStorage

4. **Mock responses instead of real AI:**
   - If you see the warning "COHERE_API_KEY not set. Chatbot will use mock responses." in the backend logs,
     it means the chatbot is running in development mode with mock responses

### API Endpoints:

- Health check: `GET http://localhost:8000/health`
- Chat endpoint: `POST http://localhost:8000/api/{user_id}/chat`

## Architecture

The chatbot is built with:

- **Backend**: FastAPI with Cohere integration (with fallback to intelligent mock responses)
- **Database**: SQLite (can be changed to PostgreSQL in production)
- **Frontend**: React/Next.js with real-time chat interface
- **Authentication**: JWT-based user authentication
- **Tools**: Integrated with the task management system

The system follows a secure architecture where:
- User identity is verified through JWT tokens
- Users can only access their own conversations
- All database operations are properly sanitized
- Tool calls are restricted to the authenticated user's data only
- Intelligent fallback when external AI services are unavailable