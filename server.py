
# Server Initialization
import httpx
from mcp.server.fastmcp import FastMCP
from mcp.shared.exceptions import McpError
from mcp.types import ErrorData, INVALID_PARAMS, INTERNAL_ERROR
import inspect

print(inspect.signature(FastMCP.run))

# Create the MCP Server instance
mcp = FastMCP("github-stats")    # the name is the server's identity which the client sees when they connect

GITHUB_API = "https://api.github.com"  # The Github API is public and free - no API Key Require for basic lookups


# First tool: Get user github profile information
@mcp.tool()
async def get_github_user(username: str) -> str:
    """
    Get public profile information for a Github user.
    Return their name, bio, follower count, and public repo count.

    Args: 
        username: The GitHub username to look up (e.g. 'safishamsi', 'torvalds')
    """
    if not username or not username.strip():
        raise McpError(
            ErrorData(
                code=INVALID_PARAMS,
                message="Username cannot be empty."
            )
        )

    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.get(
                f"{GITHUB_API}/users/{username.strip()}", 
                headers={"Accept": "application/vnd.github.v3+json"}
            )
        except httpx.TimeoutException:
            raise McpError(
                ErrorData(
                    code=INTERNAL_ERROR,
                    message="GitHub API timed out. Try again in a moment."
                )
            )

        if response.status_code == 404:
            # return f"User '{username}' not found on GitHub."
            raise McpError(
                ErrorData(
                    code=INVALID_PARAMS,
                    message=f"GitHub user '{username}' does not exist."
                )
            )

        if response.status_code == 403:
            raise McpError(
                ErrorData(
                    code=INTERNAL_ERROR,
                    message=f"GitHub rate limit reached. Wait 60 seconds or add a GITHUB_TOKEN."
                )
            )

        if response.status_code != 200:
            # return f"GitHub API Error: {response.status_code}"
            raise McpError(
                ErrorData(
                    code=INTERNAL_ERROR,
                    message=f"GitHub API returned {response.status_code}."
                )
            )

        data = response.json()

        return (
            f"Name: {data.get('name', 'Not set')}\n"
            f"Bio: {data.get('bio', 'No bio')}\n"
            f"Followers: {data.get('followers', 0):,}\n"
            f"Public Repos: {data.get('public_repos', 0)}\n"
            f"Location: {data.get('location', 'Not specified')}\n"
            f"Profile: {data.get('html_url')}\n"
        )

        
# Second Tool: get repo information
@mcp.tool()
async def get_github_repos(username: str, limit: int=5) -> str:
    """Get the most recently updated public repositories for a GitHub user.
    
    Args: 
        username: The Github username
        limit: How many repos to return (default 5, max 10)
    """
    if not username or not username.strip():
        raise McpError(
            ErrorData(
                code=INVALID_PARAMS,
                message="Username cannot be empty."
            )
        )
    
    limit = min(max(limit, 1), 10) # Safety cap

    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.get(
                f"{GITHUB_API}/users/{username.strip()}/repos",
                params={"sort": "updated", "per_page": limit},
                headers={"Accept": "application/vnd.github.v3+json"}
            )
        except httpx.TimeoutException:
            raise McpError(
                ErrorData(
                    code=INTERNAL_ERROR,
                    message="GitHub API timed out. Try again in a moment."
                )
            )

        if response.status_code == 404:
            raise McpError(
                ErrorData(
                    code=INVALID_PARAMS,
                    message=f"GitHub user '{username}' does not exist."
                )
            )

        if response.status_code == 403:
            raise McpError(
                ErrorData(
                    code=INTERNAL_ERROR,
                    message="GitHub rate limit reached. Wait 60 seconds or add a GITHUB_TOKEN."
                )
            )

        if response.status_code != 200:
            # return f"Could not fetch repos for '{username}'."
            raise McpError(
                ErrorData(
                    code=INTERNAL_ERROR,
                    message=f"GitHub API returned {response.status_code}."
                )
            )
        
        repos = response.json()

        if not repos:
            return f"No public repositories found for '{username}'."

        lines = [f"Top {len(repos)} repos for @{username}:\n"]

        for repo in repos:
            stars = repo.get("stargazers_count", 0)
            lang = repo.get("language") or "No language"

            lines.append(
                f"• {repo['name']} "
                f"({lang}, ⭐{stars:,})\n"
                f"{repo.get('description') or 'No description'}"
            )

        return "\n".join(lines)


# Create Resource for the model
@mcp.resource("github://user/{username}")
async def github_user_resource(username: str) -> str:
    """
    Load a Github user's full profile as a readable resource.
    Use this to give Claude background context about a developer
    before asking questions about their work.
    """
    if not username or not username.strip():
        raise McpError(
            ErrorData(
                code=INVALID_PARAMS,
                message="Username cannot be empty."
            )
        )
    
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.get(
                f"{GITHUB_API}/users/{username.strip()}",
                headers={"Accept": "application/vnd.github.v3+json"}
            )
        except httpx.TimeoutException:
            raise McpError(
                ErrorData(
                    code=INTERNAL_ERROR,
                    message="GitHub API timed out. Try again in a moment."
                )
            )

        if response.status_code == 404:
            raise McpError(
                ErrorData(
                    code=INVALID_PARAMS,
                    message=f"GitHub user '{username}' does not exist."
                )
            )

        if response.status_code != 200:
            # return f"Could not load profile for '{username}'."
            raise McpError(
                ErrorData(
                    code=INTERNAL_ERROR,
                    message=f"GitHub API returned {response.status_code}."
                )
            )

        data = response.json()

        # Return a rich text summary Claude can read as context
        return (
            f"# GitHub Profile: {data.get('login')}\n\n"
            f"**Name:** {data.get('name', 'Not set')}\n"
            f"**Bio:** {data.get('bio', 'No bio')}\n"
            f"**Company:** {data.get('company', 'Not Specified')}\n"
            f"**Location:** {data.get('location', 'Not Specified')}\n"
            f"**Followers:** {data.get('followers', 0):,}\n"
            f"**Following:** {data.get('following', 0):,}\n"
            f"**Public Repos:** {data.get('public_repos', 0)}\n"
            f"**Profile URL:** {data.get('html_url')}\n"
            f"**Member Since:** {data.get('created_at', 'Unknown')[:4]}\n"
        )

    
# Entry Point
if __name__ == "__main__":
    import sys

    transport = sys.argv[1] if len(sys.argv) > 1 else "stdio"

    if transport == "http":
        # Run as a web server - accessible over the internet
        mcp.run(transport="streamable-http", 
                # host="0.0.0.0", port=8000
                )
    else:
        # Run as stdio - for Claude Desktop local use: it communicates with server through standard input/output.
        mcp.run(transport='stdio')  
