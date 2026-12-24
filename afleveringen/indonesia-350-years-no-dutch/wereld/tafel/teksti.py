# Grote woorden (J), bronregels (CR) en tikjes bij het landen (HIT). Tijden in de film. Wordt ingelezen door monti.py.
RM='Rijksmuseum';KAART='Sea chart by W.J. Blaeu, 1635 · '+RM+' · islands redrawn in their true shape, modern elevation data'
ILL='Illustrative reconstruction'
J('350 years',2.5,6.9,200,x=.58,y=.60)
for s,a,b,g in [('1930',8.0,10.6,190),('60 million people',11.1,13.0,140),('3 in 1,000',14.5,18.4,190),('350 years',38.6,43.0,180),('1641',46.3,49.5,190),('a language of their own',782.2,786.6,130)]:J(s,a,b,g)
CR+=[(KAART,1.6,8.4),
('Illustrative counters: 1,000, three left standing · Census of 1930, vol. VIII, table 14 · relief exaggerated',9.4,19.6),
('Nederlandsch-Indisch Plakaatboek, 1885 · Volkstelling 1930, Leiden University Libraries · Nieuw Utrechts Dagblad, 2 December 1957, KB',22.4,25.6),
(ILL,26.2,29.2),
('Plakaatboek, 1885 · Volkstelling 1930, Leiden University Libraries · Nieuw Utrechts Dagblad, 2 December 1957, KB',29.6,31.6),
('Illustrative counters · relief exaggerated',32.4,37.4),
(ILL+' · the "350 years" are counted from 1596',38.6,43.2),
(ILL+' of a 17th-century hat',44.6,49.5),
(ILL+' of a 17th-century hat',768.4,776.4),
('Illustrative name cards · '+KAART,777.2,786.8)]
HIT+=[(22.9,2.2),(23.9,2.2),(24.9,2.2)]
