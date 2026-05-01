"""TUI Channel for Pi-Mono - Terminal User Interface."""

import asyncio
from typing import Optional
from rich.console import Console
from rich.panel import Panel

from ..core import Channel, Message


class TUIChannel(Channel):
    """Terminal-based user interface channel."""

    def __init__(self):
        super().__init__("tui")
        self.console = Console()
        self._message_queue: asyncio.Queue[Optional[Message]] = asyncio.Queue()
        self._input_task: Optional[asyncio.Task] = None

    async def start(self) -> None:
        """Start the TUI channel."""
        self.running = True
        self.console.print(Panel("[bold green]TUI Channel Started[/bold green]"))
        self.console.print("Type messages and press Enter. Type 'quit' to exit.")
        # Start input listener in background
        self._input_task = asyncio.create_task(self._listen_for_input())

    async def stop(self) -> None:
        """Stop the TUI channel."""
        self.running = False
        if self._input_task:
            self._input_task.cancel()
            try:
                await self._input_task
            except asyncio.CancelledError:
                pass
        await self._message_queue.put(None)  # Signal end of messages
        self.console.print(Panel("[bold yellow]TUI Channel Stopped[/bold yellow]"))

    async def _listen_for_input(self) -> None:
        """Listen for user input in a non-blocking way."""
        loop = asyncio.get_event_loop()
        while self.running:
            try:
                # Use run_in_executor to make input non-blocking
                text = await loop.run_in_executor(None, input, "You: ")
                if text.lower() == "quit":
                    self.running = False
                    break
                if text.strip():
                    message = Message(content=text, role="user", channel="tui")
                    await self._message_queue.put(message)
            except EOFError:
                break
            except Exception as e:
                self.console.print(f"[red]Error reading input: {e}[/red]")
                await asyncio.sleep(0.1)

    async def send_message(self, message: Message) -> None:
        """Send a message to the TUI."""
        self.console.print(Panel(f"[bold blue]Agent:[/bold blue] {message.content}", border_style="blue"))

    async def receive_message(self) -> Optional[Message]:
        """Receive a message from the TUI queue."""
        try:
            # Non-blocking get with timeout
            return await asyncio.wait_for(self._message_queue.get(), timeout=0.1)
        except asyncio.TimeoutError:
            return None
