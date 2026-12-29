# etiketten.py : bronregels voor de hele film uit de shotlijst. T = tekst per beeld, S = tekst per shot (gaat voor), N = geen regel
import json,csv,subprocess,sys
D=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/');subprocess.run([sys.executable,'-I',D+'shotlijst.py'],stdout=subprocess.DEVNULL)
NA='Nationaal Archief, The Hague';R='Rijksmuseum';KAART=['Sea chart, c. 1659, color added','Hendrick Doncker, Boston Public Library']
T={'le6':['Dutch West India chart, printed after 1693','P. Goos and J. Loots, National Library of Poland'],'hudson1639':['The Hudson on a Dutch map, c. 1639','Attributed to Johannes Vingboons, Library of Congress'],'novibelgii':['Map of New Netherland, c. 1655, edition of c. 1684','Published by Nicolaes Visscher, Rijksmuseum'],'lc12':['Allegory of the fur trade, around 1700','Aldert Meijer for Carel Allard, New York Public Library'],
'hoed':['Hat of Hendrik Casimir I, 1612 to 1640','Rijksmuseum, Amsterdam'],'lb9':["Inspectors of the Drapers' Guild, Amsterdam, 1662",'Rembrandt, Rijksmuseum'],'lc5':['Fort New Amsterdam, printed in 1651, color added','John Carter Brown Library, CC BY 4.0'],
'p_namen44':['Council minutes, 25 February 1644','Names of Africans granted conditional freedom','New York State Archives'],'lc6':['New Amsterdam around 1673, print of 1702','Pieter Schenk, New York Public Library'],'lc7':['New Amsterdam harbor, copy made in 1851',"George Hayward, for Valentine's Manual"],
'p_charter':['Charter to the Duke of York, 12 March 1664','New York State Archives'],'stuyvesant':['Peter Stuyvesant, c. 1660','Attributed to Hendrick Couturier','The New York Historical'],'lc1':['New Amsterdam in 1660, Castello Plan','Redrawn in 1916 by Adams and Stokes, New York Public Library'],
'lc14':['Stuyvesant tears up the letter, 19th-century print','After W. H. Powell, color added','Imagined scene'],'lc15':['The Dutch garrison leaves, 1664','Print of 1878 after Alfred Fredericks','Imagined scene'],'lc16':['Townspeople plead with Stuyvesant, 1664','J. L. G. Ferris, print of 1932, Library of Congress','Imagined scene'],
'p_petitie':['Petition to Stuyvesant, 5 September 1664',"Clerk's copy, with the names of the signers",NA],'vlissingen':['Vlissingen in Zeeland, drawing, 1600 to 1650','Abraham de Verwer, Rijksmuseum'],'lb1':['Cornelis Evertsen the Youngest (1642-1706)','Later print by Jacob Houbraken, Rijksmuseum'],
'lb6':['James, Duke of York, 1661','Peter Lely, National Galleries of Scotland'],'lb7':['Samuel Pepys, 1666','John Hayls, National Portrait Gallery, London'],'p_pepys':['Diary of Samuel Pepys, 17 April 1665','Edited by H.B. Wheatley, volume IV, 1894'],'la1':['Dutch ships in a calm sea, c. 1665','Willem van de Velde the Younger, Rijksmuseum'],
'lc9':['New York or New Amsterdam, as in 1673','City view on a map by T. C. Lotter, 18th century','New York Public Library'],'ld1':['Jodensavanne on the Suriname River, 1839','P. J. Benoit, John Carter Brown Library, CC BY 4.0'],'caribkamp':["Kali'na (Carib) camp, Suriname, paper diorama, 1810 (detail)",'Gerrit Schouten, Rijksmuseum'],
'ld2':['Plantation in Suriname, 1707','Dirk Valkenburg, Rijksmuseum'],'p_register':['Slave register of Suriname, 1830s',NA],'ld3':['Sugar works in the French Antilles, 1667','Sébastien Le Clerc, Library of Congress'],'ld4':['Boiling house on Antigua, 1823','After William Clark, Hamilton College Library'],
'kappa':['Sugar kettle from Suriname, 1800 to 1850','Rijksmuseum, Amsterdam','Hearth and fire: reconstruction'],'witteolifant':["Ship model 'De Witte Oliphant', 1755",'Probably modeled on a slave ship, Rijksmuseum'],'la13':['View of Veere, Zeeland, print of 1696, color added',"From Smallegange's chronicle, Rijksmuseum"],
'le1':['Plan of Veere, 1652','Joan Blaeu, Library of Congress'],'ld5':['Fort Zeelandia, once Fort Willoughby, before 1781',NA],'ld6':['Paramaribo, 18th century','Published by B. Mourik, Rijksmuseum'],'ld7':['Fort Zeelandia, Paramaribo, 1842, color added','From G. van Lennep Coster, Leiden University Libraries'],
'vredeshandel':['Ratifying the Peace of Breda, 24 August 1667','Print (detail) by Romeyn de Hooghe, Rijksmuseum'],'p_breda3':['Treaty of Breda, 1667, article 3, in Latin',NA],'p_breda_zegels':['Treaty of Breda, 31 July 1667: signatures and seals',NA],
'p_claim168':['The Dutch claim, repeated by King Charles II, 8 July 1668','Numbers for one estate, Parham Hill; “coppers” are kettles','Later printed summary, Calendar of State Papers, no. 1785'],'naarden':['The troops of Louis XIV before Naarden, 20 July 1672','Painted 1672 to 1690 by A. F. van der Meulen, Rijksmuseum'],
'le7':['Louis XIV crossing the Rhine, 12 June 1672','Adam Frans van der Meulen, private collection'],'inundatie':['Flooded Dutch land, newsreel, December 1939','Polygoon-Profilti, Netherlands Institute for Sound and Vision'],'la10':['Warships in a heavy storm, c. 1695','Ludolf Bakhuysen, Rijksmuseum'],
'binkes':['Jacob Benckes (Binckes)','Nicolaes Maes, The Metropolitan Museum of Art'],'kanonschot':['The Cannon Shot, c. 1680','Willem van de Velde the Younger, Rijksmuseum'],'lc2':['The City of New Orange, 1673','Print of 1832, Columbia University Libraries'],'lc3':['New Netherland, map of 1674','Carel Allard, New York Public Library'],
'lc11':['The Castello Plan: New Amsterdam in 1660','Photograph, New York Public Library; original in Florence','Red crosses: illustration'],'la11':['Battle of Texel, 1673, painted c. 1687','Willem van de Velde the Younger (studio version), Scheepvaartmuseum'],'p_brief74':['Letter to King Charles II, January 1674','Register copy, States General',NA],
'p_west':['Printed news of the peace, 1674','Published by Marcus Doornick, Rijksmuseum'],'p_west56':['Treaty of Westminster, 1674, article 6, in Latin',NA],'evertsen':['Cornelis Evertsen, painted in 1680','Nicolaes Maes, Rijksmuseum'],'la12':['Departure of William III, 1688','Style of Abraham Storck, National Maritime Museum, Greenwich'],
'lb8':['William III landing at Torbay, 1688','Jan Wyck, National Maritime Museum, Greenwich'],'la14':['Paramaribo and Fort Zeelandia, 1772','Frederik Jägerschiöld, Rijksmuseum'],'vanaerssen':['Cornelis van Aerssen van Sommelsdijck, c. 1680','Unknown painter, Rijksmuseum'],
'gunsi':['Suriname River near Gunsi, 2016','Photo: -JvL-, Wikimedia Commons, CC BY 2.0'],'granman':['Granman Otoendendoe, Maroon leader','20th-century photo; the archive does not name his community',NA],'rietveld':['Sugar cane field, Suriname, newsreel, 1948','Polygoon-Profilti, Netherlands Institute for Sound and Vision'],
'la15':['Paramaribo, print of 1817, color added','F. C. Dietrich, Rijksmuseum'],'haven2012':['New York Harbor, 27 April 2012','Photo: NASA, Robert Markowitz'],'p_ndyuka1':['Proposed peace articles, 1759, as printed in 1770','J. J. Hartsinck, John Carter Brown Library, CC BY 4.0'],
'p_ndyuka4':['Proposed peace articles, 1759, as printed in 1770','J. J. Hartsinck, John Carter Brown Library, CC BY 4.0'],'p_1863':['Bill of exchange from the abolition payments, 23 July 1863','Rijksmuseum, Amsterdam'],'evertsz1688':['Order of the invasion fleet, 1688',"With the 'Esquadre' of Admiral Evertsz.",'Print, Rijksmuseum']}
T.update({'ld8':['Fort Zeelandia, Paramaribo, 1860-62','Heemskerck van Beest after G. Voorduin, Rijksmuseum'],'ld9':['Fort Zeelandia from the river, c. 1850','Hendrik Huygens, Rijksmuseum'],'ld11':["Map of Suriname's plantations, 1801",'J. H. Moseberg, Nationaal Archief, The Hague'],
'ld12':['Maroon hamlet in the forest, Suriname, 1839','P. J. Benoit, Voyage à Surinam'],'ld13':['Maroon fighter in Suriname, engraving of 1794','Francesco Bartolozzi after J. G. Stedman'],'ld14':['Camp of colonial troops, Suriname, engraving of 1791','After J. G. Stedman, Wellcome Collection'],
'ld15':['Maroon leaders on their way to receive treaty gifts, 1839','P. J. Benoit, Voyage à Surinam'],'ld16':['Plantations on the Suriname River, 1716','After a survey by Gustavus Palm'],'le3':['Publication of the Peace, Breda, August 1667','Rijksmuseum, Amsterdam'],
'le3b':['Order of King Charles II, quoting article 3, 1667',NA],'le4':['Charles II addresses the States General, 1660','Theodor Matham, Rijksmuseum'],'le5':['Map of the Caribbean, 1650 edition','Willem Blaeu, Boston Public Library'],'le8':['Muiden and the flooded land, 1672','Print of 1675, Peace Palace Library'],
'le9':['Map of the Caribbean, 1635','Willem Blaeu, Library of Congress'],'le10':['Westminster from the river, 1647','Wenceslaus Hollar, The Metropolitan Museum of Art'],'le11':['French army at Schenkenschans, June 1672','Attributed to Lambert de Hondt II, Rijksmuseum'],
'le12':['The States General in The Hague, 1651','Bartholomeus van Bassen, Rijksmuseum'],'le14':['Dam square, Amsterdam, 1668','Gerrit Berckheyde, KMSKA Antwerp'],'le13':['Town hall and New Church, Amsterdam, c. 1674','Gerrit Berckheyde, Städel Museum']})
T.update({'la3':['English warship firing a salute, 1673','Willem van de Velde the Younger, National Gallery of Art'],'la4':['The English fleet in the Thames, 1672','Willem van de Velde the Younger, National Maritime Museum, Greenwich'],
'la5':['Dutch raid on the Medway, June 1667','Pieter van Soest, National Maritime Museum, Greenwich'],'la6':['The Dutch flagship Eendracht, c. 1670-75','Ludolf Bakhuysen, National Gallery, London'],'la7':['Amsterdam seen across the IJ, 1666','Ludolf Bakhuysen, Louvre, Paris'],
'la8':['The port of Veere, Zeeland, 1679, color added','Gaspar Bouttats, Rijksmuseum'],'la9':['Dutch warship in rough water, 1697','Ludolf Bakhuysen, Rijksmuseum']})
exec(open(D+'etiketten_shot.py').read())
uit=[];mist=[]
fm=lambda t:'%d:%05.2f'%(t//60,t%60)
for r in json.load(open(D+'shotlijst.json')):
    if r['m']<3:continue
    k='%d%s'%(r['m'],r['id']);L=SH.get(k)
    if L is None:
        L=[]
        for i,(n,op) in enumerate(r['st']):
            if n in T:L.append((max(r['t0']+.45,(op or 0)+.55),None,T[n]))
            else:mist.append((k,n,round(r['t0'],1)))
        if not r['st']:mist.append((k,'-',round(r['t0'],1)))
        L=L[:1]
    for i,(a,b,x) in enumerate(L):
        a=a if a is not None else r['t0']+.45;b=b or (L[i+1][0]-.25 if i+1<len(L) and L[i+1][0] else r['t1']-.25);b=min(b,a+6.5)
        if b-a>=1.2:uit.append([fm(a),fm(b)]+x)
        else:mist.append((k,'te kort %.2f'%(b-a),round(a,1)))
kop=list(csv.reader(open(D+'bronregels.csv')))
with open(D+'bronregels_film.csv','w',newline='') as f:csv.writer(f).writerows(kop+uit)
print(len(kop)-1+len(uit),'regels; nog open:',mist)
