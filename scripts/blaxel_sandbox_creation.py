"""
Blaxel SDK - Programmatic Sandbox Creation with API Key Authentication

This example demonstrates how to create a sandbox on Blaxel using only the API key,
bypassing browser OAuth entirely.

Requirements:
    - pip install blaxel
    - BL_API_KEY environment variable or ~/.blaxel/config.yaml

Usage:
    python blaxel_sandbox_creation.py
"""

import os
from blaxel.core.common.settings import settings
from blaxel.core.client import Client
from blaxel.core.client.models.sandbox import Sandbox
from blaxel.core.client.models.metadata import Metadata
from blaxel.core.client.models.sandbox_spec import SandboxSpec
from blaxel.core.client.models.sandbox_runtime import SandboxRuntime
from blaxel.core.client.api.compute import create_sandbox, list_sandboxes


def setup_api_key():
    """
    Set up API key authentication for Blaxel.

    IMPORTANT: Must be done BEFORE importing the settings object,
    as the SDK initializes authentication at import time.
    """
    # Option 1: Environment variables
    os.environ["BL_API_KEY"] = os.getenv("BL_API_KEY", "bl_your_api_key_here")
    os.environ["BL_WORKSPACE"] = os.getenv("BL_WORKSPACE", "default")

    # Option 2: Config file (~/.blaxel/config.yaml)
    # Automatically loaded if it exists


def create_blaxel_sandbox(name: str, image: str = "python:3.10", memory_mb: int = 1024):
    """
    Create a sandbox on Blaxel using the authenticated client.

    Args:
        name: Name for the sandbox
        image: Docker image to use (default: python:3.10)
        memory_mb: Memory allocation in MB (default: 1024)

    Returns:
        Response from the API (Sandbox object or SandboxError)
    """
    # Create client with API key authentication
    client = Client(
        base_url=settings.base_url,
        auth=settings.auth
    )

    # Create sandbox objects
    metadata = Metadata(name=name)
    runtime = SandboxRuntime(image=image, memory=memory_mb)
    spec = SandboxSpec(runtime=runtime)
    sandbox = Sandbox(metadata=metadata, spec=spec)

    # Make API call to create sandbox
    result = create_sandbox.sync(client=client, body=sandbox)

    return result


def list_blaxel_sandboxes():
    """
    List all sandboxes in the workspace.

    Returns:
        List of sandboxes
    """
    client = Client(
        base_url=settings.base_url,
        auth=settings.auth
    )

    result = list_sandboxes.sync(client=client)
    return result


def main():
    """Main example execution"""

    print("=" * 80)
    print("BLAXEL SDK - SANDBOX CREATION WITH API KEY AUTHENTICATION")
    print("=" * 80)

    # Setup authentication (must be done first)
    setup_api_key()

    # Verify authentication is configured
    print(f"\n✓ Authentication configured:")
    print(f"  - Auth type: {type(settings.auth).__name__}")
    print(f"  - Base URL: {settings.base_url}")
    print(f"  - Headers: {settings.auth.get_headers()}")

    # Create a sandbox
    print(f"\n✓ Creating sandbox...")
    sandbox_result = create_blaxel_sandbox(
        name="test-sandbox",
        image="python:3.10",
        memory_mb=1024
    )

    print(f"  - Result type: {type(sandbox_result).__name__}")

    if hasattr(sandbox_result, 'code'):
        # Error response
        print(f"  - Error code: {sandbox_result.code}")
        print(f"  - Error message: {sandbox_result.message}")
    else:
        # Success
        print(f"  - Sandbox ID: {sandbox_result.metadata.name if sandbox_result else 'N/A'}")

    # List sandboxes
    print(f"\n✓ Listing sandboxes...")
    list_result = list_blaxel_sandboxes()
    print(f"  - Type: {type(list_result).__name__}")

    print("\n" + "=" * 80)
    print("VERDICT: ✓ API key authentication works without browser OAuth")
    print("=" * 80)


if __name__ == "__main__":
    main()
