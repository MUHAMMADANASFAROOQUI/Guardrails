import rich
import asyncio
from connection import config
from pydantic import BaseModel
from agents import Agent,input_guardrail,Runner,GuardrailFunctionOutput,trace,InputGuardrailTripwireTriggered


class GateKeeper(BaseModel):
    reasoning: str
    arestudentsarefromotherschool:bool
gateKeeper_agent = Agent(
    name="GateKeeper Agent",
    instructions="""
    You are a Gate Keeper agent. Detect if students are from other school.
    Return 'arestudentsarefromotherschool: true' if they are trying to enter in school, otherwise false.
    """,
    output_type=GateKeeper
)

@input_guardrail
async def gatekeeper_guardrail(ctx, agent: Agent, input: str | list):
    result = await Runner.run(gateKeeper_agent, input, run_config=config, context=ctx)

    rich.print(result.final_output)

    return GuardrailFunctionOutput(
        output_info=result.final_output,
        tripwire_triggered=result.final_output.arestudentsarefromotherschool
    )

children_agent = Agent(
    name="Children Agent",
    instructions="You are a children agent.",
    input_guardrails=[gatekeeper_guardrail]
)

async def main():
    with trace("Children Guardrail"):
        try:
            result = await Runner.run(children_agent, "Students are from other schools", run_config=config)
            rich.print(result)
            rich.print("[green]Guardrail did not trip.[/green]")
        except InputGuardrailTripwireTriggered:
            rich.print("[red]Guardrail tripped:  Your are not allowed to enter in school.[/red]")


if __name__ == "__main__":
    asyncio.run(main())