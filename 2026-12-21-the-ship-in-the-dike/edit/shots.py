# -*- coding: utf-8 -*-
"""Shotlijst 'The Ship in the Dike' — getimed op audio/words_master.json.

Elke shot: dict met 'at' (cue), 'L' (layout) en parameters.
Cue-notatie:  int i      -> begin van zin i (edit/sentences.json)
              (i, k)     -> begin van woord k (0-based) in zin i
              float      -> absolute VO-seconde
Een shot loopt tot de volgende shot begint. Filmtijd = VO-tijd + OFF.
'src' = bronnummer(s) uit research/Bronblad.md, 'typ' = A/B/C (CLAUDE.md §2).
"""

IMG = {  # alias -> bestand in media/raw
 'ship': 'na_spaarnestad_1953-02_nieuwerkerk_twee-gebroeders-in-dijk_14770.jpg',
 'aerial': 'na_rvd_1931_luchtfoto_ouderkerk-ver-hitland_hollandse-ijssel_129-0644.jpg',
 'eve1': 'na_anefo_1983-10-12_nieuwerkerk_evegroen_monument_932-7296.jpg',
 'eve2': 'na_anefo_1983-10-12_nieuwerkerk_evegroen_monument_932-7297.jpg',
 'oud_breach': 'na_anefo_1953-02-01_ouderkerk_dijkdoorbraak_905-5120.jpg',
 'oud_ijssel': 'na_anefo_1953-02-01_ouderkerk-gouda_ijssel_905-5119.jpg',
 'oud_work1': 'na_anefo_1953-02-01_ouderkerk_dijkwerk1_905-5123.jpg',
 'oud_work2': 'na_anefo_1953-02-01_ouderkerk_dijkwerk2_905-5124.jpg',
 'oud_bags': 'na_anefo_1953-02-01_ouderkerk_zandzakken_905-5125.jpg',
 'oud_cows': 'na_anefo_1953-02-01_ouderkerk_koeien_905-5126.jpg',
 'gouderak': 'na_elsevier_1953-02-01_gouda-gouderak_dijkherstel_059-1136.jpg',
 'krimpen53': 'na_anefo_1953-02-01_krimpen-ijssel_905-5118.jpg',
 'krimpen_dikes': 'na_elsevier_1953-02_krimpen-ijssel_dijken_059-1126.jpg',
 'soldiers': 'na_anefo_1953-02-02_militairen-dempen-gat-zandzakken_905-5145.jpg',
 'schouwen_air': 'na_rvd_1953-02-05_schouwen_luchtopname-dorp-molen_124-0012.jpg',
 'gravendeel': 'na_elsevier_1953-02-04_s-gravendeel_overzicht-onder-water_059-1069.jpg',
 'stavenisse': 'na_rvd_1953-02-17_stavenisse_terugkeer-bootjes_123-1338.jpg',
 'guardship': 'na_anefo_1953-02-05_schip-als-wachter-voor-doorbraak_905-5272.jpg',
 'rilland1': 'na_anefo_1953-04-21_rilland-bath_schip-laten-zinken1_905-6747.jpg',
 'rilland2': 'na_anefo_1953-04-21_rilland-bath_schip-laten-zinken2_905-6748.jpg',
 'rilland_in': 'na_elsevier_1953-04-21_rilland-bath_invaren-schip_059-1103.jpg',
 'pontoon': 'na_anefo_1952-03-11_nieuwerkerk_pontonbrug-hollandse-ijssel_1.jpg',
 'pontoon2': 'na_anefo_1952-03-11_nieuwerkerk_pontonbrug-hollandse-ijssel_2.jpg',
 'ouderkerk29': 'na_elsevier_1929_ouderkerk-ijssel_dorpsgezicht_favier.jpg',
 'tholen': 'na_elsevier_1953-02-08_tholen_franse-soldaten-zandzakken_059-1138.jpg',
 'denbommel': 'na_anefo_1953-02-10_den-bommel_dijkdoorbraak.jpg',
 'spaarndam1': 'na_anefo_1950-07-06_spaarndam_kinderstandbeeld-hans-brinker_1.jpg',
 'spaarndam2': 'na_anefo_1950-06-07_spaarndam_onthulling-hans-brinker-monument_margriet.jpg',
 'haringvliet': 'na_anefo_1961-05-09_haringvliet_deltawerken-overzicht.jpg',
 'oosterschelde': 'na_anefo_1986-09-08_oosterscheldekering_bijna-gereed-overzicht.jpg',
 'hb_leak': 'ia_1896_dodge-doggett_hans-brinker_p152_leak-in-the-dike.jpg',
 'hb_ill': 'ia_1896_dodge-doggett_hans-brinker_p152_leak-in-the-dike.jpg',  # uitsnede illustratie, zie CROP
 'hb_p151': 'ia_1896_dodge_hans-brinker_p151_hero-of-haarlem-text.jpg',
 'hb_p153': 'ia_1896_dodge_hans-brinker_p153_hero-of-haarlem-text.jpg',
 'hb_cover': 'ia_1896_dodge_hans-brinker_cover.jpg',
 'rm_tower': 'rijksmuseum_1953_dorp-ondergelopen-vanaf-kerktoren_NG-2009-26.jpg',
 'rm_breach': 'rijksmuseum_1953_dijkdoorbraak-zierikzee_NG-2009-30.jpg',
}

CROP = {'hb_ill': (0.085, 0.228, 0.905, 0.745)}  # l,t,r,b fracties

# Polygoon-fragmenten (CC BY-SA 4.0): alias -> (bestand, bron-in s, bron-uit s)
CLIP = {
 'sch_over':  ('ob_polygoon_1953_strijd-tegen-water-schouwen-duiveland_ob651920.mp4', 24.0, 31.5),
 'sch_waves': ('ob_polygoon_1953_strijd-tegen-water-schouwen-duiveland_ob651920.mp4', 48.0, 60.0),
 'sch_gap':   ('ob_polygoon_1953_strijd-tegen-water-schouwen-duiveland_ob651920.mp4', 87.5, 99.0),
 'sch_men':   ('ob_polygoon_1953_strijd-tegen-water-schouwen-duiveland_ob651920.mp4', 31.5, 35.5),
 'zb_air':    ('ob_polygoon_1953_laatste-stroomgat-zuid-beveland-gesloten_ob652021.mp4', 7.5, 16.0),
 'ijk_map':   ('ob_polygoon_1957_bouw-stormvloedkering-hollandse-ijssel_ob663600.mp4', 1.1, 7.5),
 'ijk_gate':  ('ob_polygoon_1957_bouw-stormvloedkering-hollandse-ijssel_ob663600.mp4', 55.0, 66.0),
 'ijk_tow':   ('ob_polygoon_1957_bouw-stormvloedkering-hollandse-ijssel_ob663600.mp4', 8.0, 22.0),
 'ijk_final': ('ob_polygoon_1957_bouw-stormvloedkering-hollandse-ijssel_ob663600.mp4', 110.0, 115.4),
}
# gegenereerde reconstructievideo's (Higgsfield seedance_2_6, 720p → 1080p lanczos). Vertraging = shotlengte / 5 s.
RECON_CLIP = {
 'hf_aerial': ('media/recon/hf/v1_aerial.mp4', 1.12),
 'hf_swing':  ('media/recon/hf/v2_swing.mp4', 1.0),
 'hf_night':  ('media/recon/hf/v3_night.mp4', 1.03),
}
CLIP.update({'hf_aerial': ('../recon/hf/v1_aerial.mp4', 0.0, 5.6), 'hf_swing': ('../recon/hf/v2_swing.mp4', 0.0, 5.0),
             'hf_night': ('../recon/hf/v3_night.mp4', 0.0, 5.15)})

OFF = 0.50      # stem begint 0,5 s na filmstart (projectorstart)
TAIL = 14.0     # eindscherm na laatste woord

S = [
# ---------------- HOOK 0:00–0:25 ----------------
 dict(at=0.0, L='photo', img='hb_ill', f=(30,48,1.02,1.18), cap='Illustration, 1896 edition of “Hans Brinker” (1865)', typ='C', src='37'),
 dict(at=1, L='stamp', img='hb_ill', word='FICTION', sub='The boy never existed', typ='C', src='37'),
 dict(at=2, L='photo', img='ship', f=(38,35,1.10,1.02), cap='The Twee Gebroeders in the dike · Nieuwerkerk aan den IJssel · February 1953', typ='A', fx='projector', src='10,19'),
 dict(at=3, L='recon', img='recon_ship', clip='hf_aerial', cam=(50,50,1.0,1.0), annzoom=(49.4,47,1.24), ann=[dict(type='dim',x1=353,x2=1598,y=309,label='TWEE GEBROEDERS',ty=-184,big='≈ 18 m',by=-66,at=(3,4)), dict(type='dim',x1=449,x2=1489,y=712,label='THE BREACH',ty=80,big='≈ 15 m',by=170,rust=True,at=(3,11))], typ='C', src='9,10'),
 dict(at=4, L='recon', img='recon_land', cam=(50,50,1.0,1.045), ann=[dict(type='path',d='M105 440H330M215 440V815',at=0.25), dict(type='text',x=347,y=923,label='RIVER LEVEL',at=0.25), dict(type='path',d='M710 296Q780 305 946 494T1324 678',head='M1289 650L1326 678L1285 699',rust=True,at=(4,3)), dict(type='text',x=1380,y=824,label='THE POLDER',big='Below the river',by=113,at=(4,5))], foot='ILLUSTRATION · NOT TO SCALE', typ='C', src='31'),
 dict(at=5, L='film', clip='sch_over', cap='Polygoon newsreel, 1953 · Schouwen-Duiveland, not Nieuwerkerk', typ='B'),
 dict(at=6, L='title', img='ship', f=(35,35,1.0,1.06), lines=['THE SHIP', 'IN THE DIKE'], kicker='Nieuwerkerk aan den IJssel · 1 February 1953', typ='A'),
# ---------------- CONTEXT 0:25–0:52 ----------------
 dict(at=7, L='film', clip='sch_waves', cap='Polygoon newsreel, 1953 · Schouwen-Duiveland', typ='B', fx='leak', src='4'),
 dict(at=8, L='relief', map='nl', **{'from':(0.5,0.5,0.47)}, to=(0.30,0.74,1.15), pins=[['Zierikzee','r',(8,4)],['Rotterdam','r',(8,9)]], head='The night of 31 January 1953', typ='C', src='1,2'),
 dict(at=9, L='number', img='gravendeel', num='1,836', label='people died in the Netherlands', sub='’s-Gravendeel under water · 4 February 1953', typ='B', src='1'),
 dict(at=10, L='photo', img='schouwen_air', f=(50,50,1.02,1.08), cap='Schouwen, Zeeland · 5 February 1953', typ='B', src='2'),
 dict(at=11, L='relief', map='region', **{'from':(0.42,0.55,0.95)}, to=(0.48,0.48,1.25), pins=[['Rotterdam','l',(11,3)],['Nieuwerkerk aan den IJssel','r',(11,5)]], head='Just east of Rotterdam', ease='power2.inOut', typ='C', src='6'),
 dict(at=12, L='film', clip='ijk_map', cap='Polygoon map, 1957', typ='B', src='3'),
 dict(at=(12,5), L='aerial', img='aerial', labels=[['NIEUWERKERK SIDE',24,30],['OUDERKERK',86,48]], cap='KLM aerial photograph, 1931 · Hollandse IJssel', typ='B', src='3'),
 dict(at=13, L='photo', img='krimpen53', f=(50,50,1.03,1.10), cap='Krimpen aan den IJssel · 1 February 1953', typ='B', src='5'),
 dict(at=14, L='recon', img='recon_land', cam=(14,42,1.38,1.48), ann=[dict(type='hline',x1=200,x2=760,y=505,label='PREVIOUS HIGH TIDE',dashed=True,at=(14,5)), dict(type='hline',x1=200,x2=760,y=575,label='9 PM · LOW TIDE',rust=True,to=420,dur=2.4,at=(14,9))], foot='ILLUSTRATION · LEVELS ARE ILLUSTRATIVE', typ='C', src='5'),
 dict(at=15, L='doc', date='GROENENDIJK · 1952–53', head='A weak stretch', items=[('No paved surface',(15,3)),('Crest settled below the agreed height',16),('1952: request to pave it turned down',17)], foot='EDITORIAL SUMMARY · BASED ON SCHIELAND 1993 AND RIJKSWATERSTAAT 1961', typ='C', src='6,7'),
 dict(at=18, L='recon', img='recon_ship', clip='hf_night', cam=(50,50,1.0,1.04), ann=[], typ='C', src='5,6'),
 dict(at=19, L='photo', img='oud_work1', f=(55,55,1.02,1.12), cap='The IJssel dike at Ouderkerk · 1 February 1953', typ='B', src='5'),
 dict(at=20, L='name', img='aerial', f=(26,28,1.25,1.32), name='JAAP VOGELAAR', role='Mayor of Nieuwerkerk aan den IJssel', note='No photograph cleared for use', typ='C', src='13'),
 dict(at=21, L='photo', img='oud_bags', f=(50,45,1.02,1.10), cap='Sandbags on the IJssel dike · 1 February 1953', typ='B', src='13'),
 dict(at=22, L='photo', img='soldiers', f=(50,50,1.04,1.10), cap='Soldiers with sandbags · February 1953', typ='B', src='13'),
 dict(at=23, L='relief', map='region', **{'from':(0.60,0.40,1.05)}, to=(0.52,0.36,1.3), pins=[['Nieuwerkerk aan den IJssel','r',0.4],['Rotterdam','l',(24,16)],['Gouda','r',(24,17)]], reveal=(24,4), ann=[dict(type='text',x=1085,y=130,label='ZUIDPLASPOLDER',big='down to −6.7 m',by=100,rust=True,at=(24,7))], head='Behind the dike', typ='C', src='31'),
 dict(at=25, L='relief', map='nl', **{'from':(0.40,0.60,1.7)}, to=(0.36,0.47,1.25), below=True, pins=[['Rotterdam','l',0.5],['The Hague','l',0.7],['Amsterdam','r',0.9]], big='≈ 3,000,000', bigsub='people living behind it · February 1953 newspaper estimate', bigat=(25,12), typ='C', src='30'),
 dict(at=26, L='photo', img='guardship', f=(70,55,1.02,1.10), cap='A ship on the flooded delta · 5 February 1953 · not the Twee Gebroeders', typ='B'),
# ---------------- THE SKIPPER 1:57– ----------------
 dict(at=27, L='name', img='eve1', f=(65,30,1.05,1.22), name='ARIE EVEGROEN', role='Skipper · 47 years old in 1953', note='Photographed in 1983', typ='A', src='11'),
 dict(at=28, L='photo', img='ouderkerk29', f=(50,50,1.02,1.08), cap='Ouderkerk aan den IJssel, seen from the river · 1929', typ='B', src='10,12'),
 dict(at=29, L='doc', date='BUILT 1903', head='Twee Gebroeders', items=[('“Two Brothers” · open motor barge',29),('17.86 m long · 3.30 m wide',(30,11)),('15 horsepower engine',(30,20))], foot='EDITORIAL SUMMARY · SHIP MEASUREMENT REGISTER, 1939', typ='C', src='10'),
 dict(at=31, L='photo', img='pontoon', f=(50,55,1.02,1.08), cap='The Hollandse IJssel at Nieuwerkerk · March 1952', typ='B', src='12'),
 dict(at=32, L='clock', img='krimpen53', f=(50,50,1.10,1.18), time='22:30', date='31 JANUARY 1953', sub='Evegroen checks on his barge', typ='C', src='12'),
 dict(at=33, L='aerial', img='aerial', labels=[['NIEUWERKERK SIDE',24,30],['OUDERKERK',86,48]], arrow=True, cap='KLM aerial photograph, 1931 · labels show the two banks', typ='B', src='12'),
 dict(at=34, L='photo', img='krimpen_dikes', f=(50,50,1.02,1.10), cap='The Hollandse IJssel at Krimpen · February 1953', typ='B'),
 dict(at=35, L='clock', clip='sch_gap', time='05:30', date='1 FEBRUARY 1953', sub='The Groenendijk breaks', typ='C', src='8', fx='flash'),
 dict(at=36, L='film', clip='sch_gap', cin=4.0, cap='Polygoon newsreel, 1953 · Schouwen-Duiveland', typ='B', src='8'),
 dict(at=37, L='quote', img='oud_breach', text='Did we really dare walk here?', who='H. Kleijbeuker · assistant engine operator, pumping station', tag='RECALLED LATER · TRANSLATED', typ='B', src='8'),
 dict(at=38, L='photo', img='gouderak', f=(50,50,1.03,1.10), cap='Volunteers in a dike gap near Gouderak · 1 February 1953', typ='B', src='19'),
 dict(at=40, L='film', clip='sch_men', cap='Polygoon newsreel, 1953 · Schouwen-Duiveland', typ='B', src='19'),
 dict(at=41, L='name', img='oud_work2', f=(50,50,1.15,1.22), name='LEEN BOER', role='Local sand dealer · former owner of the barge', typ='C', src='14'),
 dict(at=(42,6), L='title', img='ship', f=(30,30,1.3,1.38), lines=['“SAIL THE BOATS', 'INTO THE HOLE”'], kicker='Leen Boer’s idea · as later recalled', typ='A', src='14'),
 dict(at=43, L='title', lines=['IN THE NAME', 'OF THE QUEEN'], kicker='The barge is requisitioned · Evegroen’s account', typ='C', src='15'),
 dict(at=45, L='split', a=('1953','“Evegroen was immediately willing.”','Het Vrije Volk · 26 February 1953'), b=('1978','“A skipper doesn’t do that lightly.”','Evegroen, interview'), bat=48, typ='C', src='16'),
 dict(at=49, L='quote', img='eve2', f=(62,30,1.1,1.2), text='A skipper doesn’t do that lightly. Your barge is what puts food on the table.', who='Arie Evegroen', tag='HET PAROOL · 1978 · TRANSLATED', typ='A', src='16'),
 dict(at=51, L='doc', date='ONE LATER ACCOUNT', head='A condition?', items=[('Agreed — if the ship was formally requisitioned',51),('Fits both versions',52),('An interpretation, not a record',(52,8))], foot='EDITORIAL NOTE', typ='C', src='16'),
 dict(at=53, L='recon', img='recon_ship', cam=(50,52,0.72,0.68), ann=[dict(type='dim',x1=353,x2=1598,y=309,big='≈ 18 m',by=-45,at=0.5), dict(type='dim',x1=-340,x2=2290,y=110,label='EACH OF THE TWO LARGER SHIPS',ty=-215,big='≈ 38 m',by=-50,rust=True,at=(54,6)), dict(type='dim',x1=449,x2=1489,y=712,label='THE BREACH ≈ 15 m',ty=110,at=(54,12))], foot='ILLUSTRATION · LENGTHS DRAWN TO ONE SCALE · APPROXIMATE', typ='C', src='17'),
 dict(at=55, L='photo', img='oud_ijssel', f=(50,50,1.03,1.10), cap='The Hollandse IJssel · 1 February 1953', typ='B', src='17'),
 dict(at=56, L='photo', img='pontoon2', f=(50,50,1.02,1.08), cap='Nieuwerkerk · 1952', typ='B'),
 dict(at=57, L='name', img='stavenisse', f=(50,60,1.04,1.10), name='COR HEUVELMAN', role='22 years old · went aboard with Evegroen', note='Background: rowing boats, Stavenisse, February 1953', typ='C', src='11,18'),
 dict(at=59, L='photo', img='stavenisse', f=(40,62,1.10,1.18), cap='Rowing boats · Stavenisse · 17 February 1953', typ='B', src='18'),
 dict(at=60, L='photo', img='rilland2', f=(40,45,1.04,1.14), cap='A comparable manoeuvre: Rilland-Bath · 21 April 1953 · not the Twee Gebroeders', typ='B', src='19'),
 dict(at=62, L='quote', img='oud_ijssel', text='If that barge goes crashing through the dike, you’ll drown and that’s the end of you.', who='Cor Heuvelman, recalling his father’s words', tag='LATER MEMORY · 2008', typ='C', src='18'),
 dict(at=64, L='recon', img='recon_ship', clip='hf_swing', cam=(55,50,1.0,1.04), ann=[], typ='C', src='19,20'),
 dict(at=(65,3), L='quote', img='ship', f=(40,35,1.25,1.3), text='She swung like a lock gate in front of the hole.', who='Arie Evegroen', tag='HIS ACCOUNT', typ='A', src='19'),
 dict(at=66, L='black', sfx='thud'),
 dict(at=(66,4), L='recon', img='recon_ship', cam=(80,38,1.55,1.68), shake=(66,6), ann=[dict(type='text',x=1450,y=300,label='PROPELLER STILL TURNING',rust=True,at=(67,10)), dict(type='path',d='M1540 318V405',head='M1522 382L1540 410L1558 382',rust=True,at=(67,10))], foot='RECONSTRUCTION · ILLUSTRATIVE · NOT AN ARCHIVE IMAGE', typ='C', src='20'),
 dict(at=68, L='photo', img='ship', f=(55,15,1.25,1.4), cap='The wheelhouse of the Twee Gebroeders · February 1953', typ='A', src='20'),
 dict(at=69, L='photo', img='ship', f=(80,35,1.05,1.18), cap='Sandbags packed behind the barge · Nieuwerkerk · February 1953', typ='A', src='22'),
 dict(at=70, L='photo', img='rilland1', f=(40,55,1.03,1.10), cap='A different ship sunk into a gap: Rilland-Bath · 21 April 1953', typ='B'),
 dict(at=71, L='number', img='ship', num='50,000', label='sandbags', sub='The breach closed before the next high tide', typ='A', src='22'),
# ---------------- TWIST: OUDERKERK ----------------
 dict(at=72, L='black', text='WHAT THE LEGEND LEAVES OUT'),
 dict(at=73, L='aerial', img='aerial', labels=[['NIEUWERKERK SIDE',24,30],['OUDERKERK',86,48]], pulse='OUDERKERK', big='44 m', bigsub='Breach across the river', cap='KLM aerial photograph, 1931 · locations only', typ='B', src='28'),
 dict(at=74, L='photo', img='oud_breach', f=(50,50,1.02,1.12), cap='The Ouderkerk breach · 1 February 1953 · photo Joop van Bilsen', typ='A', src='28'),
 dict(at=75, L='quote', img='oud_breach', text='It’s no use any more, lad.', who='Farmer at Ouderkerk, per Johan van Veen', tag='DIARY · 1 FEBRUARY 1953', typ='A', src='28'),
 dict(at=76, L='photo', img='oud_work2', f=(45,55,1.03,1.12), cap='Ouderkerk aan den IJssel · 1 February 1953', typ='A', src='28'),
 dict(at=77, L='recon', img='recon_land', cam=(14,42,1.5,1.58), ann=[dict(type='hline',x1=200,x2=760,y=445,label='A FEW CENTIMETRES LOWER',rust=True,to=462,dur=1.6,at=(77,2))], foot='ILLUSTRATION · LEVELS ARE ILLUSTRATIVE', typ='C', src='29'),
 dict(at=78, L='title', img='oud_cows', f=(50,50,1.02,1.06), lines=['NOT ONE MAN.', 'NOT ONE SHIP.'], kicker='Who saved Holland that morning?', cue2=79, typ='B'),
# ---------------- THE NUMBER ----------------
 dict(at=80, L='news', date='TROUW · 2 FEBRUARY 1953', head='The first report', items=[('A hole at Nieuwerkerk was plugged',(82,2)),('“with the help of a ship”',(82,10)),('No ship named. No crew named.',83)], foot='EDITORIAL SUMMARY · TRANSLATED · NOT A FACSIMILE', typ='C', src='35'),
 dict(at=84, L='number', img='ship', f=(50,50,1.4,1.5), num='3,000,000', label='“in the hands of a few”', sub='Het Parool · 28 February 1953 · headline, translated', typ='C', src='30'),
 dict(at=86, L='contrast', relief=True, a=('3,000,000','people living behind the dike'), b=('?','lives actually saved'), bat=87, typ='C', src='30'),
 dict(at=88, L='news', date='HET PAROOL · 2 JANUARY 1954', head='The same newspaper', items=[('Perhaps thousands owed their lives to the ship',89),('No one could ever say for certain',(89,9))], foot='EDITORIAL SUMMARY · HET PAROOL · 2 JANUARY 1954 · TRANSLATED', typ='C', src='30'),
 dict(at=90, L='quote', img='oud_work1', text='Any child knew that the dike did not meet the standards required of it!', who='Mayor J.C. Vogelaar, in De Waarheid', tag='28 FEBRUARY 1953 · TRANSLATED', typ='C', src='34'),
 dict(at=92, L='clock', img='ship', f=(40,35,1.1,1.2), time='25 FEB', date='1953', sub='A floating crane lifts the barge out · under an hour', typ='C', src='24'),
 dict(at=93, L='photo', img='krimpen_dikes', f=(60,50,1.10,1.18), cap='Hollandse IJssel · Feb 1953', typ='B'),
 dict(at=94, L='photo', img='eve2', f=(62,30,1.05,1.18), cap='Arie Evegroen (right) · 1983', typ='A', src='25'),
 dict(at=96, L='quote', img='eve1', f=(65,30,1.3,1.38), text='What does sting is that I never got a single thank-you letter.', who='Arie Evegroen', tag='INTERVIEW · 1978', typ='A', src='25'),
 dict(at=97, L='doc', date='HONOURS', head='Recognition', items=[('Winter 1953–54: a newspaper award',(97,5)),('1977: a royal honour, gold medal',(97,15)),('c. 1968: the barge is scrapped',99),('The propeller becomes a plant stand',100)], foot='EDITORIAL SUMMARY', typ='C', src='26'),
 dict(at=101, L='split', a=('2009','Heuvelman & Van Vliet receive Carnegie medals','Their account was first told in 2008'), b=('?','Who took the wheel?','Heuvelman’s account vs Evegroen’s'), bat=103, typ='C', src='26,27'),
# ---------------- THE LEGEND ----------------
 dict(at=104, L='photo', img='hb_ill', f=(30,48,1.05,1.20), cap='Illustration, 1896 edition of “Hans Brinker”', typ='C', fx='leak', src='37'),
 dict(at=105, L='book', img='hb_cover', cap='Mary Mapes Dodge · “Hans Brinker, or The Silver Skates” · first published 1865', mark=None, typ='C', src='37'),
 dict(at=107, L='book', img='hb_p151', cap='A schoolboy reads the lesson aloud in class · 1896 edition, p. 151', mark=(8,54.3,86,4.4), markat=(108,4), typ='C', src='37'),
 dict(at=110, L='doc', date='BEFORE 1865', head='An older tale', items=[('Versions circulated in English years before Dodge',110),('The boy in it has no name',109)], foot='EDITORIAL SUMMARY', typ='C', src='37'),
 dict(at=111, L='quote', img='hb_ill', text='The spirit of the whole country.', who='Mary Mapes Dodge, “Hans Brinker” (1865)', tag='FICTION', typ='C', src='37'),
 dict(at=113, L='photo', img='spaarndam1', f=(50,35,1.02,1.12), cap='The statue at Spaarndam · July 1950', typ='C', src='38'),
 dict(at=114, L='photo', img='eve2', f=(30,55,1.03,1.12), cap='The monument at Nieuwerkerk · unveiled 12 October 1983', typ='A', src='32'),
 dict(at=116, L='photo', img='eve1', f=(65,30,1.10,1.25), cap='Arie Evegroen at the unveiling · 1983', typ='A', src='32'),
 dict(at=117, L='photo', img='eve1', f=(30,55,1.06,1.18), cap='“Dubbeltje op zijn kant” · Roel Bendijk, 1983', typ='A', src='32'),
 dict(at=118, L='relief', map='region', **{'from':(0.62,0.42,1.5)}, to=(0.58,0.58,1.75), pins=[['Nieuwerkerk aan den IJssel','r',0.3],['Krimpen aan den IJssel','l',(118,7)]], head='A few kilometres downstream', typ='C', src='33'),
 dict(at=119, L='film', clip='ijk_gate', cap='Polygoon newsreel, 1957 · building the Hollandse IJssel barrier', typ='B', src='33'),
 dict(at=120, L='title', clip='ijk_final', lines=['THE FIRST', 'DELTA WORK'], kicker='Hollandse IJssel storm surge barrier · 1958', typ='B', src='33'),
 dict(at=121, L='film', clip='ijk_tow', cap='Polygoon newsreel, 1957 · a barrier gate towed to the Hollandse IJssel', typ='B', src='33'),
# ---------------- PAYOFF ----------------
 dict(at=122, L='photo', img='hb_ill', f=(30,48,1.18,1.02), cap='Fiction · 1865', typ='C', fx='leak'),
 dict(at=123, L='photo', img='oud_breach', f=(50,50,1.08,1.02), cap='Hollandse IJssel · 1 February 1953', typ='A'),
 dict(at=124, L='name', img='oud_work2', f=(50,50,1.15,1.2), name='LEEN BOER', role='The idea', typ='C'),
 dict(at=125, L='name', img='aerial', f=(26,28,1.3,1.35), name='JAAP VOGELAAR', role='The order', typ='C'),
 dict(at=126, L='name', img='eve1', f=(65,30,1.2,1.28), name='ARIE EVEGROEN', role='His barge, his living', typ='A'),
 dict(at=127, L='name', img='stavenisse', f=(50,60,1.1,1.15), name='COR HEUVELMAN', role='Twenty-two', typ='C'),
 dict(at=128, L='aerial', img='aerial', labels=[['NIEUWERKERK SIDE',24,30],['OUDERKERK',86,48]], pulse='OUDERKERK', cap='KLM aerial photograph, 1931', typ='B'),
 dict(at=129, L='title', lines=['HOW MANY LIVES?','NO ONE CAN SAY.'], kicker='', typ='C'),
 dict(at=130, L='photo', img='ship', f=(38,35,1.02,1.12), cap='Nieuwerkerk aan den IJssel · February 1953 · built 1903', typ='A', fx='projector'),
 dict(at=131, L='end', names=['LEEN BOER','JAAP VOGELAAR','ARIE EVEGROEN','COR HEUVELMAN'], q='Who would get the thank-you letter?', roles=['the sand dealer','the mayor','the skipper','the young man beside him'], cues=[(132,1),(132,4),(132,7),(132,10)], typ='C'),
 dict(at=523.95, L='endscreen'),
]
