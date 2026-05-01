"""Feishu (Lark) Channel for Pi-Mono - Feishu Messaging Platform Integration."""

import asyncio
from typing import Optional
import hashlib
import hmac
import time
import json

from ..core import Channel, Message


class FeishuChannel(Channel):
    """Feishu (Lark) messaging platform channel.
    
    In production, this would integrate with:
    - Feishu Open Platform APIs
    - Feishu Bot webhooks
    """

    def __init__(
        self,
        app_id: str = "cli_a1b2c3d4e5f6g7h8",
        app_secret: str = "your_app_secret",
        simulation_mode: bool = True
    ):
        super().__init__("feishu")
        self.app_id = app_id
        self.app_secret = app_secret
        self.simulation_mode = simulation_mode
        self._message_queue: asyncio.Queue[Optional[Message]] = asyncio.Queue()
        self._connected = False
        self._tenant_access_token: Optional[str] = None

    async def start(self) -> None:
        """Start the Feishu channel."""
        self.running = True
        
        if self.simulation_mode:
            print(f"[Feishu] Starting in simulation mode for App: {self.app_id}")
            self._connected = True
            # Simulate receiving messages periodically
            asyncio.create_task(self._simulate_messages())
        else:
            # Production mode would connect to actual Feishu API
            print(f"[Feishu] Connecting to Feishu for: {self.app_id}")
            await self._get_tenant_access_token()

    async def _get_tenant_access_token(self) -> None:
        """Get tenant access token from Feishu API."""
        # In production, this would call Feishu's auth endpoint
        # POST https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal
        import httpx
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal",
                json={"app_id": self.app_id, "app_secret": self.app_secret}
            )
            data = response.json()
            if data.get("code") == 0:
                self._tenant_access_token = data["tenant_access_token"]
                self._connected = True
                print("[Feishu] Connected and got access token")
            else:
                print(f"[Feishu] Failed to get access token: {data}")

    async def _simulate_messages(self) -> None:
        """Simulate incoming Feishu messages for testing."""
        test_messages = [
            "Hello from Feishu!",
            "飞书测试消息",
            "Task reminder: Meeting at 3pm",
        ]
        count = 0
        while self.running and count < len(test_messages):
            await asyncio.sleep(5)  # Wait 5 seconds between simulated messages
            message = Message(
                content=test_messages[count],
                role="user",
                channel="feishu",
                metadata={"feishu_app_id": self.app_id}
            )
            await self._message_queue.put(message)
            print(f"[Feishu] Simulated message received: {test_messages[count]}")
            count += 1

    async def stop(self) -> None:
        """Stop the Feishu channel."""
        self.running = False
        self._connected = False
        self._tenant_access_token = None
        await self._message_queue.put(None)
        print("[Feishu] Channel stopped")

    async def send_message(self, message: Message) -> None:
        """Send a message through Feishu."""
        if self.simulation_mode:
            print(f"[Feishu] Sending: {message.content}")
        else:
            # Production mode would send via Feishu API
            # POST https://open.feishu.cn/open-apis/im/v1/messages
            import httpx
            
            headers = {
                "Authorization": f"Bearer {self._tenant_access_token}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "receive_id": message.metadata.get("receive_id", "default"),
                "msg_type": "text",
                "content": json.dumps({"text": message.content})
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://open.feishu.cn/open-apis/im/v1/messages",
                    headers=headers,
                    json=payload
                )
                print(f"[Feishu] Send response: {response.status_code}")

    async def receive_message(self) -> Optional[Message]:
        """Receive a message from Feishu."""
        try:
            return await asyncio.wait_for(self._message_queue.get(), timeout=0.1)
        except asyncio.TimeoutError:
            return None

    def verify_signature(self, timestamp: str, nonce: str, signature: str) -> bool:
        """Verify request signature from Feishu."""
        # In production, use this to verify webhook requests
        sign_str = timestamp + nonce + self.app_secret
        calculated = hashlib.sha256(sign_str.encode()).hexdigest()
        return hmac.compare_digest(calculated, signature)
