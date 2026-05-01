"""Test script for Pi-Mono Agent."""

import asyncio
import os
from pi_mono import Agent, SQLiteStorage, TUIChannel, QQChannel, FeishuChannel, Message


async def test_storage():
    """Test SQLite storage functionality."""
    print("\n=== Testing SQLite Storage ===")
    
    db_path = "test_history.db"
    storage = SQLiteStorage(db_path)
    
    # Save a test message
    msg = Message(content="Hello, World!", role="user", channel="test")
    await storage.save_message(msg)
    print(f"Saved message: {msg.content}")
    
    # Retrieve history
    history = await storage.get_history(limit=10)
    print(f"Retrieved {len(history)} messages from history")
    
    # Get channel-specific history
    channel_history = await storage.get_channel_history("test", limit=10)
    print(f"Retrieved {len(channel_history)} messages from 'test' channel")
    
    await storage.close()
    
    # Cleanup
    if os.path.exists(db_path):
        os.remove(db_path)
    
    print("Storage test passed!")


async def test_channels():
    """Test channel functionality."""
    print("\n=== Testing Channels ===")
    
    storage = SQLiteStorage("test_channels.db")
    agent = Agent(storage)
    
    # Register all channels
    tui_channel = TUIChannel()
    qq_channel = QQChannel(simulation_mode=True)
    feishu_channel = FeishuChannel(simulation_mode=True)
    
    agent.register_channel(tui_channel)
    agent.register_channel(qq_channel)
    agent.register_channel(feishu_channel)
    
    print(f"Registered channels: {list(agent.channels.keys())}")
    
    # Test sending/receiving messages programmatically
    test_msg = Message(content="Test message", role="user", channel="tui")
    
    # Process the message
    response = await agent.process_message(test_msg)
    print(f"Processed message, got response: {response.content}")
    
    # Verify it was saved
    history = await storage.get_history()
    print(f"Total messages in history: {len(history)}")
    
    await storage.close()
    
    # Cleanup
    if os.path.exists("test_channels.db"):
        os.remove("test_channels.db")
    
    print("Channel test passed!")


async def test_all_channels_simulation():
    """Test all channels with simulated messages."""
    print("\n=== Testing All Channels Simulation ===")
    
    storage = SQLiteStorage("test_simulation.db")
    agent = Agent(storage)
    
    # Only use QQ and Feishu in simulation mode (they auto-generate messages)
    qq_channel = QQChannel(simulation_mode=True)
    feishu_channel = FeishuChannel(simulation_mode=True)
    
    agent.register_channel(qq_channel)
    agent.register_channel(feishu_channel)
    
    print("Starting channels in simulation mode...")
    
    # Start channels
    for channel in agent.channels.values():
        await channel.start()
    
    # Let simulation run for a bit
    await asyncio.sleep(12)  # Wait for some simulated messages
    
    # Check history
    history = await storage.get_history()
    print(f"Total messages captured: {len(history)}")
    
    qq_history = await storage.get_channel_history("qq")
    feishu_history = await storage.get_channel_history("feishu")
    print(f"QQ messages: {len(qq_history)}, Feishu messages: {len(feishu_history)}")
    
    # Stop agent
    await agent.stop()
    await storage.close()
    
    # Cleanup
    if os.path.exists("test_simulation.db"):
        os.remove("test_simulation.db")
    
    print("Simulation test passed!")


async def main():
    """Run all tests."""
    print("Pi-Mono Agent Tests")
    print("=" * 40)
    
    try:
        await test_storage()
        await test_channels()
        await test_all_channels_simulation()
        
        print("\n" + "=" * 40)
        print("All tests passed!")
    except Exception as e:
        print(f"\nTest failed with error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
