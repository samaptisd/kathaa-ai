import json

from asgiref.sync import async_to_sync, sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer

from chapters.models import ChapterWord
from core.services import get_service
from memory.services import record_word_event

from .models import Session


class SessionConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        self.session_id = self.scope["url_route"]["kwargs"]["session_id"]
        self.group_name = f"session_{self.session_id}"
        user = self.scope.get("user")
        session = await sync_to_async(Session.objects.filter(id=self.session_id).first)()
        if not user or not user.is_authenticated or not session or session.user_id != user.id:
            await self.close(code=4401)
            return
        self.session = session
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()
        await self.send_json({"type": "session.connected", "session_id": self.session_id, "state": session.state})

    async def disconnect(self, code):
        if hasattr(self, "group_name"):
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data=None, bytes_data=None):
        if text_data is None and bytes_data is not None:
            text_data = bytes_data.decode("utf-8", errors="ignore")
        if not text_data:
            return
        try:
            payload = json.loads(text_data)
        except json.JSONDecodeError:
            await self.send_json({"type": "error", "message": "Invalid JSON"})
            return
        await self.receive_json(payload)

    async def receive_json(self, content, **kwargs):
        message_type = content.get("type", "audio.chunk")
        if message_type == "audio.chunk":
            events = await sync_to_async(self.process_audio)(content)
            await self.channel_layer.group_send(
                self.group_name,
                {"type": "alignment.batch", "events": events},
            )
        elif message_type == "ping":
            await self.send_json({"type": "pong"})

    def process_audio(self, payload):
        expected = payload.get("words") or []
        attempt_no = int(payload.get("attempt_no") or 1)
        language = payload.get("language") or "en"
        aligned = get_service("stt").align(expected, language=language, attempt_no=attempt_no)
        results = []
        for item in aligned:
            word = ChapterWord.objects.filter(chapter=self.session.chapter, index=item["index"]).first()
            record_word_event(
                self.session,
                word,
                item["expected"],
                item["heard"],
                item["aligned"],
                attempt_no=attempt_no,
                source="ws",
            )
            results.append({**item, "word": word.text if word else item["expected"]})
        return results

    async def alignment_batch(self, event):
        await self.send_json({"type": "alignment.batch", "events": event["events"]})
