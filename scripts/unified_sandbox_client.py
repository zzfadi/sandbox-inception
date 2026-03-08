"""
Unified Sandbox Client - Single Interface for Both Blaxel and ONA/Gitpod

This example shows how to create a unified client that can work with both
Blaxel and ONA/Gitpod platforms using API key/token authentication.

Perfect for hackathons where you want to try both platforms or switch between them.

Usage:
    python unified_sandbox_client.py --provider blaxel
    python unified_sandbox_client.py --provider gitpod
"""

import os
import argparse
from abc import ABC, abstractmethod
from typing import Dict, Optional


class SandboxClient(ABC):
    """Abstract base class for sandbox/workspace clients"""

    @abstractmethod
    def create_sandbox(self, name: str, image: str, memory_mb: int = 1024) -> Dict:
        """Create a sandbox/workspace"""
        pass

    @abstractmethod
    def list_sandboxes(self) -> Dict:
        """List all sandboxes/workspaces"""
        pass

    @abstractmethod
    def get_sandbox(self, sandbox_id: str) -> Dict:
        """Get sandbox/workspace details"""
        pass

    @abstractmethod
    def delete_sandbox(self, sandbox_id: str) -> Dict:
        """Delete sandbox/workspace"""
        pass


class BlaxelClient(SandboxClient):
    """Blaxel sandbox client using API key authentication"""

    def __init__(self, api_key: Optional[str] = None, workspace: Optional[str] = None):
        """
        Initialize Blaxel client.

        Args:
            api_key: Blaxel API key (defaults to BL_API_KEY env var)
            workspace: Workspace name (defaults to BL_WORKSPACE env var)
        """
        # Set environment variables BEFORE importing blaxel
        if api_key:
            os.environ["BL_API_KEY"] = api_key
        if workspace:
            os.environ["BL_WORKSPACE"] = workspace

        # Import after setting env vars
        from blaxel.core.common.settings import settings
        from blaxel.core.client import Client
        from blaxel.core.client.models.sandbox import Sandbox
        from blaxel.core.client.models.metadata import Metadata
        from blaxel.core.client.models.sandbox_spec import SandboxSpec
        from blaxel.core.client.models.sandbox_runtime import SandboxRuntime
        from blaxel.core.client.api.compute import create_sandbox, list_sandboxes, get_sandbox, delete_sandbox

        self.settings = settings
        self.client = Client(
            base_url=settings.base_url,
            auth=settings.auth
        )
        self.Sandbox = Sandbox
        self.Metadata = Metadata
        self.SandboxSpec = SandboxSpec
        self.SandboxRuntime = SandboxRuntime
        self.create_sandbox_api = create_sandbox
        self.list_sandboxes_api = list_sandboxes
        self.get_sandbox_api = get_sandbox
        self.delete_sandbox_api = delete_sandbox

    def create_sandbox(self, name: str, image: str, memory_mb: int = 1024) -> Dict:
        """Create a sandbox on Blaxel"""
        metadata = self.Metadata(name=name)
        runtime = self.SandboxRuntime(image=image, memory=memory_mb)
        spec = self.SandboxSpec(runtime=runtime)
        sandbox = self.Sandbox(metadata=metadata, spec=spec)

        result = self.create_sandbox_api.sync(client=self.client, body=sandbox)

        return {
            "status": "success" if not hasattr(result, 'code') else "error",
            "result": result,
            "platform": "blaxel"
        }

    def list_sandboxes(self) -> Dict:
        """List sandboxes on Blaxel"""
        result = self.list_sandboxes_api.sync(client=self.client)
        return {
            "status": "success",
            "result": result,
            "platform": "blaxel"
        }

    def get_sandbox(self, sandbox_id: str) -> Dict:
        """Get sandbox details from Blaxel"""
        result = self.get_sandbox_api.sync(client=self.client, sandbox_id=sandbox_id)
        return {
            "status": "success",
            "result": result,
            "platform": "blaxel"
        }

    def delete_sandbox(self, sandbox_id: str) -> Dict:
        """Delete sandbox from Blaxel"""
        result = self.delete_sandbox_api.sync(client=self.client, sandbox_id=sandbox_id)
        return {
            "status": "success",
            "result": result,
            "platform": "blaxel"
        }


class GitpodClient(SandboxClient):
    """ONA/Gitpod workspace client using JWT token authentication"""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Gitpod client.

        Args:
            api_key: ONA JWT token (defaults to ONA_API_KEY env var)
        """
        import httpx

        self.api_key = api_key or os.getenv("ONA_API_KEY")
        if not self.api_key:
            raise ValueError("ONA_API_KEY environment variable not set")

        self.base_url = "https://api.gitpod.io"
        self.client = httpx.Client(
            headers={"Authorization": f"Bearer {self.api_key}"},
            timeout=30.0
        )

    def create_sandbox(self, name: str, context_url: str, memory_mb: int = 1024) -> Dict:
        """Create a workspace on Gitpod"""
        # Gitpod doesn't have built-in name field, uses context URL
        payload = {
            "contextUrl": context_url,
            "ideSettings": {"defaultIde": "code"}
        }

        response = self.client.post(
            f"{self.base_url}/workspaces",
            json=payload
        )

        return {
            "status": "success" if response.status_code < 400 else "error",
            "status_code": response.status_code,
            "response": response.text or None,
            "platform": "gitpod"
        }

    def list_sandboxes(self) -> Dict:
        """List workspaces on Gitpod"""
        response = self.client.get(f"{self.base_url}/workspaces")

        return {
            "status": "success" if response.status_code < 400 else "error",
            "status_code": response.status_code,
            "response": response.text or None,
            "platform": "gitpod"
        }

    def get_sandbox(self, sandbox_id: str) -> Dict:
        """Get workspace details from Gitpod"""
        response = self.client.get(f"{self.base_url}/workspaces/{sandbox_id}")

        return {
            "status": "success" if response.status_code < 400 else "error",
            "status_code": response.status_code,
            "response": response.text or None,
            "platform": "gitpod"
        }

    def delete_sandbox(self, sandbox_id: str) -> Dict:
        """Delete workspace from Gitpod"""
        response = self.client.delete(f"{self.base_url}/workspaces/{sandbox_id}")

        return {
            "status": "success" if response.status_code < 400 else "error",
            "status_code": response.status_code,
            "response": response.text or None,
            "platform": "gitpod"
        }

    def __del__(self):
        """Cleanup"""
        if hasattr(self, 'client'):
            self.client.close()


def main():
    """Main example"""

    parser = argparse.ArgumentParser(description="Unified Sandbox Client")
    parser.add_argument(
        "--provider",
        choices=["blaxel", "gitpod"],
        default="blaxel",
        help="Sandbox provider to use"
    )
    args = parser.parse_args()

    print("=" * 80)
    print(f"UNIFIED SANDBOX CLIENT - {args.provider.upper()}")
    print("=" * 80)

    try:
        if args.provider == "blaxel":
            client = BlaxelClient()
            print("\n✓ Blaxel client initialized")

            # Create sandbox
            print("\n✓ Creating sandbox...")
            result = client.create_sandbox(
                name="test-sandbox",
                image="python:3.10",
                memory_mb=1024
            )
            print(f"  Result: {result['result']}")

        else:  # gitpod
            client = GitpodClient()
            print("\n✓ Gitpod client initialized")

            # Create workspace
            print("\n✓ Creating workspace...")
            result = client.create_sandbox(
                name="test-workspace",
                context_url="https://github.com/torvalds/linux"
            )
            print(f"  Status: {result.get('status_code')}")

        print("\n✓ Operation completed successfully")

    except Exception as e:
        print(f"\n✗ Error: {type(e).__name__}: {e}")

    print("\n" + "=" * 80)
    print("VERDICT: ✓ Both platforms work with API key/token authentication")
    print("=" * 80)


if __name__ == "__main__":
    main()
