# Market Analysis Chat UI

A clean, modern chat interface that connects to an MCP server for market analysis.

## Features

- 💬 ChatGPT/Claude-like chat interface
- 🔄 Real-time SSE streaming responses
- 📝 Markdown support for formatted responses
- 👥 Specialist indicators (Economic, Geographic)
- ⏱️ Loading states and timestamps
- 🎨 Clean, responsive design with Tailwind CSS

## Setup

1. **Install dependencies**
   ```bash
   npm install
   ```

2. **Configure the API endpoint** (optional)

   Copy `.env.example` to `.env` and update if your MCP server runs on a different port:
   ```bash
   cp .env.example .env
   ```

   Default: `http://localhost:8000`

3. **Start the development server**
   ```bash
   npm run dev
   ```

4. **Open in browser**

   Navigate to `http://localhost:5173`

## Usage

1. Make sure your MCP server is running at `http://localhost:8000/sse`
2. Type your market analysis question in the input field
3. Press Send or hit Enter
4. Watch as the response streams in real-time
5. Click "New Chat" to start a fresh conversation

## Build for Production

```bash
npm run build
```

The production-ready files will be in the `dist` directory.

## Preview Production Build

```bash
npm run preview
```

## Tech Stack

- **Vite** - Fast build tool and dev server
- **React 18** - UI framework
- **Tailwind CSS** - Utility-first styling
- **react-markdown** - Markdown rendering
- **Fetch API** - SSE streaming

## Project Structure

```
market-chat-ui/
├── src/
│   ├── App.jsx          # Main chat component
│   ├── main.jsx         # React entry point
│   └── index.css        # Tailwind imports
├── index.html           # HTML entry point
├── package.json         # Dependencies
├── vite.config.js       # Vite configuration
├── tailwind.config.js   # Tailwind configuration
└── README.md            # This file
```

## Environment Variables

- `VITE_API_URL` - MCP server URL (default: `http://localhost:8000`)

## Requirements

- Node.js 18+
- npm or yarn
- MCP server running on port 8000
