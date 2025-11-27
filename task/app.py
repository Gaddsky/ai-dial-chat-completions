import asyncio

from task.clients.client import DialClient
from task.constants import DEFAULT_SYSTEM_PROMPT
from task.models.conversation import Conversation
from task.models.message import Message
from task.models.role import Role


client = DialClient("gpt-4")
custom_client = DialClient("gpt-4o")


async def start(stream: bool) -> None:
    user_input = input(
        f"Enter system prompt (default '{DEFAULT_SYSTEM_PROMPT}': ").strip()
    system_prompt = user_input or DEFAULT_SYSTEM_PROMPT

    conversation = Conversation()

    system_prompt_message = Message(Role.SYSTEM, system_prompt)
    conversation.add_message(system_prompt_message)
    while True:
        user_input = input("Enter prompt or 'exit': ").strip()
        if user_input == "exit":
            break
        user_message = Message(Role.USER, user_input)
        conversation.add_message(user_message)
        if stream:
            response = await custom_client.stream_completion(conversation.get_messages())
        else:
            response = custom_client.get_completion(conversation.get_messages())
        conversation.add_message(response)


asyncio.run(
    start(True)
)
