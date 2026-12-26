"""Copy the food pictures we use out of Microsoft's Fluent Emoji 3D set (MIT licence, see foods/LICENSE-fluent.txt).
python3 -I cut_pics.py FOLDER   FOLDER is the assets folder of the npm package @lobehub/fluent-emoji-3d"""
import sys
from pathlib import Path
from PIL import Image
P = """hotdog 1f32d;taco 1f32e;burrito 1f32f;chili 1f336-fe0f;corn 1f33d;tomato 1f345;eggplant 1f346;grapes 1f347;melon 1f348;watermelon 1f349;orange 1f34a;lemon 1f34b;banana 1f34c;pineapple 1f34d;apple 1f34e;pear 1f350;peach 1f351;cherries 1f352;strawberry 1f353;burger 1f354;pizza 1f355;chickenleg 1f357;rice 1f35a;curry 1f35b;ramen 1f35c;spaghetti 1f35d;bread 1f35e;fries 1f35f;sweetpotato 1f360;sushi 1f363;friedshrimp 1f364;icecream 1f368;doughnut 1f369;cookie 1f36a;chocolate 1f36b;candy 1f36c;honey 1f36f;cake 1f370;stew 1f372;friedegg 1f373;tea 1f375;wine 1f377;beer 1f37a;popcorn 1f37f;croissant 1f950;avocado 1f951;cucumber 1f952;bacon 1f953;potato 1f954;carrot 1f955;baguette 1f956;salad 1f957;paella 1f958;pita 1f959;egg 1f95a;milk 1f95b;peanuts 1f95c;kiwi 1f95d;pancakes 1f95e;dumpling 1f95f;takeout 1f961;cola 1f964;coconut 1f965;broccoli 1f966;pie 1f967;pretzel 1f968;steak 1f969;sandwich 1f96a;lettuce 1f96c;mango 1f96d;bagel 1f96f;crab 1f980;shrimp 1f990;squid 1f991;lobster 1f99e;oyster 1f9aa;cheese 1f9c0;cupcake 1f9c1;salt 1f9c2;juice 1f9c3;garlic 1f9c4;onion 1f9c5;falafel 1f9c6;waffle 1f9c7;butter 1f9c8;ice 1f9ca;boba 1f9cb;blueberries 1fad0;pepper 1fad1;olive 1fad2;flatbread 1fad3;tamale 1fad4;kidneybeans 1fad8;ginger 1fada;peas 1fadb;coffee 2615;herb 1f33f"""
src, out = Path(sys.argv[1]), Path(__file__).parents[1] / "art"
for x in P.split(";"):
    n, c = x.split(); im = Image.open(src / f"{c}.webp").convert("RGBA"); im = im.crop(im.getbbox()); im.thumbnail((116, 116), Image.LANCZOS)
    o = Image.new("RGBA", (120, 120)); o.alpha_composite(im, ((120 - im.width) // 2, (120 - im.height) // 2)); o.save(out / f"c_{n}.webp", quality=84, method=6)
print(len(P.split(";")), "pictures")
