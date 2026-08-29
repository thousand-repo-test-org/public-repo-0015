"""Example: order lifecycle built on the state machine."""

from .machine import StateMachine, Transition


def new_order_machine() -> StateMachine:
    return StateMachine(
        initial="draft",
        transitions=[
            Transition("submit", "draft", "pending",
                       guard=lambda ctx: bool(ctx.get("items"))),
            Transition("pay", "pending", "paid",
                       guard=lambda ctx: ctx.get("amount", 0) > 0),
            Transition("ship", "paid", "shipped"),
            Transition("deliver", "shipped", "delivered"),
            Transition("cancel", "draft", "cancelled"),
            Transition("cancel", "pending", "cancelled"),
            Transition("cancel", "paid", "refunding"),
            Transition("refund_complete", "refunding", "cancelled"),
        ],
    )


def is_terminal(machine: StateMachine) -> bool:
    return machine.state in ("delivered", "cancelled")
