import json
from channels.generic.websocket import AsyncWebsocketConsumer

class PLCDataConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.accept()
        await self.send(text_data=json.dumps({'message': 'Connected to PLC data feed'}))

    async def disconnect(self, close_code):
        pass

    async def receive(self, text_data):
        # Handle any incoming messages from the client if needed
        pass

    async def send_plc_data(self, event):
        # Send PLC data to the WebSocket client
        await self.send(text_data=json.dumps(event['data']))