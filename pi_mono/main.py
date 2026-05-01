#!/usr/bin/env python3
"""Main entry point for Pi-Mono Agent.

This script demonstrates how to use the Pi-Mono framework with:
- SQLite storage for message history
- TUI channel for terminal interaction
- QQ channel (simulation mode)
- Feishu channel (simulation mode)
"""

import asyncio
import argparse
from pi_mono import Agent, SQLiteStorage, TUIChannel, QQChannel, FeishuChannel


async def main():
    parser = argparse.ArgumentParser(description="Pi-Mono Agent")
    parser.add_argument(
        "--channels",
        nargs="+",
        choices=["tui", "qq", "feishu"],
        default=["tui"],
        help="Channels to enable (default: tui)"
    )
    parser.add_argument(
        "--db",
        default="agent_history.db",
        help="SQLite database path (default: agent_history.db)"
    )
    args = parser.parse_args()

    # Initialize storage
    storage = SQLiteStorage(args.db)
    print(f"Using SQLite database: {args.db}")

    # Initialize agent
    agent = Agent(storage)

    # Register requested channels
    if "tui" in args.channels:
        agent.register_channel(TUIChannel())
        print("TUI channel registered")

    if "qq" in args.channels:
        agent.register_channel(QQChannel(simulation_mode=True))
        print("QQ channel registered (simulation mode)")

    if "feishu" in args.channels:
        agent.register_channel(FeishuChannel(simulation_mode=True))
        print("Feishu channel registered (simulation mode)")

    if not agent.channels:
        print("Error: No channels selected!")
        return

    # Run the agent
    try:
        await agent.run()
    except KeyboardInterrupt:
        print("\nShutting down...")
    finally:
        await storage.close()


if __name__ == "__main__":
    asyncio.run(main())
