# Market Analysis System

# Run frontend in one terminal and backend in another!

## VS Code Python Interpreter Setup

If you're having issues with Python commands or imports in VS Code:

1. Open Command Palette: `Cmd+Shift+P` (Mac) or `Ctrl+Shift+P` (Windows/Linux)
2. Type: `Python: Select Interpreter`
3. Choose "Enter interpreter path..."
4. Navigate to your virtual environment's Python executable and enter it there. (run which python or which python3 to get venv path)

## Backend Setup

1. Extract the zip file and navigate to the folder:
   ```bash
   cd market_mcp
   ```

2. Create and activate virtual environment:
   ```bash
   python -m venv .venv 
   # OR 
   uv venv # if python command doesn't work
   # THEN
   source .venv/bin/activate  # Mac/Linux


   # OR
   .venv\Scripts\activate     # Windows
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set environment variables in a `.env` file (root):
```
CENSUS_API_KEY={your unique API key here - no quotes}
BLS_API_KEY={your unique API key here - no quotes}
CENSUS_API_BASE=https://api.census.gov/data
OPENAI_API_KEY={your unique API key here - no quotes}
```

5. Run the backend servers:
   ```bash
   python run_agent_server.py
   ```

This starts:
- MCP Server on port 8000
- Agent API on port 8001




## Frontend Setup

1. Navigate to frontend directory:
   ```bash
   cd frontend/market_chat_ui
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start development server:
   ```bash
   npm run dev
   ```

## Testing

Backend API Docs: http://localhost:8001/docs

## Stopping

Press `Ctrl+C` to stop servers.

## Trouble-shooting
- If .env not working: Make sure file is in root directory
- If Python dependencies fail: Try `pip install --upgrade pip` first
- If npm install fails, Delete `node_modules` and try again (npm install)


