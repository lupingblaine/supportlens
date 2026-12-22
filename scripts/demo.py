"""Run from the repository root with python -m scripts.demo after ingestion."""
from pathlib import Path

from streamlit.testing.v1 import AppTest


def main():
    path = Path(__file__).resolve().parents[1] / "app.py"
    app = AppTest.from_file(str(path), default_timeout=90).run()
    assert not app.exception, app.exception
    cases = [
        ("Which outbound firewall ports are required for cloud connectivity?", False),
        ("How do I bake banana bread?", True),
    ]
    for question, should_refuse in cases:
        app.chat_input[0].set_value(question).run()
        assert not app.exception, app.exception
        result = app.session_state["turns"][-1][1]
        print(question, result.text, f"{result.model} · {result.latency_ms} ms", sep="\n")
        for hit in result.hits:
            print(f"  {hit.citation} cosine={hit.similarity:.3f} hybrid={hit.score:.3f}")
        assert result.refused == should_refuse
        if not should_refuse:
            assert "TCP 443" in result.text and "§Resolution]" in result.text
    next(b for b in app.button if b.label == "Run evaluation").click().run()
    assert not app.exception and len(app.metric) == 4
    for metric in app.metric:
        print(metric.label, metric.value)


if __name__ == "__main__":
    main()
