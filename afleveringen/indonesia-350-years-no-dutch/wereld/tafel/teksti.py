# Grote woorden (J), bronregels (CR) en tikjes bij het landen (HIT). Tijden in de film. Wordt ingelezen door monti.py.
RM='Rijksmuseum';KAART='Sea chart by W.J. Blaeu, 1635 · '+RM+' · islands redrawn in their true shape, modern elevation data'
ILL='Illustrative reconstruction'
J('350 years',3.6,7.2,170,x=.34,y=.60)
for s,a,b,g in [('1930',8.0,10.6,190),('60 million people',11.1,13.0,140),('3 in 1,000',14.5,18.4,190),('Sukarno, 1916',34.8,37.3,120),('350 years',38.6,43.0,180),('1641',46.3,49.5,190),('a language of their own',782.2,786.6,130)]:J(s,a,b,g)
J('a hat, for those who can reasonably understand and speak Dutch',23.3,25.5,60,k=IV,x=.11,y=.86)
J('187,708 could write Dutch',30.0,31.8,84,k=IV,x=.08,y=.86)
CR+=[('Quarter stuiver of the Dutch East India Company, struck in Batavia, 1644 · '+RM,0.5,3.4),(KAART,3.9,8.6),
('Illustrative counters: 1,000, three left standing · Census of 1930, vol. VIII, table 14 · relief exaggerated',9.6,19.6),
('Nederlandsch-Indisch Plakaatboek, vol. 1 (1885), p. 459: ordinance of June 1641 · translation ours',22.4,25.7),
(ILL,26.2,29.2),
('Volkstelling 1930, vol. VIII, table 14 · Leiden University Libraries · Nieuw Utrechts Dagblad, 2 December 1957 · KB',29.8,32.0),
('Sukarno as a pupil of the HBS in Surabaya, 1916 · KITLV 142736, Leiden University Libraries · counters illustrative',33.4,37.6),
(ILL+' · the "350 years" are counted from 1596',38.6,43.2),
(ILL+' of a 17th-century hat',44.6,49.5),
(ILL+' of a 17th-century hat',768.4,776.4),
('Illustrative name cards · '+KAART,777.2,786.8)]
HIT+=[(22.2,2.2),(23.2,2.2),(24.1,2.2),(28.5,2.6)]
