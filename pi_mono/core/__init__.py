"""Pi-Mono Agent Framework - Core Module"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Optional
import uuid
from datetime import datetime


@dataclass
class Message:
    """Represents a message in the agent system."""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    content: str = ""
    role: str = "user"  # user, assistant, system
    channel: str = ""
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "content": self.content,
            "role": self.role,
            "channel": self.channel,
            "timestamp": self.timestamp.isoformat(),
            "metadata": self.metadata
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Message":
        data["timestamp"] = datetime.fromisoformat(data["timestamp"])
        return cls(**data)


class Channel(ABC):
    """Abstract base class for communication channels."""

    def __init__(self, name: str):
        self.name = name
        self.running = False

    @abstractmethod
    async def start(self) -> None:
        """Start the channel."""
        pass

    @abstractmethod
    async def stop(self) -> None:
        """Stop the channel."""
        pass

    @abstractmethod
    async def send_message(self, message: Message) -> None:
        """Send a message through this channel."""
        pass

    @abstractmethod
    async def receive_message(self) -> Optional[Message]:
        """Receive a message from this channel."""
        pass


class Storage(ABC):
    """Abstract base class for message storage."""

    @abstractmethod
    async def save_message(self, message: Message) -> None:
        """Save a message to storage."""
        pass

    @abstractmethod
    async def get_history(self, limit: int = 100) -> list[Message]:
        """Get message history."""
        pass

    @abstractmethod
    async def get_channel_history(self, channel: str, limit: int = 100) -> list[Message]:
        """Get history for a specific channel."""
        pass


class Agent:
    """Main agent class that coordinates channels and storage."""

    def __init__(self, storage: Storage):
        self.storage = storage
        self.channels: dict[str, Channel] = {}
        self.running = False

    def register_channel(self, channel: Channel) -> None:
        """Register a channel with the agent."""
        self.channels[channel.name] = channel

    async def process_message(self, message: Message) -> Message:
        """Process an incoming message and generate a response."""
        # Save incoming message
        await self.storage.save_message(message)

        # Simple echo response (can be extended with AI logic)
        response = Message(
            content=f"[{message.channel}] Received: {message.content}",
            role="assistant",
            channel=message.channel
        )

        # Save response
        await self.storage.save_message(response)

        return response

    async def run(self) -> None:
        """Run the agent and all registered channels."""
        self.running = True
        print(f"Agent started with channels: {list(self.channels.keys())}")

        # Start all channels
        for channel in self.channels.values():
            await channel.start()

        try:
            while self.running:
                # Check each channel for messages
                for channel in self.channels.values():
                    message = await channel.receive_message()
                    if message:
                        response = await self.process_message(message)
                        await channel.send_message(response)
        finally:
            await self.stop()

    async def stop(self) -> None:
        """Stop the agent and all channels."""
        self.running = False
        for channel in self.channels.values():
            await channel.stop()
        print("Agent stopped")
