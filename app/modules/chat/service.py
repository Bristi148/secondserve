import json

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.integrations.llm.client import create_chat_completion
from app.integrations.llm.prompts import build_system_prompt
from app.modules.auth.models import User
from app.modules.chat.schemas import ChatRequest, ChatResponse, ToolCallTrace
from app.modules.chat.tools import TOOL_DEFINITIONS, execute_tool

MAX_TOOL_ROUNDS = 5


class ChatService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def chat(self, request: ChatRequest, current_user: User) -> ChatResponse:
        messages: list[dict] = [
            {
                "role": "system",
                "content": build_system_prompt(current_user.full_name, current_user.role),
            }
        ]
        for item in request.history:
            messages.append({"role": item.role, "content": item.content})
        messages.append({"role": "user", "content": request.message})

        tools_used: list[ToolCallTrace] = []

        for _ in range(MAX_TOOL_ROUNDS):
            response = await create_chat_completion(
                messages=messages,
                tools=TOOL_DEFINITIONS,
            )
            assistant_msg = response.choices[0].message

            if not assistant_msg.tool_calls:
                return ChatResponse(
                    reply=assistant_msg.content or "",
                    tools_used=tools_used,
                    model=settings.llm_model,
                )

            messages.append(
                {
                    "role": "assistant",
                    "content": assistant_msg.content or "",
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments or "{}",
                            },
                        }
                        for tc in assistant_msg.tool_calls
                    ],
                }
            )

            for tc in assistant_msg.tool_calls:
                raw_args = tc.function.arguments or "{}"
                try:
                    parsed_args = json.loads(raw_args)
                    if not isinstance(parsed_args, dict):
                        parsed_args = {}
                except json.JSONDecodeError:
                    parsed_args = {}

                result = await execute_tool(
                    name=tc.function.name,
                    arguments=parsed_args,
                    session=self.session,
                    current_user=current_user,
                )
                serialized = json.dumps(result, default=str)
                preview = serialized[:180] + ("..." if len(serialized) > 180 else "")
                tools_used.append(
                    ToolCallTrace(
                        name=tc.function.name,
                        arguments=parsed_args,
                        result_preview=preview,
                    )
                )
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": serialized,
                    }
                )

        # Final turn without tools if MAX_TOOL_ROUNDS was reached
        final_response = await create_chat_completion(messages=messages, tools=None)
        final_text = final_response.choices[0].message.content or ""
        return ChatResponse(
            reply=final_text,
            tools_used=tools_used,
            model=settings.llm_model,
        )
