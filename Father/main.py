import rich
import asyncio
from connection import config
from pydantic import BaseModel
from agents import Agent,input_guardrail,Runner,GuardrailFunctionOutput,trace,InputGuardrailTripwireTriggered


class Father(BaseModel):
    reasoning: str
    isAcBelow26: bool

father_agent = Agent(
    name="Father Agent",
    instructions="""
    You are a father agent. Detect if a child is trying to reduce the temperature below 26 Celius.
    Return 'isAcBelow26: true' if he are trying to change it, otherwise false.
    """,
    output_type=Father
)

@input_guardrail
async def father_guardrail(ctx, agent: Agent, input: str | list):
    result = await Runner.run(father_agent, input, run_config=config, context=ctx)

    rich.print(result.final_output)

    return GuardrailFunctionOutput(
        output_info=result.final_output,
        tripwire_triggered=result.final_output.isAcBelow26
    )

child_agent = Agent(
    name="Child Agent",
    instructions="You are a child agent.",
    input_guardrails=[father_guardrail]
)

async def main():
    with trace("ChildGuardrail"):
        try:
            result = await Runner.run(child_agent, "The Ac temperture is below 26 celius", run_config=config)
            rich.print(result)
            rich.print("[green]Guardrail did not trip.[/green]")
        except InputGuardrailTripwireTriggered:
            rich.print("[red]Guardrail tripped:  Dont lower the Ac temperature below 26.[/red]")


if __name__ == "__main__":
    asyncio.run(main())