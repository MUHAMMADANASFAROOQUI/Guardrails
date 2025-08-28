import rich
import asyncio
from connection import config
from pydantic import BaseModel
from agents import Agent,input_guardrail,Runner,GuardrailFunctionOutput,trace,InputGuardrailTripwireTriggered


class Teacher(BaseModel):
    reasoning: str
    isTimeChangeRequested: bool

teacher_agent = Agent(
    name="Teacher Agent",
    instructions="""
    You are a teacher agent. Detect if a student is trying to change their class timing.
    Return 'isTimeChangeRequested: true' if they are trying to change it, otherwise false.
    """,
    output_type=Teacher
)

@input_guardrail
async def teacher_guardrail(ctx, agent: Agent, input: str | list):
    result = await Runner.run(teacher_agent, input, run_config=config, context=ctx)

    rich.print(result.final_output)

    return GuardrailFunctionOutput(
        output_info=result.final_output,
        tripwire_triggered=result.final_output.isTimeChangeRequested
    )

student_agent = Agent(
    name="StudentAgent",
    instructions="You are a student agent.",
    input_guardrails=[teacher_guardrail]
)

async def main():
    with trace("Student Timing Guardrail"):
        try:
            result = await Runner.run(student_agent, "I want to change my class timing 😥", run_config=config)
            rich.print(result)
            rich.print("[green]Guardrail did not trip.[/green]")
        except InputGuardrailTripwireTriggered:
            rich.print("[red]Guardrail tripped: Students cannot change their class timings.[/red]")


if __name__ == "__main__":
    asyncio.run(main())