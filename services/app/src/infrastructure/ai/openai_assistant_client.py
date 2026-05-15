import json
from typing import Any

from openai import AsyncOpenAI

from src.application.dto.assistant_dto import (
    AssistantChatInput,
    AssistantChatOutput,
    AssistantOperationOutput,
)
from src.application.dto.comment_dto import CreateCommentInput
from src.application.dto.ticket_dto import CreateTicketInput
from src.application.ports.ai_assistant_client import AiAssistantClient
from src.application.use_cases.tickets.add_ticket_comment_use_case import AddTicketCommentUseCase
from src.application.use_cases.tickets.create_ticket_use_case import (
    CreateTicketUseCase,
)
from src.application.use_cases.tickets.list_tickets_use_case import (
    ListTicketsUseCase,
)
from src.application.use_cases.tickets.reassing_ticket_use_case import ReassignTicketUseCase

from src.application.use_cases.tickets.update_ticket_status_use_case import (
    UpdateTicketStatusUseCase,
)
from src.domain.enums.ticket_priority import TicketPriority
from src.domain.enums.ticket_status import TicketStatus


class OpenAITicketAssistantClient(AiAssistantClient):
    def __init__(
            self,
            api_key: str,
            model: str,
            list_tickets_use_case: ListTicketsUseCase,
            create_ticket_use_case: CreateTicketUseCase,
            update_ticket_status_use_case: UpdateTicketStatusUseCase,
            reassign_ticket_use_case: ReassignTicketUseCase,
            add_ticket_comment_use_case: AddTicketCommentUseCase,
    ) -> None:
        self.client = AsyncOpenAI(api_key=api_key)
        self.model = model
        self.list_tickets_use_case = list_tickets_use_case
        self.create_ticket_use_case = create_ticket_use_case
        self.update_ticket_status_use_case = update_ticket_status_use_case
        self.reassign_ticket_use_case = reassign_ticket_use_case
        self.add_ticket_comment_use_case = add_ticket_comment_use_case

    async def chat(
            self,
            data: AssistantChatInput,
    ) -> AssistantChatOutput:
        response = await self.client.responses.create(
            model=self.model,
            input=[
                {
                    "role": "system",
                    "content": self._system_prompt(),
                },
                {
                    "role": "user",
                    "content": data.message,
                },
            ],
            tools=self._tools(),
        )

        operations: list[AssistantOperationOutput] = []

        while True:
            tool_calls = [
                item
                for item in response.output
                if item.type == "function_call"
            ]

            if not tool_calls:
                break

            tool_outputs = []

            for tool_call in tool_calls:
                result = await self._execute_tool(
                    user_id=data.user_id,
                    tool_name=tool_call.name,
                    arguments=json.loads(tool_call.arguments or "{}"),
                )

                operations.append(
                    AssistantOperationOutput(
                        operation=tool_call.name,
                        status="success",
                        details=result,
                    )
                )

                tool_outputs.append(
                    {
                        "type": "function_call_output",
                        "call_id": tool_call.call_id,
                        "output": json.dumps(result),
                    }
                )

            response = await self.client.responses.create(
                model=self.model,
                previous_response_id=response.id,
                input=tool_outputs,
                tools=self._tools(),
            )

        return AssistantChatOutput(
            answer=response.output_text,
            operations=operations,
        )

    def _system_prompt(self) -> str:
        return """
You are a ticketing assistant inside a web ticketing system.

You can help authenticated users:
- list tickets with filters
- create tickets
- update ticket status
- reassign tickets
- add comments to tickets

Rules:
- Use tools when the user asks to perform an action or retrieve ticket data.
- Never invent ticket IDs or users.
- If required information is missing, ask for it.
- Keep answers concise.
- Explain which operation was performed.
"""

    def _tools(self) -> list[dict[str, Any]]:
        return [
            {
                "type": "function",
                "name": "list_tickets",
                "description": "List tickets using optional filters.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "status": {
                            "type": "string",
                            "enum": [
                                "OPEN",
                                "IN_PROGRESS",
                                "IN_REVIEW",
                                "CLOSED",
                            ],
                        },
                        "priority": {
                            "type": "string",
                            "enum": [
                                "LOW",
                                "MEDIUM",
                                "HIGH",
                                "URGENT",
                            ],
                        },
                        "assignee_id": {
                            "type": "integer",
                        },
                        "author_id": {
                            "type": "integer",
                        },
                        "search": {
                            "type": "string",
                        },
                    },
                    "additionalProperties": False,
                },
            },
            {
                "type": "function",
                "name": "create_ticket",
                "description": "Create a new ticket.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "title": {
                            "type": "string",
                        },
                        "description": {
                            "type": "string",
                        },
                        "priority": {
                            "type": "string",
                            "enum": [
                                "LOW",
                                "MEDIUM",
                                "HIGH",
                                "URGENT",
                            ],
                        },
                        "assignee_id": {
                            "type": ["integer", "null"],
                        },
                    },
                    "required": [
                        "title",
                        "description",
                        "priority",
                    ],
                    "additionalProperties": False,
                },
            },
            {
                "type": "function",
                "name": "update_ticket_status",
                "description": "Update the status of a ticket.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "ticket_id": {
                            "type": "integer",
                        },
                        "status": {
                            "type": "string",
                            "enum": [
                                "OPEN",
                                "IN_PROGRESS",
                                "IN_REVIEW",
                                "CLOSED",
                            ],
                        },
                    },
                    "required": [
                        "ticket_id",
                        "status",
                    ],
                    "additionalProperties": False,
                },
            },
            {
                "type": "function",
                "name": "reassign_ticket",
                "description": "Reassign a ticket to another user.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "ticket_id": {
                            "type": "integer",
                        },
                        "assignee_id": {
                            "type": "integer",
                        },
                    },
                    "required": [
                        "ticket_id",
                        "assignee_id",
                    ],
                    "additionalProperties": False,
                },
            },
            {
                "type": "function",
                "name": "add_comment",
                "description": "Add a comment to a ticket.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "ticket_id": {
                            "type": "integer",
                        },
                        "body": {
                            "type": "string",
                        },
                    },
                    "required": [
                        "ticket_id",
                        "body",
                    ],
                    "additionalProperties": False,
                },
            },
        ]

    async def _execute_tool(
            self,
            user_id: int,
            tool_name: str,
            arguments: dict[str, Any],
    ) -> dict[str, Any]:
        if tool_name == "list_tickets":
            return await self._list_tickets(arguments)

        if tool_name == "create_ticket":
            return await self._create_ticket(
                user_id=user_id,
                arguments=arguments,
            )

        if tool_name == "update_ticket_status":
            return await self._update_ticket_status(
                user_id=user_id,
                arguments=arguments,
            )

        if tool_name == "reassign_ticket":
            return await self._reassign_ticket(
                user_id=user_id,
                arguments=arguments,
            )

        if tool_name == "add_comment":
            return await self._add_comment(
                user_id=user_id,
                arguments=arguments,
            )

        return {
            "error": f"Unknown tool: {tool_name}",
        }

    async def _list_tickets(
            self,
            arguments: dict[str, Any],
    ) -> dict[str, Any]:
        tickets = await self.list_tickets_use_case.execute(
            status=(
                TicketStatus(arguments["status"])
                if arguments.get("status")
                else None
            ),
            priority=(
                TicketPriority(arguments["priority"])
                if arguments.get("priority")
                else None
            ),
            assignee_id=arguments.get("assignee_id"),
            author_id=arguments.get("author_id"),
            search=arguments.get("search"),
        )

        return {
            "tickets": [
                {
                    "id": ticket.id,
                    "title": ticket.title,
                    "description": ticket.description,
                    "status": ticket.status.value,
                    "priority": ticket.priority.value,
                    "author_id": ticket.author_id,
                    "assignee_id": ticket.assignee_id,
                    "created_at": ticket.created_at.isoformat(),
                    "updated_at": (
                        ticket.updated_at.isoformat()
                        if ticket.updated_at
                        else None
                    ),
                }
                for ticket in tickets
            ]
        }

    async def _create_ticket(
            self,
            user_id: int,
            arguments: dict[str, Any],
    ) -> dict[str, Any]:
        ticket = await self.create_ticket_use_case.execute(
            CreateTicketInput(
                title=arguments["title"],
                description=arguments["description"],
                priority=TicketPriority(arguments["priority"]),
                assignee_id=arguments.get("assignee_id"),
                author_id=user_id,
            )
        )

        return {
            "ticket": {
                "id": ticket.id,
                "title": ticket.title,
                "status": ticket.status.value,
                "priority": ticket.priority.value,
            }
        }

    async def _update_ticket_status(
            self,
            user_id: int,
            arguments: dict[str, Any],
    ) -> dict[str, Any]:
        await self.update_ticket_status_use_case.execute(
            ticket_id=int(arguments["ticket_id"]),
            new_status=TicketStatus(arguments["status"]),
            actor_id=user_id,
        )

        return {
            "ticket_id": int(arguments["ticket_id"]),
            "status": arguments["status"],
        }

    async def _reassign_ticket(
            self,
            user_id: int,
            arguments: dict[str, Any],
    ) -> dict[str, Any]:
        await self.reassign_ticket_use_case.execute(
            ticket_id=int(arguments["ticket_id"]),
            assignee_id=int(arguments["assignee_id"]),
            actor_id=user_id,
        )

        return {
            "ticket_id": int(arguments["ticket_id"]),
            "assignee_id": int(arguments["assignee_id"]),
        }

    async def _add_comment(
            self,
            user_id: int,
            arguments: dict[str, Any],
    ) -> dict[str, Any]:
        comment = await self.add_ticket_comment_use_case.execute(
            CreateCommentInput(
                ticket_id=int(arguments["ticket_id"]),
                author_id=user_id,
                body=arguments["body"],
            )
        )

        return {
            "comment": {
                "id": comment.id,
                "ticket_id": comment.ticket_id,
                "body": comment.body,
            }
        }