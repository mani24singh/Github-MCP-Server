# GitHub MCP Server

A simple Model Context Protocol (MCP) server built with FastMCP that integrates with the GitHub API.

## Features

### Tools

#### `get_github_user`
Fetch public GitHub profile information:

- Name
- Bio
- Followers
- Public Repositories
- Location
- Profile URL

#### `get_github_repos`
Fetch a user's most recently updated public repositories:

- Repository Name
- Language
- Stars
- Description

### Resource

#### `github://user/{username}`

Provides a GitHub user's profile as an MCP Resource, allowing MCP clients such as Claude to use it as context.

---

## Tech Stack

- Python
- FastMCP
- MCP SDK
- HTTPX
- GitHub REST API

---

## Installation

Clone the repository:

```bash
git clone https://github.com/<your-username>/Github-MCP-Server.git
cd Github-MCP-Server
```

Install dependencies:

```bash
uv sync
```

---

## Run the Server

### Local (Claude Desktop / stdio)

```bash
uv run python server.py
```

### HTTP Mode

```bash
uv run python server.py http
```

MCP endpoint:

```text
http://localhost:8000/mcp
```

---

## Testing with MCP Inspector

Start Inspector:

```bash
uv run mcp dev server.py
```

Open the generated Inspector URL from the terminal and connect using the provided session token.

### Example Tool Call

Tool:

```text
get_github_user
```

Input:

```json
{
  "username": "torvalds"
}
```

---

## Error Handling

The server uses MCP-native error handling via:

```python
McpError
ErrorData
INVALID_PARAMS
INTERNAL_ERROR
```

Handled scenarios include:

- Empty username
- Invalid GitHub user
- API timeout
- GitHub rate limits
- Unexpected API errors

---

## Claude Desktop Configuration

Find your Claude Desktop configuration file and add:

```json
{
  "mcpServers": {
    "github-stats": {
      "command": "<path-to-uv>",
      "args": [
        "run",
        "--directory",
        "<project-directory>",
        "python",
        "server.py"
      ]
    }
  }
}
```

Example UV path on Windows:

```text
C:\Users\<username>\anaconda3\Scripts\uv.exe
```

Restart Claude Desktop after updating the configuration.

---

## Remote MCP Server

When hosting publicly, Claude can connect directly via URL:

```json
{
  "mcpServers": {
    "github-stats": {
      "url": "http://your-server-ip:8000/mcp"
    }
  }
}
```

Start the server:

```bash
uv run python server.py http
```

For production deployments, place a reverse proxy such as Nginx in front and enable HTTPS.

---

## Project Structure

```text
Github-MCP-Server/
├── server.py
├── pyproject.toml
├── uv.lock
├── README.md
└── .gitignore
```

---

## What This Project Demonstrates

- MCP Tools
- MCP Resources
- MCP Error Handling
- MCP Inspector
- Claude Desktop Integration
- GitHub API Integration
- Local (stdio) Transport
- Streamable HTTP Transport

---

## License

MIT