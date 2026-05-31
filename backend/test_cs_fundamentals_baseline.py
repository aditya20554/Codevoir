import asyncio
import os
import random

os.environ["GROQ_API_KEY"] = ""
os.environ["GEMINI_API_KEY"] = ""
os.environ["OPENAI_API_KEY"] = ""
os.environ["ANTHROPIC_API_KEY"] = ""

from main import MessageRequest, SESSIONS, StartSessionRequest, _choose_cs_opening_focus, interview_message, start_session


def assert_true(condition, message):
    if not condition:
        raise AssertionError(message)


async def main():
    created = await start_session(
        StartSessionRequest(
            job_role="Software Engineer",
            experience_level="fresher",
            target_company="Amazon",
            round_type="cs_fundamentals",
            timer_minutes=30,
        )
    )

    session_id = created["session_id"]
    session = SESSIONS[session_id]

    assert_true(session["round_type"] == "cs_fundamentals", "CS session should use cs_fundamentals round type.")
    assert_true(session["llm_enabled"] is False, "No-key CS baseline should not enable LLM calls.")
    assert_true(session["round_config"].get("topics") or session["round_config"].get("fallback_topics"), "CS session should have topic config.")
    assert_true("scratchpad" not in created["ai_text"].lower(), "CS opening prompt should not mention scratchpad.")

    reply = await interview_message(
        MessageRequest(
            session_id=session_id,
            user_text="A database transaction is a set of operations that should be committed together. ACID helps with correctness and consistency in a backend system.",
            scratchpad={
                "mode": "sql",
                "content": "BEGIN; UPDATE accounts SET balance = balance - 100 WHERE id = 1; UPDATE accounts SET balance = balance + 100 WHERE id = 2; COMMIT;",
            },
        )
    )

    memory = session.get("cs_fundamentals", {})

    assert_true(reply["ai_text"], "CS graph should return an interviewer question.")
    assert_true(reply["phase"] == "cs_fundamentals", "CS graph should keep cs_fundamentals phase.")
    assert_true(memory.get("current_topic"), "CS graph should store current topic.")
    assert_true(memory.get("questions_asked"), "CS graph should store question history.")
    assert_true(not memory.get("scratchpad_history"), "CS fundamentals should not store scratchpad history.")
    assert_true(not session.get("scratchpad_history"), "CS fundamentals should ignore scratchpad payloads.")

    random.seed(0)
    focus = _choose_cs_opening_focus(session["round_config"], {})
    assert_true(focus["topic"] in {"Computer Networks", "DBMS", "Operating Systems"}, "CS opener should use company topic data.")
    assert_true(focus["subtopic"] != "HTTPS", "CS opener should not always use the first HTTP/HTTPS dataset item.")

    random.seed(0)
    unused_focus = _choose_cs_opening_focus(
        session["round_config"],
        {"questions_asked": [{"topic": focus["topic"], "asked_subtopic": focus["subtopic"]}]},
    )
    assert_true(unused_focus["subtopic"] != focus["subtopic"], "CS opener should avoid already-used subtopics when possible.")

    print("CS Fundamentals baseline passed")


if __name__ == "__main__":
    asyncio.run(main())
