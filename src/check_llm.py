"""Quick check that the configured server can do what the agent needs."""
import sys

import llm_config


def main():
    print(f"Server: {llm_config.BASE_URL}")
    print(f"Models: {llm_config.AVAILABLE_MODELS}")
    client = llm_config.create_client()
    ok = True
    for model in llm_config.AVAILABLE_MODELS:
        try:
            response = llm_config.create_completion(
                client, model=model, response_format={"type": "json_object"},
                messages=[{"role": "user", "content": 'Reply with the JSON {"answer": 4}.'}],
            )
            result = llm_config.parse_json(response.choices[0].message.content)
            json_ok = "JSONDecodeError" not in result
            print(f"[{'ok' if json_ok else 'FAIL'}] {model}: JSON reply {result}")
            ok &= json_ok
        except Exception as e:
            print(f"[FAIL] {model}: {e!r}")
            ok = False

    tool = {"type": "function", "function": {
        "name": "report", "description": "Report a message.",
        "parameters": {"type": "object", "properties": {"text": {"type": "string"}},
                       "required": ["text"]}}}
    try:
        response = llm_config.create_completion(
            client, model=llm_config.AGENT_MODEL, tools=[tool],
            messages=[{"role": "user", "content": "Call the report tool with the text 'hello'."}],
        )
        calls = response.choices[0].message.tool_calls
        print(f"[{'ok' if calls else 'FAIL'}] {llm_config.AGENT_MODEL}: tool calling")
        ok &= bool(calls)
    except Exception as e:
        print(f"[FAIL] tool calling: {e!r}")
        ok = False
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
