# Pi-Mono Agent Framework

A simple agent framework with multiple communication channels and SQLite history storage.

## Features

- **Multi-channel support**: TUI (Terminal), QQ, and Feishu (Lark)
- **SQLite storage**: Persistent message history
- **Async architecture**: Built with asyncio for efficient concurrent operations
- **Extensible design**: Easy to add new channels or storage backends

## Installation

```bash
pip install pydantic httpx aiohttp sqlite-utils rich
```

## Project Structure

```
pi_mono/
├── __init__.py          # Package exports
├── main.py              # Entry point script
├── test_agent.py        # Test suite
├── core/
│   └── __init__.py      # Core classes: Agent, Channel, Message, Storage
├── channels/
│   ├── __init__.py
│   ├── tui.py           # Terminal UI channel
│   ├── qq.py            # QQ messaging channel
│   └── feishu.py        # Feishu/Lark channel
└── storage/
    ├── __init__.py
    └── sqlite.py        # SQLite storage implementation
```

## Usage

### Basic Usage (TUI only)

```bash
cd /workspace
PYTHONPATH=/workspace:$PYTHONPATH python pi_mono/main.py
```

### Multiple Channels

```bash
# Run with TUI and simulated QQ/Feishu channels
PYTHONPATH=/workspace:$PYTHONPATH python pi_mono/main.py --channels tui qq feishu

# Specify custom database path
PYTHONPATH=/workspace:$PYTHONPATH python pi_mono/main.py --db my_history.db
```

### Run Tests

```bash
PYTHONPATH=/workspace:$PYTHONPATH python pi_mono/test_agent.py
```

## Channel Details

### TUI Channel
- Interactive terminal interface
- Real-time message input/output
- Rich formatting with colored panels

### QQ Channel
- Simulation mode for testing (default)
- Production mode ready for go-cqhttp/NoneBot integration
- Supports sending and receiving messages

### Feishu Channel
- Simulation mode for testing (default)
- Production mode ready for Feishu Open Platform API
- Includes signature verification for webhooks
- Tenant access token management

## Architecture

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│   TUI       │     │     QQ       │     │   Feishu    │
│  Channel    │     │   Channel    │     │   Channel   │
└──────┬──────┘     └──────┬───────┘     └──────┬──────┘
       │                   │                    │
       └───────────────────┼────────────────────┘
                           │
                    ┌──────▼──────┐
                    │    Agent    │
                    │  (Core)     │
                    └──────┬──────┘
                           │
                    ┌──────▼──────┐
                    │   SQLite    │
                    │   Storage   │
                    └─────────────┘
```

## Extending

### Adding a New Channel

```python
from pi_mono.core import Channel, Message

class MyChannel(Channel):
    async def start(self) -> None:
        # Initialize connection
        pass
    
    async def stop(self) -> None:
        # Cleanup
        pass
    
    async def send_message(self, message: Message) -> None:
        # Send logic
        pass
    
    async def receive_message(self) -> Optional[Message]:
        # Receive logic
        pass
```

### Adding Custom Storage

```python
from pi_mono.core import Storage, Message

class MyStorage(Storage):
    async def save_message(self, message: Message) -> None:
        # Save logic
        pass
    
    async def get_history(self, limit: int = 100) -> list[Message]:
        # Retrieve logic
        pass
    
    async def get_channel_history(self, channel: str, limit: int = 100) -> list[Message]:
        # Channel-specific retrieve logic
        pass
```

## License

MIT
