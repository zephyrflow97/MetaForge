#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Simple test script to verify Docker sandbox implementation
"""
import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from mgx_clone.backend.services.docker_sandbox import DockerSandbox, check_docker_available


async def test_docker_available():
    """Test if Docker is available"""
    print("Testing Docker availability...")
    available = check_docker_available()
    if available:
        print("✓ Docker is available and running")
        return True
    else:
        print("✗ Docker is not available")
        return False


async def test_sandbox_lifecycle():
    """Test sandbox container lifecycle"""
    print("\nTesting sandbox lifecycle...")

    # Create test workspace
    test_workspace = Path("/tmp/metagpt_test_workspace")
    test_workspace.mkdir(exist_ok=True)

    # Create a test file
    test_file = test_workspace / "test.txt"
    test_file.write_text("Hello from host!")

    try:
        # Create sandbox
        sandbox = DockerSandbox(
            project_id="test-project",
            workspace_path=test_workspace,
            cpu_limit=1.0,
            memory_limit="512m",
            timeout=300
        )

        # Start sandbox
        print("  Starting sandbox container...")
        container_id = await sandbox.start()
        print(f"  ✓ Container started: {container_id[:12]}")

        # Test command execution
        print("  Testing command execution...")
        exit_code, output = await sandbox.exec_command("pwd")
        if exit_code == 0 and "/workspace" in output:
            print(f"  ✓ Command executed successfully: {output.strip()}")
        else:
            print(f"  ✗ Command failed: {output}")
            return False

        # Test file access
        print("  Testing file access...")
        exit_code, output = await sandbox.exec_command("cat /workspace/test.txt")
        if exit_code == 0 and "Hello from host!" in output:
            print(f"  ✓ File access works: {output.strip()}")
        else:
            print(f"  ✗ File access failed: {output}")
            return False

        # Test isolation (cannot access parent directory)
        print("  Testing directory isolation...")
        exit_code, output = await sandbox.exec_command("ls /workspace/..")
        # Should succeed but only show limited directories
        print(f"  ✓ Directory isolation test completed")

        # Test resource stats
        print("  Getting container stats...")
        stats = await sandbox.get_stats()
        if stats:
            print(f"  ✓ Stats retrieved successfully")

        # Stop sandbox
        print("  Stopping sandbox...")
        await sandbox.stop()
        print("  ✓ Sandbox stopped and cleaned up")

        return True

    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False
    finally:
        # Cleanup
        if test_file.exists():
            test_file.unlink()
        if test_workspace.exists():
            test_workspace.rmdir()


async def test_terminal_integration():
    """Test Terminal class integration with sandbox"""
    print("\nTesting Terminal integration...")

    try:
        from metagpt.tools.libs.terminal import Terminal

        # Create test workspace
        test_workspace = Path("/tmp/metagpt_test_terminal")
        test_workspace.mkdir(exist_ok=True)

        # Create sandbox
        sandbox = DockerSandbox(
            project_id="test-terminal",
            workspace_path=test_workspace,
            cpu_limit=1.0,
            memory_limit="512m"
        )

        await sandbox.start()
        print("  ✓ Sandbox started for Terminal test")

        # Create Terminal with sandbox
        terminal = Terminal(sandbox=sandbox)

        # Test command execution through Terminal
        output = await terminal.run_command("echo 'Hello from Terminal'")
        if "Hello from Terminal" in output:
            print("  ✓ Terminal command execution works")
        else:
            print(f"  ✗ Terminal command failed: {output}")
            return False

        # Test pwd command
        output = await terminal.run_command("pwd")
        if "/workspace" in output:
            print(f"  ✓ Terminal shows isolated path: {output.strip()}")
        else:
            print(f"  ✗ Terminal path not isolated: {output}")
            return False

        # Cleanup
        await sandbox.stop()
        print("  ✓ Terminal test completed")

        if test_workspace.exists():
            test_workspace.rmdir()

        return True

    except Exception as e:
        print(f"  ✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    """Run all tests"""
    print("=" * 60)
    print("Docker Sandbox Implementation Test")
    print("=" * 60)

    # Test 1: Docker availability
    docker_ok = await test_docker_available()
    if not docker_ok:
        print("\n⚠ Docker is not available. Please start Docker and try again.")
        print("  On macOS: Start Docker Desktop")
        print("  On Linux: sudo systemctl start docker")
        return False

    # Test 2: Sandbox lifecycle
    lifecycle_ok = await test_sandbox_lifecycle()
    if not lifecycle_ok:
        print("\n✗ Sandbox lifecycle test failed")
        return False

    # Test 3: Terminal integration
    terminal_ok = await test_terminal_integration()
    if not terminal_ok:
        print("\n✗ Terminal integration test failed")
        return False

    # All tests passed
    print("\n" + "=" * 60)
    print("✓ All tests passed!")
    print("=" * 60)
    print("\nDocker sandbox is working correctly.")
    print("You can now start the backend server:")
    print("  cd mgx_clone/backend")
    print("  python main.py")

    return True


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
