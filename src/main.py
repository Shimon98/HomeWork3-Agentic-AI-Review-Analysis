import asyncio
from src.agents import run_agent_system
from src.guardrails import check_input_guardrails, validate_final_answer, validate_router_output
from src.history import add_message, get_llm_context, load_history, reset_history, save_history

async def main() -> None:
    history = load_history()
    print("AI Agents CLI is ready.")
    print("Homework 3 mode: Review Summarizer & Insight Extraction is enabled.")
    print("Type /exit to quit or /reset to clear memory.")
    while True:
        user_input = input("\nYou: ").strip()
        if user_input == "/exit":
            print("Goodbye."); break
        if user_input == "/reset":
            history = reset_history(); print("Memory was reset."); continue
        input_guardrail = check_input_guardrails(user_input)
        if not input_guardrail.is_allowed:
            print(input_guardrail.reason); continue
        history_context = get_llm_context(history)
        router_output, final_answer = await run_agent_system(user_input, history_context)
        router_guardrail = validate_router_output(router_output)
        if not router_guardrail.is_allowed: assistant_message = router_guardrail.reason
        else:
            output_guardrail = validate_final_answer(final_answer)
            assistant_message = output_guardrail.reason if not output_guardrail.is_allowed else final_answer
        print("Assistant:", assistant_message)
        add_message(history, "user", user_input)
        add_message(history, "debug", "Router output: " + str(router_output))
        add_message(history, "assistant", assistant_message)
        save_history(history)

if __name__ == "__main__":
    asyncio.run(main())
