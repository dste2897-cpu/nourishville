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


def pretend_web(url, agent):
    """The two food databases, for barcodes used in tests."""
    off = "openfoodfacts" in url
    n = dict(k=(379, 366), p=(4.5, 4.2), c=(88, 87), f=(.8, .8))
    if "0016000275287" in url:
        if off:
            return 200, {"status": 1, "product": {"product_name": "Oat <b>Rings</b>", "brands": "Testy", "product_type": "food", "categories_tags": ["en:breakfast-cereals"], "serving_size": "1 g", "serving_quantity": 1, "allergens_tags": ["en:milk"],
                                                  "nutriments": {"energy-kcal_100g": 379, "proteins_100g": 4.5, "carbohydrates_100g": 88, "fat_100g": .8, "energy-kcal_serving": 3.8}}}, ""
        return 200, {"foods": [{"gtinUpc": "00016000275287", "description": "OAT RINGS", "brandName": "TESTY", "servingSize": 37, "servingSizeUnit": "g", "householdServingFullText": "1 cup", "publishedDate": "2025-01-01",
                                "foodNutrients": [{"nutrientId": i, "value": v} for i, v in ((1008, 366), (1003, 4.2), (1005, 87), (1004, .8))]}]}, ""
    if "3600550964707" in url and off:
        return 302, None, "https://world.openbeautyfacts.org/x"
    return (404, {"status": 0}, "") if off else (200, {"foods": []}, "")


nourish.scan_food.fetch = pretend_web
nourish._api = NS(beta=NS(messages=NS(create=create)))
uvicorn.run(nourish.app, host="127.0.0.1", port=int(sys.argv[1]), log_level="warning")
