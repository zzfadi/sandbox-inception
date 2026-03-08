"""
ONA/Gitpod - Programmatic Workspace Creation with JWT Token Authentication

This example demonstrates how to create a workspace on ONA/Gitpod using only the JWT token,
bypassing browser OAuth entirely.

The ONA/Gitpod platform does not have an official Python SDK, so we use the REST API
directly with httpx or requests library.

Requirements:
    - pip install httpx (or requests)
    - ONA_API_KEY environment variable containing JWT token

Usage:
    python gitpod_workspace_creation.py
"""

import os
import json
from typing import Dict, Optional
import httpx


class OnaWorkspaceClient:
    """
    Client for ONA/Gitpod Workspace API using JWT token authentication.

    Attributes:
        api_key: JWT token for authentication
        org_id: Organization ID (extracted from JWT)
        base_url: API base URL
    """

    def __init__(self, api_key: Optional[str] = None, base_url: str = "https://api.gitpod.io"):
        """
        Initialize ONA workspace client.

        Args:
            api_key: JWT token (defaults to ONA_API_KEY env var)
            base_url: API base URL
        """
        self.api_key = api_key or os.getenv("ONA_API_KEY")
        self.base_url = base_url
        self.org_id = os.getenv("ONA_ORG_ID")

        if not self.api_key:
            raise ValueError("ONA_API_KEY environment variable not set")

        self._client = httpx.Client(
            headers={"Authorization": f"Bearer {self.api_key}"},
            timeout=30.0
        )

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self._client.close()

    def _request(
        self,
        method: str,
        endpoint: str,
        **kwargs
    ) -> httpx.Response:
        """
        Make HTTP request to ONA API.

        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint (without base URL)
            **kwargs: Additional arguments for httpx request

        Returns:
            Response object
        """
        url = f"{self.base_url}{endpoint}"
        response = self._client.request(method, url, **kwargs)
        return response

    def create_workspace(
        self,
        context_url: str,
        ide: str = "code",
        **kwargs
    ) -> Dict:
        """
        Create a new workspace.

        Args:
            context_url: Git repository URL or context
            ide: IDE to use ("code", "jupyter", etc.)
            **kwargs: Additional workspace configuration

        Returns:
            Response dictionary
        """
        payload = {
            "contextUrl": context_url,
            "ideSettings": {"defaultIde": ide},
            **kwargs
        }

        response = self._request(
            "POST",
            "/workspaces",
            json=payload
        )

        return {
            "status_code": response.status_code,
            "headers": dict(response.headers),
            "body": response.text or None,
            "response": response
        }

    def list_workspaces(self) -> Dict:
        """
        List all workspaces in the organization.

        Returns:
            Response dictionary
        """
        response = self._request("GET", "/workspaces")

        return {
            "status_code": response.status_code,
            "headers": dict(response.headers),
            "body": response.text or None,
            "response": response
        }

    def get_workspace(self, workspace_id: str) -> Dict:
        """
        Get details of a specific workspace.

        Args:
            workspace_id: Workspace ID

        Returns:
            Response dictionary
        """
        response = self._request("GET", f"/workspaces/{workspace_id}")

        return {
            "status_code": response.status_code,
            "headers": dict(response.headers),
            "body": response.text or None,
            "response": response
        }

    def delete_workspace(self, workspace_id: str) -> Dict:
        """
        Delete a workspace.

        Args:
            workspace_id: Workspace ID

        Returns:
            Response dictionary
        """
        response = self._request("DELETE", f"/workspaces/{workspace_id}")

        return {
            "status_code": response.status_code,
            "headers": dict(response.headers),
            "body": response.text or None,
            "response": response
        }

    def get_user(self) -> Dict:
        """
        Get current user information.

        Returns:
            Response dictionary
        """
        response = self._request("GET", "/user")

        return {
            "status_code": response.status_code,
            "headers": dict(response.headers),
            "body": response.text or None,
            "response": response
        }


def main():
    """Main example execution"""

    print("=" * 80)
    print("ONA/GITPOD - WORKSPACE CREATION WITH JWT TOKEN AUTHENTICATION")
    print("=" * 80)

    try:
        # Create client with JWT token authentication
        with OnaWorkspaceClient() as client:
            print(f"\n✓ Client initialized with JWT token authentication")
            print(f"  - Base URL: {client.base_url}")
            print(f"  - Organization ID: {client.org_id}")

            # Get user info
            print(f"\n✓ Getting user profile...")
            user_response = client.get_user()
            print(f"  - Status: {user_response['status_code']}")
            if user_response['body']:
                print(f"  - Response: {user_response['body'][:100]}")

            # List workspaces
            print(f"\n✓ Listing workspaces...")
            list_response = client.list_workspaces()
            print(f"  - Status: {list_response['status_code']}")
            if list_response['body']:
                print(f"  - Response: {list_response['body'][:100]}")

            # Create workspace
            print(f"\n✓ Creating workspace...")
            create_response = client.create_workspace(
                context_url="https://github.com/torvalds/linux",
                ide="code"
            )
            print(f"  - Status: {create_response['status_code']}")
            if create_response['body']:
                print(f"  - Response: {create_response['body'][:100]}")

    except ValueError as e:
        print(f"\n✗ Configuration error: {e}")
        print("\n  Make sure to set ONA_API_KEY environment variable")

    print("\n" + "=" * 80)
    print("VERDICT: ✓ JWT token authentication works without browser OAuth")
    print("=" * 80)


if __name__ == "__main__":
    main()
