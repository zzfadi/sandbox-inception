#!/usr/bin/env python3
"""
Quick test: Can we actually create sandboxes on Blaxel and Ona?
"""
import os
import sys
import time
import json
from dotenv import load_dotenv

load_dotenv("/sessions/elegant-friendly-ramanujan/mnt/sandboxAiTinkerers/.env")

def test_blaxel():
    print("=" * 60)
    print("TESTING BLAXEL")
    print("=" * 60)

    api_key = os.environ.get("BLAXEL_API_KEY")
    if not api_key:
        print("ERROR: No BLAXEL_API_KEY")
        return
    print(f"API Key: {api_key[:10]}...")

    # Method 1: Try REST API directly first (most reliable)
    import httpx

    headers = {
        "X-Blaxel-Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    # Try different workspace names
    for workspace in ["default", "main", "personal"]:
        headers["X-Blaxel-Workspace"] = workspace
        print(f"\n--- Trying workspace: {workspace} ---")

        try:
            # List sandboxes
            r = httpx.get("https://api.blaxel.ai/v0/sandboxes", headers=headers, timeout=10)
            print(f"  GET /sandboxes: {r.status_code} - {r.text[:200] if r.text else '(empty)'}")

            if r.status_code == 200:
                print(f"  SUCCESS! Found working workspace: {workspace}")

                # Try creating a sandbox
                payload = {
                    "metadata": {"name": f"hackathon-test-{int(time.time())}"},
                    "spec": {
                        "runtime": {
                            "image": "python:3.10",
                            "memory": 512,
                        }
                    }
                }

                t0 = time.time()
                r2 = httpx.post("https://api.blaxel.ai/v0/sandboxes", headers=headers, json=payload, timeout=30)
                create_ms = (time.time() - t0) * 1000
                print(f"  POST /sandboxes: {r2.status_code} ({create_ms:.0f}ms)")
                print(f"  Response: {r2.text[:300] if r2.text else '(empty)'}")
                return r2.status_code, create_ms

        except Exception as e:
            print(f"  Error: {type(e).__name__}: {e}")

    # Method 2: Try SDK approach
    print("\n--- Trying SDK approach ---")
    try:
        os.environ["BL_API_KEY"] = api_key
        os.environ["BL_WORKSPACE"] = "default"
        from blaxel.core.common.settings import settings
        print(f"  Settings base_url: {settings.base_url}")
        print(f"  Settings auth type: {type(settings.auth).__name__}")
        if hasattr(settings.auth, 'get_headers'):
            print(f"  Auth headers: {settings.auth.get_headers()}")
    except Exception as e:
        print(f"  SDK Error: {type(e).__name__}: {e}")


def test_ona():
    print("\n" + "=" * 60)
    print("TESTING ONA / GITPOD")
    print("=" * 60)

    api_key = os.environ.get("ONA_API_KEY")
    org_id = os.environ.get("ONA_ORG_ID")
    if not api_key:
        print("ERROR: No ONA_API_KEY")
        return
    print(f"API Key (JWT): {api_key[:30]}...")
    print(f"Org ID: {org_id}")

    import httpx

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    # Try different API endpoints (Gitpod has evolved its API)
    endpoints = [
        ("https://app.gitpod.io/api/v1", "v1"),
        ("https://api.gitpod.io", "root"),
        ("https://app.gitpod.io/api", "legacy"),
    ]

    for base_url, label in endpoints:
        print(f"\n--- Trying {label}: {base_url} ---")

        try:
            # Try listing environments/workspaces
            for path in ["/environments", "/workspaces", f"/organizations/{org_id}/environments"]:
                try:
                    r = httpx.get(f"{base_url}{path}", headers=headers, timeout=10)
                    status = r.status_code
                    body = r.text[:200] if r.text else "(empty)"
                    print(f"  GET {path}: {status} - {body}")

                    if status == 200:
                        print(f"  SUCCESS at {base_url}{path}!")

                        # Try creating an environment
                        payload = {
                            "spec": {
                                "machine": {"class": "g1-standard"},
                                "content": {
                                    "initializer": {
                                        "specs": [{
                                            "contextUrl": {
                                                "url": "https://github.com/gitpod-io/empty"
                                            }
                                        }]
                                    }
                                }
                            }
                        }

                        t0 = time.time()
                        r2 = httpx.post(f"{base_url}{path}", headers=headers, json=payload, timeout=30)
                        create_ms = (time.time() - t0) * 1000
                        print(f"  POST {path}: {r2.status_code} ({create_ms:.0f}ms)")
                        print(f"  Response: {r2.text[:300] if r2.text else '(empty)'}")
                        return r2.status_code, create_ms

                except httpx.ConnectError as e:
                    print(f"  GET {path}: Connection error")
                except httpx.ReadTimeout:
                    print(f"  GET {path}: Timeout")

        except Exception as e:
            print(f"  Error: {type(e).__name__}: {e}")

    # Try the connect-protocol-version header (Gitpod uses Connect RPC)
    print("\n--- Trying Connect RPC protocol ---")
    headers["Connect-Protocol-Version"] = "1"
    try:
        r = httpx.post(
            "https://app.gitpod.io/api/gitpod.v1.EnvironmentService/ListEnvironments",
            headers=headers,
            json={},
            timeout=10
        )
        print(f"  POST ListEnvironments: {r.status_code} - {r.text[:200] if r.text else '(empty)'}")

        if r.status_code == 200:
            print("  SUCCESS with Connect RPC!")

            # Create environment
            t0 = time.time()
            r2 = httpx.post(
                "https://app.gitpod.io/api/gitpod.v1.EnvironmentService/CreateEnvironment",
                headers=headers,
                json={
                    "spec": {
                        "machine": {"class": "g1-standard"},
                        "desiredPhase": "ENVIRONMENT_PHASE_RUNNING",
                        "content": {
                            "initializer": {
                                "specs": [{
                                    "contextUrl": {
                                        "url": "https://github.com/gitpod-io/empty"
                                    }
                                }]
                            }
                        }
                    }
                },
                timeout=30
            )
            create_ms = (time.time() - t0) * 1000
            print(f"  POST CreateEnvironment: {r2.status_code} ({create_ms:.0f}ms)")
            print(f"  Response: {r2.text[:500] if r2.text else '(empty)'}")
            return r2.status_code, create_ms
    except Exception as e:
        print(f"  Error: {type(e).__name__}: {e}")


if __name__ == "__main__":
    test_blaxel()
    test_ona()
