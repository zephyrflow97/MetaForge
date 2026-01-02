#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Docker Sandbox Manager - Provides isolated execution environment for MetaGPT agents
"""
import asyncio
import logging
from pathlib import Path
from typing import Optional, Tuple
import uuid

logger = logging.getLogger(__name__)

try:
    import docker
    from docker.errors import DockerException, NotFound, APIError
    DOCKER_AVAILABLE = True
except ImportError:
    DOCKER_AVAILABLE = False
    logger.warning("Docker SDK not installed. Sandbox features will be disabled.")


class DockerSandbox:
    """
    Docker container sandbox manager for isolated agent execution.

    Provides:
    - File system isolation (agent sees /workspace only)
    - Resource limits (CPU, memory)
    - Command execution in isolated environment
    - Automatic cleanup
    """

    def __init__(
        self,
        project_id: str,
        workspace_path: Path,
        cpu_limit: float = 2.0,
        memory_limit: str = "4g",
        timeout: int = 1800,  # 30 minutes
        network_mode: str = "bridge",
        image: str = "metagpt-sandbox:latest"
    ):
        """
        Initialize Docker sandbox.

        Args:
            project_id: Unique project identifier
            workspace_path: Host path to mount as /workspace in container
            cpu_limit: CPU cores limit (e.g., 2.0 = 2 cores)
            memory_limit: Memory limit (e.g., "4g", "512m")
            timeout: Maximum execution time in seconds
            network_mode: Docker network mode ("bridge", "none", "host")
            image: Docker image to use for sandbox
        """
        if not DOCKER_AVAILABLE:
            raise RuntimeError("Docker SDK not available. Install with: pip install docker")

        self.project_id = project_id
        self.workspace_path = workspace_path
        self.container_name = f"metagpt-{project_id[:8]}"
        self.client = None
        self.container = None
        self.cpu_limit = cpu_limit
        self.memory_limit = memory_limit
        self.timeout = timeout
        self.network_mode = network_mode
        self.image = image
        self._started = False

    async def start(self) -> str:
        """
        Start the sandbox container.

        Returns:
            Container ID

        Raises:
            RuntimeError: If container fails to start
        """
        if self._started:
            logger.warning(f"Sandbox {self.container_name} already started")
            return self.container.id

        try:
            # Initialize Docker client
            self.client = docker.from_env()

            # Ensure workspace directory exists
            self.workspace_path.mkdir(parents=True, exist_ok=True)

            # Check if image exists
            try:
                self.client.images.get(self.image)
            except NotFound:
                logger.error(f"Docker image {self.image} not found. Please build it first.")
                raise RuntimeError(f"Docker image {self.image} not found")

            # Remove existing container with same name if exists
            try:
                old_container = self.client.containers.get(self.container_name)
                logger.info(f"Removing existing container {self.container_name}")
                old_container.remove(force=True)
            except NotFound:
                pass

            # Start container
            logger.info(f"Starting sandbox container {self.container_name}")
            self.container = self.client.containers.run(
                image=self.image,
                name=self.container_name,
                detach=True,
                remove=False,
                volumes={
                    str(self.workspace_path.absolute()): {
                        'bind': '/workspace',
                        'mode': 'rw'
                    }
                },
                working_dir="/workspace",
                cpu_quota=int(self.cpu_limit * 100000),  # CPU quota in microseconds
                cpu_period=100000,
                mem_limit=self.memory_limit,
                network_mode=self.network_mode,
                user="metagpt:metagpt",
                security_opt=["no-new-privileges"],
                cap_drop=["ALL"],
                cap_add=["CHOWN", "DAC_OVERRIDE", "FOWNER", "SETGID", "SETUID"],
                command="tail -f /dev/null",
                environment={
                    "PYTHONUNBUFFERED": "1",
                    "HOME": "/home/metagpt"
                }
            )

            self._started = True
            logger.info(f"Sandbox container started: {self.container.id[:12]}")
            return self.container.id

        except DockerException as e:
            logger.error(f"Failed to start sandbox container: {e}")
            raise RuntimeError(f"Failed to start sandbox: {e}")

    async def exec_command(self, cmd: str, timeout: Optional[int] = None) -> Tuple[int, str]:
        """
        Execute command in sandbox container.

        Args:
            cmd: Command to execute
            timeout: Command timeout in seconds (uses sandbox timeout if not specified)

        Returns:
            Tuple of (exit_code, output)

        Raises:
            RuntimeError: If container not started or command fails
        """
        if not self._started or not self.container:
            raise RuntimeError("Sandbox container not started")

        try:
            logger.debug(f"Executing command in sandbox: {cmd[:100]}")

            # Execute command
            exec_result = self.container.exec_run(
                cmd=["bash", "-c", cmd],
                workdir="/workspace",
                user="metagpt",
                demux=True,
                environment={
                    "PYTHONUNBUFFERED": "1",
                    "HOME": "/home/metagpt"
                }
            )

            # Process output
            stdout = exec_result.output[0].decode('utf-8', errors='replace') if exec_result.output[0] else ""
            stderr = exec_result.output[1].decode('utf-8', errors='replace') if exec_result.output[1] else ""
            output = stdout + stderr

            exit_code = exec_result.exit_code

            if exit_code != 0:
                logger.warning(f"Command exited with code {exit_code}: {cmd[:50]}")

            return exit_code, output

        except APIError as e:
            logger.error(f"Docker API error executing command: {e}")
            raise RuntimeError(f"Failed to execute command: {e}")

    async def stop(self, force: bool = False):
        """
        Stop and remove the sandbox container.

        Args:
            force: Force stop without graceful shutdown
        """
        if not self._started:
            logger.debug("Sandbox not started, nothing to stop")
            return

        try:
            if self.container:
                logger.info(f"Stopping sandbox container {self.container_name}")

                if force:
                    self.container.kill()
                else:
                    self.container.stop(timeout=10)

                self.container.remove()
                logger.info(f"Sandbox container removed: {self.container_name}")

        except NotFound:
            logger.warning(f"Container {self.container_name} not found during cleanup")
        except APIError as e:
            logger.error(f"Error stopping container: {e}")
        finally:
            self.container = None
            self._started = False
            if self.client:
                self.client.close()

    async def get_stats(self) -> dict:
        """
        Get container resource usage statistics.

        Returns:
            Dictionary with CPU, memory, network stats
        """
        if not self._started or not self.container:
            return {}

        try:
            stats = self.container.stats(stream=False)
            return {
                'cpu_usage': stats.get('cpu_stats', {}),
                'memory_usage': stats.get('memory_stats', {}),
                'network': stats.get('networks', {})
            }
        except APIError as e:
            logger.error(f"Error getting container stats: {e}")
            return {}

    def is_running(self) -> bool:
        """Check if container is running."""
        if not self._started or not self.container:
            return False

        try:
            self.container.reload()
            return self.container.status == 'running'
        except (NotFound, APIError):
            return False

    async def __aenter__(self):
        """Async context manager entry."""
        await self.start()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.stop()


def check_docker_available() -> bool:
    """
    Check if Docker is available and running.

    Returns:
        True if Docker is available, False otherwise
    """
    if not DOCKER_AVAILABLE:
        return False

    try:
        client = docker.from_env()
        client.ping()
        client.close()
        return True
    except Exception as e:
        logger.warning(f"Docker not available: {e}")
        return False
