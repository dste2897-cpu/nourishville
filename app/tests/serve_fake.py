"""Run the real server with a pretend AI, for tests/live.js. Never used online."""
import json, os, sys, tempfile
from pathlib import Path
from types import SimpleNamespace as NS
sys.path[:0] = [str(Path(__file__).parents[1]), str(Path(__file__).parents[2] / "agents")]
os.environ.update(IIY_DB=str(Path(tempfile.mkdtemp()) / "t.db"), IIY_URL=f"http://localhost:{sys.argv[1]}", ANTHROPIC_API_KEY="pretend", IIY_INVITE="maple", OWNER_EMAIL="owner@example.com")
from iiy import vault
os.environ["IIY_KEY"] = vault.new_key()
import nourish, uvicorn


class B(NS):
    def model_dump(self, **k): return dict(vars(self))


def create(**k):
    u = NS(input_tokens=1000, output_tokens=200, cache_read_input_tokens=0, cache_creation_input_tokens=0)
    if "format" in k["output_config"]:
        i = dict(n="Banana", q="1, about 118 g", g="fruit", kcal=105, kcal_low=90, kcal_high=120, protein=1.3, carbs=27, fat=.4, fiber=3.1, conf="high", guess=False)
        return NS(stop_reason="end_turn", content=[B(type="text", text=json.dumps(dict(is_food=True, name="Banana", items=[i], unsure="")))], usage=u)
    last = k["messages"][-1]["content"]
    if isinstance(last, str):
        return NS(stop_reason="tool_use", content=[B(type="tool_use", id="t1", name="log_workout", input={"type": "Walk", "minutes": 25, "days_ago": 0})], usage=u)
    return NS(stop_reason="end_turn", content=[B(type="text", text="Logged it: " + last[0]["content"])], usage=u)


nourish._api = NS(beta=NS(messages=NS(create=create)))
uvicorn.run(nourish.app, host="127.0.0.1", port=int(sys.argv[1]), log_level="warning")
