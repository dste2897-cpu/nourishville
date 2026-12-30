"""Builds page.html from page.src.html with NourishVille's own pictures. Run: python3 build.py"""
import base64,io,json
from PIL import Image
def u(n,h):
    a=Image.open(f'../../app/art/{n}.webp').convert('RGBA');a.thumbnail((h*2,h));b=io.BytesIO();a.save(b,'WEBP',quality=86);return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
A={k:u(n,h) for k,n,h in [('wave','b_waving',420),('happy','b_happy',260),('excited','b_excited',260),('eat','b_eating',260),('party','b_party',260),('house','house',284),('flame','flame',130),('gym','w_gym',130),('sprout','b_garden',240),('egg','c_friedegg',110),('toast','c_bread',110),('fruit','c_apple',110),('chicken','c_chickenleg',110),('rice','c_rice',110),('salad','c_salad',110)]}
s=open('page.src.html').read().replace('{{ART}}',json.dumps(A)).replace('{{sprout}}',A['sprout']).replace('{{house}}',A['house']).replace('{{bowl}}',u('chest',210))
open('page.html','w').write(s);print(len(s)//1024,'KB')
