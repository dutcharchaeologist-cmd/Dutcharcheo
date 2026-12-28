# bronregels.py : alle bronregels in beeld, op tijd van de opgenomen stem. schrijft teksten.json en bronregels.csv
import json,csv,os
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');Z=json.load(open(D+'zinnen.json'));z=lambda i:Z[i]['van'];e=lambda i:Z[i]['tot']
RM='Rijksmuseum, Amsterdam';NA='Nationaal Archief, The Hague';NY='New York State Archives';JCB='John Carter Brown Library, CC BY 4.0';BG='Netherlands Institute for Sound and Vision'
HOED=['Hat of Hendrik Casimir I, 1612 to 1640',RM]
# de datumregels bij de forten komen uit forten.json, zodat vlaggen, labels en jaartallen een bron hebben
MO={m['id']:m.get('regel_in_beeld') for m in json.load(open(next(p for p in (D+'forten.json',D+'../forten.json') if os.path.exists(p))))['momenten']}
R=[
 # opening
 (.6,3.3,['Lower Manhattan from the air, 2014','Photo: Jon Flobrant']),
 (5.5,9.8,['New Amsterdam in 1660, after the Castello Plan','Gardens after the 1916 redraft by Adams and Stokes','Houses, trees and fort: reconstruction']),
 (10.7,12.6,['Sea chart, c. 1659, color added','Hendrick Doncker, Boston Public Library']),
 (13.6,18.4,['Waterland sugar plantation, Suriname, c. 1708','Dirk Valkenburg, Amsterdam Museum']),
 (21.6,24.4,['Left: New Amsterdam, c. 1664','Johannes Vingboons, '+NA]),
 (27.3,31.0,['Document sealed by King Charles II, 1667',NA]),
 (31.3,34.9,[MO['m8'],'Forts and flags: symbols made for this film']),
 # 2: het stadje
 (z(15)+.2,z(15)+2.7,['Map of New Netherland, c. 1655, edition of c. 1684','Published by Nicolaes Visscher, Rijksmuseum']),
 (z(15)+2.85,z(15)+5.35,['Land deed for Staten Island, 1657',"Copy made at the time, with the signers' marks",NY]),
 (z(17)+.2,z(17)+4.6,['New Amsterdam in 1660, a town on Manhattan Island, in New Netherland','After the Castello Plan and the 1916 redraft by Adams and Stokes','Houses, ships and people: reconstruction']),
 (z(20)+4.2,z(21)+.2,['Council minutes, 25 February 1644','Names of Africans granted conditional freedom',NY]),
 (z(22)+.4,z(23)+.2,HOED),
 (z(23)+2.0,z(23)+5.4,['Map: Nicolaes Visscher, Rijksmuseum','Beaver in Oregon, 2017: U.S. Geological Survey']),
 (z(24)+2.7,e(24)+.35,['Hatmaker, 1635','Print by Jan Gillisz. van Vliet, Rijksmuseum']),
 # 3: de hertog van York
 (z(31)+2.8,z(31)+5.2,['King Charles II, miniature, 1665','Samuel Cooper, Rijksmuseum']),
 (z(31)+6.2,e(31)+.4,['James, Duke of York, print, before 1673','Theodor van Merlen, Rijksmuseum']),
 (z(32)+1.0,z(32)+4.4,['Charter to the Duke of York, 12 March 1664',NY]),
 (e(36)-1.4,e(36)+.9,['Land deed for Staten Island, 1657','Copy made at the time, '+NY]),
 (z(37)+1.7,z(38)+1.25,['Charles II arrives in Rotterdam, 24 May 1660','Lieve Verschuier, Rijksmuseum']),
 (z(38)+1.6,z(38)+4.05,['Beaver, drawing, 1596 to 1610','From the albums of Anselmus de Boodt, Rijksmuseum']),
 (z(39)+1.3,e(39)+.2,['The West India House in Amsterdam, print, 1663','Published by Jacob van Meurs, Rijksmuseum']),
 (z(40)+1.0,e(40)+.4,['Company letter of 21 April 1664, copied in 1665',NA]),
 (z(41)+2.2,e(41)+.2,["Ship model 'De Witte Oliphant', 1755",'Probably modeled on a slave ship, Rijksmuseum']),
 (z(42)+.2,163.9,['English fleet, August 1664','Reconstruction, route approximate']),
 # 4: de kamer aan het water
 (z(43)+.9,z(43)+3.6,['Room by the water: reconstruction']),
 (z(44)+2.0,z(44)+4.9,['Peter Stuyvesant, c. 1660','Attributed to Hendrick Couturier','New-York Historical Society']),
 (z(44)+5.4,z(45)+.7,['Powder flask, 1600 to 1625, and musket, 1650 to 1675',RM]),
 (z(46)+.6,z(47)+.0,['The Little Street, Delft, c. 1658','Johannes Vermeer, Rijksmuseum']),
 (z(47)+.7,z(48)+1.4,['Stuyvesant admits the letter was torn up, 1666',NA,'Sealed letter: reconstruction']),
 (z(48)+1.8,z(49)+3.2,['Torn letter: reconstruction']),
 (z(52)+.7,205.55,["Petition to Stuyvesant, 5 September 1664","Clerk's copy, with the names of the signers",NA]),
 (205.75,e(53)+.8,['They feared \u201cmisery, sorrow, conflagration\u201d','From the petition, printed translation']),
 (z(50)+.3,z(51)+1.0,['Room, harbor and ships: reconstruction']),
 (z(55)+.5,z(56)+1.0,[MO['m2'],'Town and ships: reconstruction']),
 # 5: suiker
 (z(59)+.4,z(60)+1.2,['Sea chart, c. 1659, color added','Hendrick Doncker, Boston Public Library','Forts and flags: symbols made for this film']),
 (z(60)+4.4,e(60)+.6,["Kali'na (Carib) camp, Suriname, paper diorama, 1810 (detail)",'Gerrit Schouten, Rijksmuseum']),
 (z(61)+1.2,z(61)+4.4,['Sugar kettle from Suriname, 1800 to 1850',RM,'Brick hearth and fire: reconstruction']),
 (z(61)+5.0,e(61)+.9,['Sugar making, European print (detail), c. 1593 to 1598','After Jan van der Straet, Rijksmuseum']),
 (z(62)+1.2,z(62)+4.2,['Sugar cane harvest, Suriname, newsreel, 1948','Polygoon-Profilti, Netherlands Institute for Sound and Vision']),
 (z(62)+4.9,e(62)+1.4,['Hearth and fire: reconstruction']),
 (z(63)+1.6,e(65)-.2,['Slave register of Suriname, 1830s',NA]),
 (z(66)+1.0,z(66)+2.5,['Syrup pot, Rotterdam sugar refinery, 1700 to 1841',RM]),
 (z(67)+.05,z(67)+2.05,['Fire at an Amsterdam sugar refinery, 1669','Attributed to Jan van der Heyden, Rijksmuseum']),
 (z(67)+2.4,z(68)+.75,['Fifty sugar loaves, one for each refinery: reconstruction']),
 (z(68)+1.2,e(68)+.6,['Auction ledger, Berbice, 21 and 22 July 1762','Middelburg Commercial Company, Zeeuws Archief']),
 # 6: Evertsen en Zeeland
 (z(69)+.15,z(69)+2.7,['England and the Dutch Republic','Rivals in trade and at sea']),
 (z(69)+2.9,e(69)+.8,["The Four Days' Battle, June 1666",'Attributed to Willem van de Velde I, Rijksmuseum']),
 (z(70)+1.7,e(71)-.1,['Cornelis Evertsen, painted in 1680','Nicolaes Maes, Rijksmuseum']),
 (z(72)+.95,z(72)+2.85,['James, Duke of York, print, before 1673','Theodor van Merlen, Rijksmuseum']),
 (z(72)+3.05,z(73)+.8,HOED+["Shown in place of Evertsen's own hat"]),
 (z(73)+1.2,e(73)+.7,['Diary of Samuel Pepys, 17 April 1665','Edited by H.B. Wheatley, volume IV, 1894']),
 (z(74)+1.2,e(74)+.4,['Gold coin of King Charles II, 1661 to 1662','The Metropolitan Museum of Art','Repeated fifty times']),
 (z(75)+1.5,e(75)+.4,['Harbor of Middelburg, Zeeland, 1615','Adriaen van de Venne, Rijksmuseum']),
 (z(76)+1.7,z(77)-.1,['Commander of the seven ships: Abraham Crijnssen','He died in Suriname on 1 February 1669','Ships and forts: reconstruction, route approximate']),
 (z(77)+1.0,e(78)+.1,['Fort Willoughby, half built in 1667','Fort and building site: reconstruction']),
 (z(79)+.3,z(80)+.5,['Ships, fort and gunfire: reconstruction']),
 (z(80)+1.0,e(81)+.2,['Mangrove, Commewijne, Suriname, 2016','Photo: -JvL-, Flickr, CC BY 2.0']),
 (z(82)+.6,z(83)+.8,['Fort Zeelandia, Paramaribo, 2016','Photo: -JvL-, Flickr, CC BY 2.0']),
 (z(84)+.95,z(87)+.25,[MO['m3']]),
 # 7: Breda
 (z(89)+2.0,z(90)+.5,['The oath on the Peace of Breda, 24 August 1667','Print (detail) by Romeyn de Hooghe, Rijksmuseum']),
 (z(90)+1.2,z(91)+.5,['Treaty of Breda, 31 July 1667: signatures and seals',NA]),
 (z(91)+1.2,z(94)+.9,['Treaty of Breda, 1667, article 3, in Latin',NA]),
 (z(96)+.05,e(99)+.45,[MO['m4'],'Map with flags, made for this film']),
 (z(105)-.05,z(106)+.45,[MO['m5']]),
 (z(108)-1.2,z(109)+.55,[MO['m4'],'Map with flags, made for this film']),
 (e(109)-1.55,z(110)+1.15,[MO['m6']]),
 (z(110)+1.3,z(113)+.6,['The Dutch claim, repeated by King Charles II, 8 July 1668','Later printed summary, Calendar of State Papers, no. 1785']),
 (z(102)+.8,z(103)+3.0,['Ships and forts: reconstruction, route approximate']),
 (z(114)-.05,435.0,['Tally drawn for this film','Numbers from the printed summary beside it']),
 # 9: 1672 en 1673
 (z(116)+.8,z(116)+2.55,['Battle of Solebay, 1672, painted in 1691','Willem van de Velde II, Rijksmuseum']),
 (z(116)+2.7,e(116)+.75,['Charles II by Samuel Cooper, 1665','Louis XIV by Jean Petitot, 1665 to 1675','Miniatures, Rijksmuseum']),
 (z(117)+.8,z(117)+3.0,['The French army crosses the Rhine at Lobith, 12 June 1672','Painted 1672 to 1690 by Adam Frans van der Meulen, Rijksmuseum']),
 (z(117)+3.4,e(117)+.7,['Flooded Dutch land, newsreel, December 1939','Polygoon-Profilti, Netherlands Institute for Sound and Vision']),
 (z(120)+.6,z(121)+.4,['Room and ships: reconstruction']),
 (z(122)+1.6,z(123)+.1,HOED+["Shown in place of Evertsen's own hat"]),
 (z(123)+.6,z(123)+2.5,['Cornelis Evertsen, painted in 1680','Nicolaes Maes, Rijksmuseum']),
 (z(123)+3.4,e(123)+.6,['Jacob Benckes (Binkes)','Nicolaes Maes, The Metropolitan Museum of Art']),
 (z(124)+1.0,e(125)-.4,["Evertsen's fleet off Long Island, map detail, c. 1674",'Hugo and Carel Allard, New York Public Library']),
 (z(126)+.3,z(127)+1.2,['New York and ships: reconstruction']),
 (z(130)+.1,z(132)+1.6,['Ships, fort and gunfire: reconstruction']),
 (z(128)+.8,e(128)+.2,['Harbor, ships and boat: reconstruction']),
 (z(129)+.5,e(129)+.3,["Bronze ship's gun, 1615",'Gerrit Koster I, Rijksmuseum','Deck, carriage and papers: reconstruction']),
 (z(133)+.4,z(134)+2.6,['The landing of 600 men: reconstruction']),
 (z(136)+1.4,e(137)+.2,['New Orange and ships: reconstruction']),
 (z(139)+.1,z(140)+3.0,['August 1673: both forts are Dutch']),
 # 10: teruggeven
 (z(142)+.5,e(142)+.3,['The captured Royal Charles arrives, 1667','Jeronymus van Diest II, Rijksmuseum']),
 (z(144)+.5,z(144)+3.9,['Musket, 1650 to 1675, and powder flask, 1600 to 1625',RM,'Barrels: reconstruction']),
 (z(145)+.9,e(145)+.2,['Letter and ships: reconstruction']),
 (z(146)+.9,e(146)+.4,['The troops of Louis XIV before Naarden, 20 July 1672','Painted 1672 to 1690 by Adam Frans van der Meulen, Rijksmuseum']),
 (z(148)+.7,z(148)+3.4,['Assembly hall in The Hague, 1651','Bartholomeus van Bassen, Rijksmuseum']),
 (z(148)+4.6,z(149)+4.0,['Letter to King Charles II, January 1674','Register copy, States General',NA]),
 # 11: Westminster
 (z(153)+.65,z(154)+.55,['The Treaty of Westminster, allegory, 1674','Etching by Gerard de Lairesse, Rijksmuseum']),
 (z(154)+1.0,z(155)+.2,['Printed news of the peace, 1674','Published by Marcus Doornick, Rijksmuseum']),
 (z(157)+.45,z(157)+2.6,['Treaty of Westminster, 1674, article 6, in Latin',NA]),
 (z(159)-.1,e(162)+.55,[MO['m7'],'Map with flags, made for this film']),
 (z(163)+.9,e(163)+.25,[MO['m9'],'New York in miniature: reconstruction']),
 (z(165)+2.6,e(165)+1.35,HOED+["Shown in place of Evertsen's own hat"]),
 (z(164)+1.0,z(165)+2.4,['Cornelis Evertsen, painted in 1680','Nicolaes Maes, Rijksmuseum','Accused of forsaking his assignment (Zeeuws Archief)']),
 (z(166)+.1,e(166)-1.15,['The fleet of William III at Hellevoetsluis, 1688','Drawing by Daniel Marot, Rijksmuseum']),
 (e(166)-.95,z(167)+.8,["Ship model 'William Rex', 1698, Rijksmuseum","Rigged under Evertsen's supervision"]),
 (z(167)+.95,e(167)+.6,['King James II, medal, 1685','Regnier Arondeaux, National Gallery of Art']),
 (z(168)+.9,e(168)+.4,['James, Duke of York, print, before 1673','Theodor van Merlen, Rijksmuseum']),
 (z(172)+.6,z(173)+.1,['Treaties of Westminster, 1674, and Breda, 1667',NA]),
 (z(175)+1.4,z(176)+.9,['New York Harbor, 27 April 2012','Photo: NASA, Robert Markowitz']),
 (z(177)+2.0,z(177)+5.6,['New Orange and ships: reconstruction']),
 (z(178)+1.5,e(178)-.2,['An Account of the European Settlements in America','London, 1757, volume 2, page 179',JCB]),
 # 12: verkocht
 (z(183)+.55,z(183)+2.4,['Vlissingen in Zeeland, drawing, 1600 to 1650','Abraham de Verwer, Rijksmuseum']),
 (z(183)+2.65,z(183)+4.65,['Charter for Suriname, 1682',NA]),
 (z(183)+4.95,z(184)+.3,['Sale of Suriname, 1682, as printed in 1770','J.J. Hartsinck, '+JCB]),
 (z(184)+1.6,z(185)+.0,['Left: West India House, print, 1663','Published by Jacob van Meurs, Rijksmuseum']),
 (z(185)+.3,z(186)+.6,['Cornelis van Aerssen van Sommelsdijck, c. 1680','Unknown painter, Rijksmuseum']),
 (z(187)+.4,z(187)+2.5,['Land deed for Staten Island, 1657',"Copy made at the time, with the signers' marks",NY]),
 (z(188)+1.2,e(189)+.2,['Treaty of Westminster, printed in English, 1674','Early English Books, microfilm']),
 (z(190)+1.2,e(190)-.1,['Total from Alex van Stipriaan, Surinaams contrast, 1993',"Ship model 'De Witte Oliphant', 1755",'Probably modeled on a slave ship, Rijksmuseum']),
 (z(191)+1.0,z(191)+3.2,['Suriname River near Gunsi, 2016','Photo: -JvL-, Wikimedia Commons, CC BY 2.0']),
 (z(192)+1.5,z(192)+4.6,['Map of Ndyuka villages, 18th century',NA]),
 (z(191)+3.9,e(191)+.6,['Granman Otoendendoe, Maroon leader','20th-century photograph; the archive does not name his community',NA]),
 (z(192)+5.2,e(193)+.1,['Proposed peace articles, 1759, as printed in 1770','J.J. Hartsinck, '+JCB]),
 (z(194)+.8,e(194)+.3,['Proposed peace articles, 1759, as printed in 1770','J.J. Hartsinck, '+JCB]),
 (z(195)+1.0,e(195)+.1,['Kwakoe by Jozef Klas, 1963: monument to the abolition of slavery','Photo, 1975: Henk Hovinga, '+NA]),
 (z(196)+.1,z(197)+.45,['Bill of exchange from the abolition payments, 23 July 1863',RM]),
 (z(197)+2.0,e(197)+.3,['Sugar cane field, Suriname, newsreel, 1948','Polygoon-Profilti, Netherlands Institute for Sound and Vision']),
 (z(198)+.7,z(198)+2.8,['Independence of Suriname, 25 November 1975','Photo: Bert Verhoeff, Anefo, '+NA]),
 (z(198)+3.1,z(199)+.4,['Crowds in the streets at independence, Suriname, November 1975','Photo: Bert Verhoeff, Anefo, '+NA]),
 (z(200)+.8,z(200)+2.8,['The Town Hall on Dam Square, 1672','Gerrit Berckheyde, Rijksmuseum']),
 (z(201)+1.0,e(201)+.4,['New Amsterdam: reconstruction after the Castello Plan']),
 (z(202)+1.9,z(202)+7.0,['The Golden Bend in the Herengracht, 1671 to 1672','Gerrit Berckheyde, Rijksmuseum']),
]
if __name__=='__main__':
    R.sort(key=lambda q:q[0]);uit=[]
    for i,(a,b,r) in enumerate(R):
        vol=R[i+1][0]-.12 if i+1<len(R) else 768.;vor=uit[-1][1]+.12 if uit else 0.
        if b-vol>.3:print('INGEKORT %.1f s'%(b-vol),round(a,1),r[0])
        b=min(b,vol)
        if b-a<1.95:                                                                    # korte regels iets eerder en iets later, als daar ruimte voor is
            k=min(.35,max(0.,vol-b),1.95-(b-a));b+=k;k=min(.30,max(0.,a-vor),max(0.,1.95-(b-a)));a-=k
        uit.append([round(a,2),round(b,2),'bron',r])
        if b-a<1.5:print('KORT %.1f s'%(b-a),round(a,1),r[0])
    json.dump(uit,open(D+'teksten.json','w'),ensure_ascii=False,indent=0)
    with open(D+'bronregels.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['start','end','line 1','line 2','line 3'])
        for a,b,_,r in uit:w.writerow(['%d:%05.2f'%(a//60,a%60),'%d:%05.2f'%(b//60,b%60)]+r)
    print(len(uit),'bronregels, totaal',round(sum(b-a for a,b,_,_ in uit)),'s; langste regel',max(len(x) for *_,r in uit for x in r))
