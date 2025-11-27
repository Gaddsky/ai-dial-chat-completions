from aidial_client import Dial, AsyncDial

from task.clients.base import BaseClient
from task.constants import DIAL_ENDPOINT, API_KEY
from task.models.message import Message
from task.models.role import Role


class DialClient(BaseClient):

    def __init__(self, deployment_name: str):
        super().__init__(deployment_name)
        self._deployment_name = deployment_name
        self._dial = Dial(base_url=DIAL_ENDPOINT, api_key=API_KEY)
        self._async_dial = AsyncDial(base_url=DIAL_ENDPOINT, api_key=API_KEY)

    def get_completion(self, messages: list[Message]) -> Message:
        response = self._dial.chat.completions.create(
            deployment_name=self._deployment_name,
            messages=[message.to_dict() for message in messages]
        )
        choice = next(iter(response.choices))
        if choice:
            message_text = choice.message.content
            print(message_text)
            return Message(Role.AI, message_text)
        raise Exception("No choice in response")

    async def stream_completion(self, messages: list[Message]) -> Message:
        chunks = await self._async_dial.chat.completions.create(
            deployment_name=self._deployment_name,
            messages=[message.to_dict() for message in messages],
            stream=True
        )
        message_chunks = []
        string_length = 0
        async for chunk in chunks:
            choice = next(iter(chunk.choices))
            chunk_text = choice.delta.content
            if chunk_text and chunk_text.strip():
                message_chunks.append(chunk_text)
                if "\n" in chunk_text:
                    string_length = 0
                else:
                    string_length += len(chunk_text)
                if string_length > 150:
                    print()
                    string_length = 0
                    chunk_text = chunk_text.lstrip()
                print(chunk_text, end="")
        print()
        if message_chunks:
            return Message(Role.AI, "".join(message_chunks))
        raise Exception("No choice in response")
