import os
import time
from dotenv import load_dotenv
from daytona_sdk import Daytona, DaytonaConfig, CreateSandboxFromImageParams

load_dotenv()

def main():
    print("=== Sandbox Inception: Depth 0 (Kai) ===")
    print("Initializing Daytona Client...")

    try:
        daytona = Daytona(DaytonaConfig(api_key=os.environ["DAYTONA_API_KEY"]))

        print("Creating Daytona Sandbox...")
        t0 = time.time()
        sandbox = daytona.create(
            CreateSandboxFromImageParams(
                image="ubuntu:22.04",
                language="python",
                env_vars={"ANTHROPIC_API_KEY": os.environ.get("ANTHROPIC_API_KEY", "")},
            ),
            timeout=120,
        )
        create_ms = (time.time() - t0) * 1000
        print(f"Sandbox created in {create_ms:.0f}ms!")
        print(f"Sandbox ID: {sandbox.id}")

        # Test executing a command
        print("\nExecuting 'python3 --version' in sandbox...")
        t0 = time.time()
        response = sandbox.process.exec("python3 --version")
        exec_ms = (time.time() - t0) * 1000
        print(f"Output: {response.result.strip()}  ({exec_ms:.0f}ms)")

        # Runtime check
        print("\nRuntime check...")
        for cmd in ["node --version", "go version", "rustc --version", "git --version"]:
            r = sandbox.process.exec(cmd)
            status = r.result.strip() if r.exit_code == 0 else "NOT AVAILABLE"
            print(f"  {cmd}: {status}")

        print(f"\nSandbox {sandbox.id} is live and ready for Claude Code installation!")
        print(f"  Create time: {create_ms:.0f}ms")

    except Exception as e:
        print(f"Error occurred: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
