"""Cut the artwork out of the concept screens into app/art. Boxes are left, top, right, bottom in each screen's own pixels."""
from PIL import Image
from pathlib import Path
H=Path(__file__).parent;O=H.parent/'app'/'art'
C={}
def c(n,**k):
    for a,b in k.items():C[a]=(n,b)
def row(n,names,xs,y0,y1):
    for a,(x0,x1) in zip(names.split(),xs):C[a]=(n,(x0,y0,x1,y1))
c(2,hero_kitchen=(102,262,592,546),leaf=(119,22,142,50),flame=(299,24,319,50),coin=(521,21,550,50),veg=(346,103,375,132),fruit=(432,103,460,132),protein=(522,103,550,132),water=(615,103,639,132),
  i_goals=(40,226,80,268),i_recipes=(40,315,84,362),i_camera=(40,410,84,452),n_world=(68,1026,102,1060),n_people=(205,1027,242,1059),n_shop=(486,1027,512,1059),n_town=(345,1027,379,1059),bell=(664,22,693,50),
  club1=(415,799,447,832),club2=(415,841,447,873),club3=(415,883,447,914))
row(2,'th_kitchen th_market th_grill th_smoothie th_greenhouse',[(44,157),(173,285),(301,413),(428,540),(556,668)],564,656)
row(2,'p1 p2 p3 p4',[(37,112),(124,196),(206,282),(290,364)],820,920)
c(3,bowl=(112,176,586,530))
c(6,hero_greenhouse=(478,362,712,540),hero_market=(45,628,262,768),hero_grill=(492,585,695,732),grain=(449,158,475,188),fat=(548,157,575,188))
c(7,boy=(28,84,186,232),cook=(564,136,653,224),house=(500,408,702,550))
B=[(52,121),(160,229),(268,337),(376,445),(484,553),(593,662)]
row(9,'b_veg b_water b_protein b_breakfast b_start b_choice',B,386,470);row(9,'b_fruit b_plate b_prep _ b_grain b_garden',B,570,654);row(9,'b_30 b_variety _ _ b_fat b_town',B,790,851)
row(10,'r_grower r_chef r_hydrate r_colour r_early r_strong',[(44,126),(155,237),(266,348),(377,459),(488,571),(600,682)],343,443)
R5=[(55,138),(186,269),(318,401),(450,533),(583,666)]
row(10,'r_explore _ r_veggie r_nuts r_mindful',R5,584,667);row(10,'r_weekend r_balance r_gut r_omega r_legend',R5,771,853)
c(11,mindful=(245,170,480,345))
c(12,chest=(35,90,215,245),w_coins=(50,525,130,578),w_arch=(168,528,262,620),w_smoothie=(305,528,385,628),w_bunny=(435,530,525,626),w_well=(565,528,678,626),w_house=(262,790,432,912),w_dragon=(475,788,660,925))
c(13,pet_broccy=(85,285,215,397),pet_aqua=(293,282,425,397),pet_proteo=(503,285,640,397),pet_sunny=(78,508,215,614),pet_nutrina=(292,505,432,614),pet_fiberon=(497,508,648,614),pet_glowbi=(68,722,228,832),pet_zenza=(283,728,442,830),pet_vitalis=(498,722,652,832))
c(14,habitat=(178,192,638,576),a_feed=(80,742,168,812),a_hydrate=(236,742,326,812),a_play=(397,742,487,812),a_praise=(552,742,642,812))
row(15,'m_oat',[(62,203)],268,385);c(15,m_bowl=(62,413,203,533),m_apple=(62,558,203,655),m_jollof=(62,682,203,792),m_toast=(62,843,203,950))
c(16,kitchen=(268,140,642,414),f_oat=(40,574,188,660),f_chicken=(214,574,364,660),f_lentil=(390,574,540,660),f_smoothie=(566,574,717,660),avocado=(217,856,284,936))
P=[(40,162),(180,302),(318,440),(460,582),(600,722)]
row(17,'g_oats g_rice g_quinoa g_pasta g_chia',P,406,484);row(17,'g_chicken g_salmon g_eggs g_beans g_tofu',P,592,664);row(17,'g_broccoli g_carrots g_spinach g_tomatoes g_blueberries',P,781,841)
c(18,pan_now=(116,400,224,482),pan_next=(332,400,440,482))
c(19,f_scramble=(22,358,347,480),f_teriyaki=(369,358,692,480),f_curry=(22,680,347,797),f_salad=(369,680,692,797),wink=(62,82,206,206))
c(20,scramble=(20,98,372,284))
for i,n in enumerate('tofu oil onion pepper spinach yeast turmeric salt'.split()):C['x_'+n]=(20,(37,519+i*40,74,555+i*40))
c(21,s1=(64,464,234,564),s2=(64,578,234,678),s3=(64,697,234,795),s4=(64,822,234,936))
c(22,planner=(415,612,494,692));c(23,chef=(60,76,152,172))
c(24,sprout=(40,170,246,384),dish=(256,222,722,438),pets=(64,688,222,790),star=(82,538,176,632),townlet=(45,894,236,1000))
c(25,town=(0,64,768,860),seedling=(33,872,132,950),flower=(632,872,702,938))
c(26,keeper=(432,98,560,246))
S=[(218,378),(390,551),(563,725)]
row(26,'s_greenhouse s_kitchen s_blender',S,330,412);row(26,'s_fountain s_bed s_lantern',S,550,634);row(26,'s_outfit s_shield s_farm',S,771,851)
if __name__=='__main__':
    im={}
    for a,(n,b) in C.items():
        if a=='_':continue
        s=im.setdefault(n,Image.open(H/f'{n}.jpg').convert('RGB')).crop(b)
        if a[:2] in('b_','r_') and b[1]<700:  # the green tick on badges you earned
            s.paste((22,25,22),(s.width-14,0,s.width,16))
        k=2 if s.width<260 else 1.5 if s.width<500 else 1
        s=s.resize((round(s.width*k),round(s.height*k)),Image.LANCZOS)
        s.save(O/f'{a}.webp',quality=84,method=5)
    print(len(list(O.glob('*.webp'))),'pieces',sum(f.stat().st_size for f in O.glob('*.webp'))//1024,'KB')
