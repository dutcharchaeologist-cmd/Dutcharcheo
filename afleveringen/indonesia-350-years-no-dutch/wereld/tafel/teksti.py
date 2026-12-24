# Grote woorden (J), bronregels (CR) en tikjes bij het landen (HIT). Tijden in de film. Wordt ingelezen door monti.py.
RM='Rijksmuseum';LU='Leiden University Libraries';KAART='Sea chart by W.J. Blaeu, 1635 · '+RM+' · islands redrawn in their true shape, modern elevation data'
ILL='Illustrative reconstruction';PB='Nederlandsch-Indisch Plakaatboek, vol. 1 (1885), p. 459: ordinance of June 1641';TR=' · translation ours'
def S(s,a,b,x=.07,y=.86):
    # ondertitel: zo groot als past, nooit breder dan het beeld
    ws=s.split(' ');g=66
    while g>34 and sum(ImageFont.truetype(F_,g).getlength(w) for w in ws)+g*.24*(len(ws)-1)>1280*(1-x-.06):g-=2
    rij([(w,a+i*.07) for i,w in enumerate(ws)],g,x,y,b,kl=IV)
J('350 years',3.6,7.2,170,x=.34,y=.60)
for s,a,b,g in [('1930',8.0,10.6,190),('60 million people',11.1,13.0,140),('3 in 1,000',14.5,18.4,190),('Sukarno, 1916',34.8,37.3,120),('350 years',38.6,43.0,180),
 ('June 1641',46.3,50.6,170),('no Dutch, no freedom',67.2,70.2,120),('Batavia · Jakarta',72.8,76.2,140),('1619',77.4,80.6,190),('c. 1662',94.0,96.6,170),('Portuguese',112.6,115.4,170),
 ('nobody applied',137.8,141.4,150),('fewer than 4 in 100',143.4,148.6,130),('two thirds: Portuguese',149.9,152.0,120),('1674',152.4,155.4,190),('1786',166.8,170.4,190),('2 of 4 schools',171.0,175.6,130),
 ('They did bother.',184.8,187.6,130),('1800',195.5,198.6,190),('1827',211.8,215.2,190),('a wall',222.7,224.0,170),('1854',224.4,227.4,190),('harmless books',244.0,247.6,150),('April 1864',257.2,260.6,160),
 ('a crack',286.0,288.6,160),('fewer than 100',289.6,295.2,140),('1890',295.8,298.8,190),('a privilege',329.4,331.6,160),('1900',334.6,338.6,190),
 ('Kartini',340.4,344.6,170),('1901',360.4,363.2,190),('1907',366.0,369.0,190),('impossible',377.2,380.0,150),('undesirable',380.6,384.0,150),('1930 · frozen',392.2,396.0,150),
 ('187,708',399.2,401.4,170),('60 million people',401.6,403.3,140),('3 in 1,000',408.7,412.2,190),('rationed',412.6,414.0,170),('cannot read or write · c. 1940',416.2,420.6,100),
 ('Sukarno',434.4,438.6,170),('1926',473.8,476.6,190),('28 October 1928',488.2,492.6,140),('a language of unity',495.8,500.2,130),('1 in 20',506.6,510.6,190),('1942',527.0,530.6,190),('fewer than 2 in 100',531.9,537.6,130),
 ('August 1945',544.5,548.6,160),('1950',551.4,554.6,190),('1 December 1957',560.6,565.6,140),('about 46,000',576.0,580.4,150),('15 years',592.4,595.4,170),
 ('5,500 – 7,000 words',603.2,608.2,130),('1847',621.6,624.6,190),('2 January 2026',626.2,630.8,140),('43 universities · 1,200 students',631.4,637.0,92),('Suriname',648.4,651.2,170),('1876',653.4,656.6,190),
 ('the only official language',663.8,667.4,115),('numbers',671.0,673.0,170),('a small elite',687.3,689.6,150),('350 years',693.2,694.8,190),('1596',695.4,698.6,190),('1873 – 1903',707.0,713.6,150),
 ('30 or 40 years',715.6,720.8,150),('a myth',722.6,726.4,170),('1936',733.9,737.4,190),('300 more years',741.6,747.4,140),('six years later',748.0,750.2,150),('they could not',756.9,759.4,140),('they would not',760.2,762.0,140),
 ('1641',768.9,771.6,190),('a language of their own',782.2,786.6,122)]:J(s,a,b,g)
for s,a,b,g in [('a hat, for those who can reasonably understand and speak Dutch',23.3,25.5,60),('187,708 could write Dutch',30.0,31.8,84),('a hat, for those who can reasonably understand and speak Dutch',56.0,61.2,60),
 ('Portuguese would get the upper hand and suppress our mother tongue',118.4,125.2,58),('our own Dutchmen think it a great honour to speak a foreign tongue',160.4,165.6,58),
 ('no way to make sure they only read harmless books',238.0,243.6,64),('if not to forbid them to learn Dutch, then at least to make it difficult',268.8,275.4,56),
 ('a native who addresses us in Dutch puts himself on our level',317.2,321.8,62),('to master the Dutch language completely',347.4,350.8,70),('the language of unity: the Indonesian language',496.2,500.2,66),
 ('another three hundred years will be needed',739.0,747.4,66)]:S(s,a,b)
C=lambda s,a,b:CR.append((s,a,b))
C('Quarter stuiver of the Dutch East India Company, struck in Batavia, 1644 · '+RM,0.5,3.4);C(KAART,3.9,8.6)
C('Illustrative counters: 1,000, three left standing · Census of 1930, vol. VIII, table 14 · relief exaggerated',9.6,19.6)
C(PB+TR,22.4,25.7);C(ILL,26.2,29.2);C('Volkstelling 1930, vol. VIII, table 14 · '+LU+' · Nieuw Utrechts Dagblad, 2 December 1957 · KB',29.8,32.0)
C('Sukarno as a pupil of the HBS in Surabaya, 1916 · KITLV 142736, '+LU+' · counters illustrative',33.4,37.6);C(ILL+' · the "350 years" are counted from 1596',38.6,43.2)
C(ILL+' of a 17th-century hat',44.6,51.4);C(PB+' · the book itself is an illustrative model',52.2,55.4);C(PB+TR,55.8,61.4);C(ILL+' of a 17th-century hat and the note of proof',62.4,72.0)
C('View of Batavia, Hendrick Dubbels, 1640–1676 · '+RM,72.8,76.6);C('Quarter stuiver of the Dutch East India Company, Batavia, 1644 · '+RM,77.6,82.6);C(KAART+' · routes approximate',84.0,91.0)
C('The Castle of Batavia, Andries Beeckman, c. 1662 · '+RM,92.6,102.0);C('Market stall in Batavia, attributed to Andries Beeckman, c. 1640–1666 · A tea visit in Batavia, Jan Brandes, 1779–1785 · '+RM,103.2,109.2)
C('Two Portuguese merchants at Bantam, 1596, print of 1597–1598 · '+RM,111.8,115.6);C(PB+TR,117.6,129.2);C(ILL+' of a 17th-century hat',130.6,141.2)
C('Plan of Batavia, 1681 · '+RM+' · illustrative counters, after estimates for the late 1600s (Groeneboer 1993)',142.0,152.2)
C('Joan Maetsuyker, governor-general, Jacob Coeman, Batavia, 1663–1676 · '+RM+' · sheet illustrative, words from his letter (Groeneboer 1993)'+TR,153.2,165.8)
C('Town hall and church of Batavia, drawing, 1779–1785 · '+RM,166.8,176.0);C(KAART,178.4,187.4);C(ILL,190.2,195.4)
C('Map of the Netherlands Indies, 1843 · '+RM,197.2,205.2);C('A regent of Java, A.J. Bik, c. 1821 · A Javanese court official, c. 1820–1870 · '+RM,206.8,217.6);C(ILL,221.6,224.6)
C('Illustrative sheet · words from the notes to the Regeringsreglement of 1854 (Groeneboer 1993)'+TR,226.0,244.2)
C('Bookshop Kolff & Co., Batavia, Woodbury & Page, 1865–1872 · Het Centrum, newspaper, Java, 1898 · '+RM,245.0,253.0);C('The palace at Rijswijk, Batavia, Woodbury & Page, 1863–1866 · '+RM,257.4,265.0)
C('Illustrative sheet · words of the Council of the Indies, 29 April 1864 (Groeneboer 1993)'+TR,265.8,275.6);C(ILL,277.2,285.6)
C('Javanese dignitaries, Woodbury & Page, 1863–1866 · '+RM,287.2,295.4);C('Government buildings, Batavia, Woodbury & Page, 1876–1890 · Man with a top hat, C.H.G. Steuerwald, 1848–1854 · '+RM,297.0,306.8);C('Illustrative sheet · circular of 10 September 1890, repeated until 1913 (Groeneboer 1993)',307.2,312.8)
C('Illustrative sheet · words from De Indische Tolk, 11 November 1890 (Groeneboer 1993)'+TR,314.2,321.8);C(ILL+' · counters illustrative',326.4,338.6)
C('Raden Ajeng Kartini, 1890–1904 · Wereldmuseum',340.2,345.0);C('Letter by Kartini to Mrs Abendanon, Japara, 1900 · '+LU+' · words from her published letters'+TR,345.5,351.2);C('Kartini, Kardinah and Roekmini, Charls & Co., 1902 · KITLV 15467, '+LU,352.2,360.0)
C('Children at a school, c. 1895–1905 · Classroom of the STOVIA medical school, Tan Tjie Lan, c. 1902 · '+RM,361.6,372.0);C('Pupils and building of the STOVIA medical school, Batavia, c. 1902 and 1918–1919 · '+RM,373.6,388.8);C('Illustrative sheet · words reported by Groeneboer (1993)'+TR,389.4,396.2)
C('Volkstelling 1930, vol. VIII (1936), table 14 · '+LU+' · the book itself is an illustrative model',397.0,403.4);C('Illustrative counters: 1,000, three left standing · relief exaggerated',403.8,414.0)
C('Illustrative bars · illiteracy around 1940 (UNESCO 1947, via Groeneboer 1998)',416.0,427.6);C('Sukarno as a pupil of the HBS in Surabaya, 1916 · KITLV 142736, '+LU+' · counters illustrative',429.6,440.0)
C('Illustrative sheet · Sukarno: An Autobiography as Told to Cindy Adams (1965)',440.6,453.6);C('Sukarno, 1916 · KITLV 142736, '+LU,455.2,459.0);C(KAART+' · lines illustrative',461.6,467.6)
C('Mohammad Hatta, Indonesië Vrij, 1928 · '+RM,468.0,473.6);C('Illustrative sheet · first youth congress, 1926 (Groeneboer 1993)',474.8,487.8)
C('Bataviaasch Nieuwsblad, 29 October 1928 · Nieuwe Rotterdamsche Courant, 20 December 1928 · KB'+TR,489.0,500.4);C(KAART+' · ports illustrative',502.6,514.4);C('Sukarno, 1916 · KITLV 142736, '+LU,516.8,522.8)
C(KAART+' · line illustrative',526.8,537.4);C('Half gulden and ten roepiah, notes of the Japanese occupation, 1942–1945 · '+RM,538.8,544.2);C('Sukarno, 1916 · KITLV 142736, '+LU,545.6,549.0)
C('The transfer of sovereignty, Amsterdam, 27 December 1949 · '+RM,550.0,553.0);C(ILL,554.4,560.4);C('Nieuw Utrechts Dagblad, 2 December 1957 · KB',562.4,575.8);C('Illustrative counters: one for every thousand people · ship model illustrative',576.6,595.6);C('Illustrative word cards · Dutch loanwords in Indonesian',600.2,608.2)
C('Illustrative models · Dutch loanwords in Indonesian',608.4,618.6);C('Burgerlijk Wetboek voor Nederlandsch-Indië, official edition, printed 1846 · '+LU+' · sheet illustrative',620.2,631.0);C('Illustrative counters: one for every hundred students',632.6,643.6)
C('General map of Suriname, 1737–1757 · '+RM,648.0,652.4);C('Children of the public school singing on Government Square, Paramaribo, postcard, c. 1895–1903 · '+RM,653.0,657.4);C('Illustrative cards and counters · General map of Suriname, 1737–1757 · '+RM,658.0,676.8);C('Javanese rulers and dignitaries, Woodbury & Page, 1863–1866 · '+RM,679.0,684.0);C('Sukarno, 1916 · KITLV 142736, '+LU+' · counters illustrative',688.6,690.6)
C(ILL+' · the "350 years" are counted from 1596',692.0,695.0);C('Illustrative ship models · Bay of Bantam, 1596, print of 1597–1598 · '+RM,696.6,706.4)
C('Aceh during the second expedition, 1873–1874 · General Van Heutsz in Aceh, C.B. Nieuwenhuis, 1901 · '+RM,708.0,714.4);C('Illustrative rulers, same scale as the long one · '+KAART,714.8,721.4);C(ILL,724.0,733.6)
C('Deli Courant, 4 April 1936 · KB'+TR,734.8,747.8);C(ILL,749.0,751.4);C(KAART,754.0,759.0);C(ILL,760.6,763.0);C('Sukarno, 1916 · KITLV 142736, '+LU,765.0,767.4)
C(ILL+' of a 17th-century hat',768.4,776.4);C('Illustrative name cards · '+KAART,777.2,786.8)
HIT+=[(t,2.2) for t in (22.2,23.2,24.1,74.6,92.2,102.9,105.8,111.6,141.6,153.0,155.6,166.6,197.0,206.6,208.6,225.6,244.8,249.6,257.0,265.4,287.0,296.8,302.0,314.0,340.0,345.6,352.0,361.2,367.0,373.4,384.4,440.2,467.4,474.4,488.8,493.2,538.4,541.6,549.4,608.9,611.5,613.7,616.0,619.6,625.2,651.6,651.9,657.6,660.3,678.2,680.0,700.6,707.6,710.6,714.2,716.6,718.0,734.4,735.4,306.6,386.0)]+[(28.5,2.6),(566.0,2.6)]
