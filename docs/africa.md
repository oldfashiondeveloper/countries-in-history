# African historical geography

The supplement maps 84 dated cores across 72 names, including earlier or corrected phases for Kongo, Lunda and Merina. A core is the best-supported part of a kingdom or federation. Its perimeter is a modern illustration of a historical region, drawn for the globe at regional scale. The sources establish names, centers, approximate periods and geographical context. They do not supply surveyed boundaries for these polygons.

## Reading the map

- The ring coordinates in `scripts/correct_africa.py` are original estimates based on named centers, river basins, uplands and adjacent regions. The script dissolves the atlas land layer before clipping the coasts and large lakes. It does not take a modern country's outline as a historical state's extent.
- Dates are inclusive. Rounded dates stand for approximate phases of documented control. Endpoints sometimes reflect the first year of the next atlas layer. Royal families, ritual authority and local governments often continued after these transitions.
- The unit of comparison is a territorial court or political center. Vassalage could coexist with local rule. Trade routes, archaeological findspots, languages and the distribution of ethnic groups do not alone establish territorial rule. Blank land has unresolved assignment. It may have supported other states or communities.
- Geographic alternatives with weak documentation are left out. For example, the records do not draw the legendary boundaries of Kitara or place a large territorial empire around each Swahili port. A point outside a polygon cannot by itself disprove political influence.
- The northern Ethiopian inscriptional polity Dʿmt is separate from medieval Damot. Their names may look similar in some languages. The Kingdom of Benin was centered at Benin City in present-day Nigeria, distinct from the present Republic of Benin to the west.

## Cross-checks and residual uncertainty

The [ChronoAtlas Kongo lesson](https://chronoatlas.nl/classroom/lesson/kongo-kingdom-afonso) asks readers to locate Congo in 1530 and follow its label to 1880. The label is a useful comparison at regional scale. A continuous name alone cannot establish uninterrupted centralized control. [ChronoAtlas describes incomplete coverage](https://chronoatlas.nl/tos) and credits its underlying historical basemaps. This comparison used public-facing text only. It did not import coordinates, trace outlines or infer an undocumented visual convention for uncertain regions. [Omniatlas’s regional guidance](https://omniatlas-1598b.kxcdn.com/maps/sub-saharan-africa/18980919/info/) distinguishes internationally recognized borders and control and cautions against interpreting these maps as evidence for territorial claims.

The starting atlas placed the Lunda kingdom over almost the same lower-Congo polygon as earlier Kongo. In 1750, the starting atlas assigned Mbanza Kongo to Lunda and left Musumba empty. [South African History Online](https://sahistory.org.za/article/kingdom-kongo-1390-1914) discusses Kongo's civil war and later monarchy. [The Metropolitan Museum of Art](https://www.metmuseum.org/fr/essays/kingdoms-of-the-savanna-the-luba-and-lunda-empires) places Luba and Lunda in the central interior. We leave the fragmented phase of Kongo after the existing 1669 frame open until 1709, restore a smaller court around Mbanza Kongo and place Lunda around the upper Kasai and Lulua. This does not resolve the individual civil-war factions.

Dated corrections supersede only the specifically named older atlas overlay. Examples include the court of Dahomey within the broad Oyo tributary sphere, and the Edo core before the 1897 occupation of Benin City. Elsewhere, the module subtracts existing occupations, divides intervals where a neighboring outline changes, and coalesces equal adjacent results. The largest remaining contiguous land parcel is shown. This simplifies offshore islands and can understate the extent of dispersed polities.

## Reproducible probes and sources

Every row below gives a representative point inside the final shape for its entire interval. Coordinates are longitude and latitude in decimal degrees. A point tests the illustrated core and is not necessarily an excavated capital. On the supplied atlas snapshot the checks covered every interval, validated all output polygons and found no simultaneous overlap above 0.00001 square degrees for the listed polities. A comparison against another base revision should repeat these tests.

| Polity | Years | Probe | Geographic and chronological basis |
| --- | --- | --- | --- |
| Kingdom of Kerma | 2300 BCE–1501 BCE | 30.42, 19.6 | Middle Nile corridor around Kerma and the Dongola reach. The start is later than the earliest urban settlement. [1][src1], [2][src2], [3][src3] |
| Dʿmt | 750 BCE–550 BCE | 39.02, 14.28 | Yeha and adjacent highland sites. Chronology and the reach of the rulers named in inscriptions remain uncertain. [4][src4], [5][src5] |
| Garamantian Kingdom | 400 BCE–500 | 13.1, 26.54 | Garama, Wadi al-Ajal and the Fezzan oasis belt. Trans-Saharan caravan routes are excluded. [6][src6], [7][src7] |
| Kingdom of Benin | 1300–1449 | 5.63, 6.34 | Early Edo capital and its immediate hinterland. [8][src8], [9][src9], [10][src10] |
| Kingdom of Benin | 1450–1896 | 5.63, 6.34 | Expanded Edo heartland. The British expedition took the capital in 1897. Long-distance dependencies are omitted. The inherited British Gold Coast overlay is clipped from the surviving Edo core. [8][src8], [9][src9], [10][src10] |
| Kingdom of Ife | 1100–1599 | 4.54, 7.48 | Ile-Ife and surrounding settlements during the best documented period of court production. [11][src11], [12][src12] |
| Kingdom of Dahomey | 1625–1723 | 1.99, 7.18 | Early Abomey plateau. [13][src13], [14][src14] |
| Kingdom of Allada | 1550–1723 | 2.15, 6.67 | Ardra court near Allada, taken by Agaja in 1724. [15][src15], [16][src16] |
| Kingdom of Whydah | 1650–1726 | 2.09, 6.37 | Ouidah and Savi on the coast before the 1727 conquest. [15][src15], [17][src17] |
| Kingdom of Dahomey | 1724–1726 | 1.99, 7.18 | The intervening period after Allada and before Whydah. [15][src15], [14][src14] |
| Kingdom of Dahomey | 1727–1893 | 1.99, 7.18 | Abomey with a southern outlet at Ouidah. Dahomey retained its separate royal court while paying tribute to Oyo. [13][src13], [15][src15], [14][src14] |
| Jolof Empire | 1450–1548 | -15.42, 15.41 | Interior Wolof federation before the breakaway of Cayor. The start represents its later autonomous phase. [18][src18], [19][src19], [20][src20] |
| Kingdom of Jolof | 1549–1889 | -15.42, 15.41 | Smaller inland kingdom following the breakup of the federation. [19][src19], [21][src21] |
| Kingdom of Cayor | 1549–1885 | -16.58, 15.12 | Cayor between the coastal dunes and the inland Jolof court, until the fall of Lat Dior. [19][src19], [22][src22] |
| Kaabu Empire | 1537–1866 | -14.3, 12.15 | Upper Casamance and inland Gabu, represented after the break with Mali and before Kansala fell. [23][src23], [24][src24] |
| Kingdom of Kano | 1100–1804 | 8.52, 12 | Walled Kano and surrounding settlements, ending at the atlas transition to Sokoto. [25][src25], [26][src26], [27][src27] |
| Kingdom of Katsina | 1400–1804 | 7.6, 13 | Central Katsina in the Hausa city-state era. [25][src25], [28][src28] |
| Kingdom of Zazzau | 1450–1804 | 7.72, 11.09 | Hausa state around Zaria. Expansion claimed in later traditions is excluded. [25][src25], [29][src29] |
| Kingdom of Gobir | 1700–1804 | 6.1, 13.7 | Late Gobir core north of the Rima near Alkalawa and the Maradi route. [25][src25], [30][src30] |
| Sultanate of Bagirmi | 1568–1892 | 16.15, 11.4 | Massenya and the Chari basin east of the river. Tributary periods retain the local sultanate. [31][src31], [32][src32], [33][src33] |
| Kingdom of Wagadugu | 1500–1895 | -1.52, 12.37 | Central Mossi plateau around Ouagadougou. Separate northern court shown at Yatenga. [34][src34], [35][src35], [36][src36] |
| Kingdom of Yatenga | 1550–1895 | -2.41, 13.57 | Northwestern Mossi court around Ouahigouya. [34][src34], [35][src35], [36][src36] |
| Imamate of Futa Jallon | 1725–1895 | -11.33, 10.62 | Timbo and the highlands, ending with the French takeover of 1896. [37][src37], [37][src37] |
| Imamate of Futa Toro | 1776–1858 | -14.3, 16 | Middle Senegal valley. Fragmented late authority is omitted. [38][src38], [39][src39] |
| Kong Empire | 1710–1896 | -4.61, 9.15 | Kong and the trade corridor toward Bobo-Dioulasso before Samori’s sack of Kong. [40][src40], [40][src40] |
| Wassoulou Empire | 1878–1890 | -9.3, 10.38 | Early center around Kankan and Bissandugu. The court subsequently moved east. [41][src41], [42][src42] |
| Wassoulou Empire | 1892–1897 | -6.57, 8.87 | Later mobile domain in northern Côte d’Ivoire. The transitional year 1891 is left open. [41][src41], [42][src42] |
| Akwamu Empire | 1650–1729 | -0.15, 6.03 | Inland court of Akwamu before its displacement to the Volta. [43][src43], [44][src44] |
| Kingdom of Denkyira | 1600–1700 | -1.88, 6.14 | Middle Pra and Offin, before the Asante victory of 1701. [43][src43], [45][src45] |
| Sultanate of Agadez | 1450–1499 | 7.99, 16.98 | Aïr massif and Agadez before Songhai expansion. [46][src46], [47][src47] |
| Sultanate of Agadez | 1600–1899 | 7.99, 16.98 | The autonomous phase after the decline of Songhai. [46][src46], [47][src47] |
| Kingdom of Kaarta | 1753–1853 | -9.58, 15.22 | Late Bambara territory near Nioro before the conquest by Umar Tall. [48][src48], [48][src48] |
| Kingdom of Kénédougou | 1800–1897 | -5.67, 11.32 | Sikasso court and hinterland, limited to the nineteenth century. [49][src49], [50][src50] |
| Aro Confederacy | 1700–1884 | 7.87, 5.39 | Arochukwu core only. The broad network of trading communities had no single contiguous frontier. [51][src51], [52][src52] |
| Kingdom of Bamum | 1700–1889 | 10.9, 5.73 | Foumban and the Noun plateau before the colonial layer. [53][src53], [54][src54] |
| Kingdom of Kongo | 1390–1439 | 14.25, -6.27 | Early polity around Mbanza Kongo, joining the existing record in 1440. [55][src55], [56][src56] |
| Kingdom of Kongo | 1709–1884 | 14.25, -6.27 | Restored court following the civil war. After 1862 the layer represents the surviving local monarchy under Portuguese pressure. [55][src55], [56][src56] |
| Kingdom of Lunda | 1660–1749 | 22.85, -8.38 | Early Lunda heartland on the upper Kasai and Lulua around Musumba. [57][src57], [58][src58], [59][src59] |
| Kingdom of Lunda | 1750–1889 | 22.85, -8.38 | Expanded inland Lunda sphere. Kazembe is mapped separately in the Luapula valley. [57][src57], [58][src58], [59][src59] |
| Luba Empire | 1600–1888 | 26.3, -8.5 | Upemba depression and upper Lualaba. The nineteenth-century collapse was gradual. [57][src57], [60][src60], [61][src61] |
| Kuba Kingdom | 1650–1889 | 21.42, -4.75 | Kasai, Lulua and Sankuru region around the Bushong court. [62][src62], [63][src63] |
| Kingdom of Loango | 1550–1882 | 11.88, -4.66 | Kouilou basin and coastal court before the French treaty of March 1883. [64][src64], [65][src65] |
| Kingdom of Ndongo | 1500–1670 | 15.45, -9.21 | Inland Kwanza and Lucala region through the fall of Pungo Andongo. [66][src66], [67][src67], [68][src68] |
| Kingdom of Matamba | 1550–1743 | 17.63, -8.4 | Matamba west of the upper Kwango, including the court of Njinga from the 1630s. [67][src67], [69][src69] |
| Tio Kingdom | 1600–1879 | 15.91, -3.31 | Teke plateau north of Pool Malebo, before the treaty between the Makoko and de Brazza. [70][src70], [71][src71] |
| Kingdom of Bunyoro | 1550–1893 | 31.36, 1.43 | Bito kingdom east of Lake Albert. Legendary Kitara boundaries are excluded. [72][src72], [73][src73], [74][src74] |
| Kingdom of Buganda | 1600–1749 | 32.58, 0.33 | Early mainland center north of Lake Victoria. [75][src75], [76][src76] |
| Kingdom of Buganda | 1750–1893 | 32.58, 0.33 | Expansion around the northern and northwestern shore, before the 1894 protectorate. [75][src75], [76][src76] |
| Kingdom of Rwanda | 1700–1849 | 29.74, -2.35 | Central Nyiginya core with an intentionally late start. [77][src77], [78][src78] |
| Kingdom of Rwanda | 1850–1896 | 29.74, -2.35 | Expanded central plateau and Kivu side during nineteenth-century consolidation. [77][src77], [78][src78] |
| Kingdom of Burundi | 1700–1898 | 29.64, -3.27 | Central highlands around Muramvya and the royal domain. [79][src79], [80][src80] |
| Kingdom of Ankole | 1700–1893 | 30.65, -0.61 | Nkore pastoral kingdom centered on the Mbarara region. [81][src81], [82][src82] |
| Kingdom of Karagwe | 1750–1894 | 31.15, -1.6 | Kagera uplands west of Lake Victoria. [83][src83], [83][src83] |
| Kingdom of Tooro | 1830–1875 | 30.27, 0.65 | The initial breakaway kingdom, ending before Bunyoro reabsorbed it. [84][src84], [85][src85] |
| Kingdom of Tooro | 1891–1893 | 30.27, 0.65 | Restored kingdom before the protectorate. [84][src84], [85][src85] |
| Maravi Empire | 1500–1799 | 34.29, -14.23 | Chewa settlements south and west of Lake Malawi, including the upper Shire. [86][src86], [87][src87] |
| Kingdom of Kazembe | 1740–1894 | 28.73, -9.8 | Eastern Lunda court around the Luapula and southern Lake Mweru. [88][src88], [89][src89] |
| Kingdom of Mapungubwe | 1220–1299 | 29.38, -22.2 | Confluence of the Shashe and Limpopo, excluding distant trading partners. [90][src90], [91][src91] |
| Kingdom of Great Zimbabwe | 1300–1450 | 30.93, -20.27 | Plateau centered on the Great Zimbabwe monumental complex. [92][src92], [93][src93] |
| Mutapa Empire | 1450–1692 | 31.1, -16.7 | Northern plateau and Zambezi hinterland before late seventeenth-century reversals. Later titulary claims are excluded. [94][src94], [95][src95], [96][src96] |
| Kingdom of Butua | 1490–1682 | 28.38, -20.15 | Torwa heartland around Khami and the southwestern plateau. [97][src97], [98][src98] |
| Rozvi Empire | 1683–1834 | 29.43, -20.1 | Core around the former Butua territories. Later resistance continued beyond the upheavals of the 1830s. [99][src99], [100][src100], [99][src99] |
| Ndebele Kingdom | 1840–1892 | 28.59, -20.15 | Matabeleland and the Bulawayo district until the first Matabele war. [101][src101], [102][src102], [103][src103] |
| Gaza Empire | 1835–1894 | 33.87, -24.7 | Lower Limpopo regional core. The capital moved several times. [104][src104], [105][src105] |
| Basotho Kingdom | 1824–1867 | 27.67, -29.36 | Thaba Bosiu and the upper Caledon valley before British protection. [106][src106] |
| Lozi Kingdom | 1750–1837 | 23.13, -15.22 | Barotse floodplain before the Kololo conquest. [107][src107], [108][src108] |
| Kololo Kingdom | 1838–1863 | 23.13, -15.22 | Sebitwane’s upper Zambezi polity, extending downstream toward Linyanti. [107][src107] |
| Lozi Kingdom | 1864–1894 | 23.13, -15.22 | Restored Lozi monarchy on the upper Zambezi. [107][src107], [108][src108] |
| Bemba Kingdom | 1750–1894 | 31.2, -10.22 | Chitimukulu’s northern plateau core around Kasama. [109][src109] |
| Merina Kingdom | 1600–1709 | 47.52, -18.91 | Central highlands before political division. The inherited unified record resumes in 1792. [110][src110], [111][src111] |
| Kingdom of Menabe | 1650–1823 | 44.4, -20.22 | Sakalava western lowlands around the Morondava and Tsiribihina rivers. [112][src112] |
| Kingdom of Boina | 1690–1823 | 46.3, -15.78 | Northwestern Sakalava court in the lower Betsiboka region. The inherited 1824 Merina snapshot takes precedence from that year. [112][src112], [113][src113] |
| Betsimisaraka Confederation | 1712–1750 | 49.24, -18.13 | Eastern coastal alliance during the reign of Ratsimilaho. [114][src114] |
| Ajuran Sultanate | 1450–1675 | 44.5, 2.5 | Riverine power in the Jubba and Shabelle region. Claims to the whole Horn are omitted. [115][src115], [116][src116], [117][src117] |
| Geledi Sultanate | 1750–1889 | 45.12, 2.15 | Lower Shabelle domain around Afgooye, excluding coastal entrepôts. [118][src118], [119][src119] |
| Emirate of Harar | 1647–1874 | 42.13, 9.31 | Harar and its agricultural hinterland before Egyptian occupation. [120][src120], [121][src121] |
| Emirate of Harar | 1885–1886 | 42.13, 9.31 | Brief restoration between the Egyptian evacuation and the battle of Chelenqo. [120][src120], [121][src121] |
| Kingdom of Kaffa | 1390–1896 | 36.24, 7.27 | Forest kingdom south of the Gojeb around Bonga, before the Ethiopian conquest of 1897. [122][src122], [123][src123] |
| Sultanate of Shewa | 1100–1271 | 39.9, 9.72 | Approximate eastern Shewa highland margin before the existing Ethiopian layer begins. The polity survived to 1285. [124][src124], [125][src125], [126][src126] |
| Sultanate of Aussa | 1734–1895 | 41.69, 11.6 | Mudaito dynasty on the lower Awash around Asaita. [127][src127], [128][src128] |
| Kingdom of Damot | 1200–1315 | 37.2, 9.12 | Medieval polity south of the Abbay. The precise location remains debated. [129][src129], [130][src130] |
| Kingdom of Jimma | 1830–1883 | 36.83, 7.67 | Nineteenth-century Gibe state around Jiren. [131][src131], [132][src132] |
| Kingdom of Limmu-Ennarea | 1800–1885 | 36.83, 8.14 | Gibe kingdom around Saqqa in the nineteenth century. [131][src131], [133][src133] |
| Tunjur Kingdom | 1450–1599 | 24.45, 13.5 | Darfur highland center before the Keira sultans. The western reach is uncertain. [134][src134], [135][src135] |

[src1]: https://whc.unesco.org/en/tentativelists/6594/
[src2]: https://smarthistory.org/kingdom-kush-nubia-intro/
[src3]: https://en.wikipedia.org/wiki/Kerma_culture
[src4]: https://whc.unesco.org/en/tentativelists/6477
[src5]: https://en.wikipedia.org/wiki/Dʿmt
[src6]: https://archive.archaeology.org/0403/abstracts/sands.html
[src7]: https://www.cambridge.org/core/journals/antiquaries-journal/article/abs/garamantes-of-fezzan-excavations-on-zinchecra-19657/333B25FF671330EBCF809EFBBDC23260
[src8]: https://resources.metmuseum.org/resources/metpublications/pdf/Royal_Art_of_Benin_The_Perls_Collection.pdf#page=17
[src9]: https://www.metmuseum.org/art/collection/search/312291
[src10]: https://en.wikipedia.org/wiki/Kingdom_of_Benin
[src11]: https://www.metmuseum.org/pt/essays/ife-from-ca-6th-century
[src12]: https://smarthistory.org/kingdom-of-ife-sculptures-from-west-africa/
[src13]: https://whc.unesco.org/en/list/323/
[src14]: https://en.wikipedia.org/wiki/Dahomey
[src15]: https://www.cambridge.org/core/books/abs/ouidah/dahomian-conquest-of-ouidah/56386651A8A853276C32FFDE9920427B
[src16]: https://en.wikipedia.org/wiki/Kingdom_of_Ardra
[src17]: https://en.wikipedia.org/wiki/Kingdom_of_Whydah
[src18]: https://assets.cambridge.org/97805216/00798/excerpt/9780521600798_excerpt.pdf#page=8
[src19]: https://mcat.gouv.sn/history/
[src20]: https://en.wikipedia.org/wiki/Jolof_Empire
[src21]: https://en.wikipedia.org/wiki/Kingdom_of_Jolof
[src22]: https://en.wikipedia.org/wiki/Cayor
[src23]: https://www.eeas.europa.eu/sites/default/files/tourist_guide_guinea-bissau_eu_acl2018_en_web.pdf#page=100
[src24]: https://en.wikipedia.org/wiki/Kaabu
[src25]: https://www.worldhistory.org/Hausaland/
[src26]: https://whc.unesco.org/en/tentativelists/5171/
[src27]: https://en.wikipedia.org/wiki/Kingdom_of_Kano
[src28]: https://en.wikipedia.org/wiki/Kingdom_of_Katsina
[src29]: https://en.wikipedia.org/wiki/Kingdom_of_Zazzau
[src30]: https://en.wikipedia.org/wiki/Gobir
[src31]: https://tile.loc.gov/storage-services/master/frd/frdcstdy/ch/chadcountrystudy00coll/chadcountrystudy00coll.pdf#page=40
[src32]: https://www.marines.mil/portals/1/Publications/Chad%20Study_1.pdf?ver=2012-10-11-163235-690#page=35
[src33]: https://en.wikipedia.org/wiki/Sultanate_of_Bagirmi
[src34]: https://www.airuniversity.af.edu/Portals/10/AFCLC/04.%20Ready%20Airman/Field%20Guides/AFRICOM/ECFG%20Burkina%20Faso%202025-1r.pdf?timestamp=1741798257179&ver=-po6cewfQ9tylsk1dS2wGw%3D%3D#page=23
[src35]: https://ehrafworldcultures.yale.edu/cultures/fa28/summary
[src36]: https://en.wikipedia.org/wiki/Mossi_Kingdoms
[src37]: https://en.wikipedia.org/wiki/Imamate_of_Futa_Jallon
[src38]: https://www.cambridge.org/core/services/aop-cambridge-core/content/view/S0001972020000091#page=2
[src39]: https://en.wikipedia.org/wiki/Imamate_of_Futa_Toro
[src40]: https://en.wikipedia.org/wiki/Kong_Empire
[src41]: https://whfua.history.ucla.edu/units/seven/closeup/closeup751.pdf#page=14
[src42]: https://en.wikipedia.org/wiki/Samorian_State
[src43]: https://ehrafworldcultures.yale.edu/cultures/fe12/summary
[src44]: https://en.wikipedia.org/wiki/Akwamu_Empire
[src45]: https://en.wikipedia.org/wiki/Kingdom_of_Denkyira
[src46]: https://whc.unesco.org/en/list/1268/
[src47]: https://en.wikipedia.org/wiki/Sultanate_of_Agadez
[src48]: https://en.wikipedia.org/wiki/Kaarta
[src49]: https://whc.unesco.org/en/tentativelists/5443/
[src50]: https://en.wikipedia.org/wiki/Kénédougou_Kingdom
[src51]: https://not-equal.org/content/pdf/misc/Falola2007.pdf#page=81
[src52]: https://en.wikipedia.org/wiki/Aro_Confederacy
[src53]: https://blogs.loc.gov/maps/2023/02/competing-cartographies-in-cameroon/?loclr=blogmap
[src54]: https://en.wikipedia.org/wiki/Kingdom_of_Bamum
[src55]: https://sahistory.org.za/article/kingdom-kongo-1390-1914
[src56]: https://en.wikipedia.org/wiki/Kingdom_of_Kongo
[src57]: https://www.metmuseum.org/fr/essays/kingdoms-of-the-savanna-the-luba-and-lunda-empires
[src58]: https://sahistory.org.za/sites/default/files/archive-files/david_renton_david_seddon_leo_zeilig_the_congobook4you.org_.pdf#page=24
[src59]: https://en.wikipedia.org/wiki/Lunda_Empire
[src60]: https://encyclopaediaafricana.com/luba-empire/
[src61]: https://en.wikipedia.org/wiki/Luba_Empire
[src62]: https://www.metmuseum.org/essays/kingdoms-of-the-savanna-the-kuba-kingdom
[src63]: https://en.wikipedia.org/wiki/Kuba_Kingdom
[src64]: https://www.finances.gouv.cg/fr/download/file/fid/8178#page=50
[src65]: https://en.wikipedia.org/wiki/Kingdom_of_Loango
[src66]: https://upload.wikimedia.org/wikipedia/commons/3/39/Nzinga_Mbandi_Queen_of_Ndongo_and_Matamba_English.pdf#page=43
[src67]: https://tile.loc.gov/storage-services/public/gdcmassbookdig/angolacountrystu00coll_0/angolacountrystu00coll_0.pdf#page=44
[src68]: https://en.wikipedia.org/wiki/Kingdom_of_Ndongo
[src69]: https://en.wikipedia.org/wiki/Kingdom_of_Matamba
[src70]: https://api.pageplace.de/preview/DT0400.9782296266513_A24215108/preview-9782296266513_A24215108.pdf#page=31
[src71]: https://en.wikipedia.org/wiki/Tio_Kingdom
[src72]: https://www.cambridge.org/core/journals/journal-of-modern-african-studies/article/mobilising-the-past-claiming-the-future-the-bunyoro-kitara-kingdom-and-its-popular-resources-in-uganda/719AABD25D7AE2E2EC4A280873EAECE3
[src73]: https://ebooks.umu.ac.ug/librarian/books-file/East%20Africa_%20An%20Introductory%20Hi%20-%20Robert%20Maxon.pdf#page=74
[src74]: https://en.wikipedia.org/wiki/Bunyoro
[src75]: https://tile.loc.gov/storage-services/master/frd/frdcstdy/ug/ugandacountrystu00byrn_0/ugandacountrystu00byrn_0.pdf#page=40
[src76]: https://en.wikipedia.org/wiki/Buganda
[src77]: https://onlinelibrary.wiley.com/doi/abs/10.1002/9781118455074.wbeoe047
[src78]: https://en.wikipedia.org/wiki/Kingdom_of_Rwanda
[src79]: https://nru.uncst.go.ug/server/api/core/bitstreams/68d15809-a336-4cbe-ad8b-f8cbf25eb984/content#page=146
[src80]: https://en.wikipedia.org/wiki/Kingdom_of_Burundi
[src81]: https://tile.loc.gov/storage-services/service/gdc/gdcwdl/wd/l_/13/79/5/wdl_13795/wdl_13795.pdf#page=7
[src82]: https://en.wikipedia.org/wiki/Ankole
[src83]: https://en.wikipedia.org/wiki/Kingdom_of_Karagwe
[src84]: https://www.mediacentre.go.ug/press-room/a-throne-beneath-the-mountains-of-the-moon
[src85]: https://en.wikipedia.org/wiki/Tooro_Kingdom
[src86]: https://sahistory.org.za/sites/default/files/archive-files3/amy_mckenna_editor_the_history_of_southern_afrbook4you.pdf#page=40
[src87]: https://en.wikipedia.org/wiki/Maravi
[src88]: https://www.cambridge.org/core/journals/journal-of-african-history/article/abs/kazembe-and-the-portuguese-17981832/BA807961A368AE599A512918AAB83683
[src89]: https://en.wikipedia.org/wiki/Kazembe
[src90]: https://whc.unesco.org/en/list/1099
[src91]: https://en.wikipedia.org/wiki/Kingdom_of_Mapungubwe
[src92]: https://whc.unesco.org/en/list/364
[src93]: https://en.wikipedia.org/wiki/Kingdom_of_Great_Zimbabwe
[src94]: https://sahistory.org.za/sites/default/files/archive-files/jacob_chikuhwa_a_crisis_of_governance_zimbabwe_book4you.pdf#page=23
[src95]: https://sahistory.org.za/sites/default/files/archive-files3/amy_mckenna_editor_the_history_of_southern_afrbook4you.pdf#page=33
[src96]: https://en.wikipedia.org/wiki/Mutapa_Empire
[src97]: https://sahistory.org.za/place/zimbabwe
[src98]: https://en.wikipedia.org/wiki/Kingdom_of_Butua
[src99]: https://en.wikipedia.org/wiki/Rozvi_Empire
[src100]: https://repository.up.ac.za/server/api/core/bitstreams/6716077c-51f5-40d9-8beb-e187d8f702f0/content#page=75
[src101]: https://sahistory.org.za/article/matabele-wars-1836-1896
[src102]: https://www.worldhistory.org/Matabeleland/
[src103]: https://en.wikipedia.org/wiki/Mthwakazi
[src104]: https://ieda.gov.mz/site/wp-content/uploads/2022/06/Historia6-2o-Ciclo.pdf#page=93
[src105]: https://en.wikipedia.org/wiki/Gaza_Empire
[src106]: https://sahistory.org.za/article/basotho-wars-1858-1868
[src107]: https://academic.oup.com/edited-volume/61663/chapter-abstract/553407800
[src108]: https://en.wikipedia.org/wiki/Lozi_kingdom
[src109]: https://www.cambridge.org/core/journals/journal-of-african-history/article/abs/chronology-of-the-bemba-ne-zambia1/DE8494F978679D0EC141C491D6B67317
[src110]: https://fileserver-az.core.ac.uk/download/30815570.pdf#page=19
[src111]: https://en.wikipedia.org/wiki/Imerina
[src112]: https://nai.diva-portal.org/smash/get/diva2%3A275690/FULLTEXT01.pdf#page=69
[src113]: https://en.wikipedia.org/wiki/Boina_Kingdom
[src114]: https://www.eth.mpg.de/pubs/wps/pdf/mpi-eth-working-paper-0160#page=17
[src115]: https://tile.loc.gov/storage-services/master/frd/frdcstdy/so/somaliacountryst00metz_0/somaliacountryst00metz_0.pdf#page=51
[src116]: https://arcadia.sba.uniroma3.it/bitstream/2307/4110/1/A%20modern%20history%20of%20Somalia.pdf#page=18
[src117]: https://en.wikipedia.org/wiki/Ajuran_Sultanate
[src118]: https://banadirwiki.com/wp-content/uploads/2022/03/The-Sharia-Courts-of-Mogadishu_-Beyond-African-Islam-and-Isla.pdf#page=146
[src119]: https://en.wikipedia.org/wiki/Sultanate_of_the_Geledi
[src120]: https://www.degruyterbrill.com/document/doi/10.1515/9783110645989-003/pdf?licenseType=open-access#page=2
[src121]: https://en.wikipedia.org/wiki/Emirate_of_Harar
[src122]: https://en.nabu.de/imperia/md/content/nabude/international/nabu_kafa_visitorguide.pdf#page=16
[src123]: https://en.wikipedia.org/wiki/Kingdom_of_Kaffa
[src124]: https://www.cambridge.org/core/journals/antiquity/article/archaeology-of-complexity-and-cosmopolitanism-in-medieval-ethiopia-an-introduction/4F3CD1227F4A53E7732F4DAD9BE21F30
[src125]: https://beshasha.et/wp-content/uploads/2025/01/G11-History-STB-2023-web.pdf#page=74
[src126]: https://en.wikipedia.org/wiki/Sultanate_of_Shewa
[src127]: https://anrseb.gov.et/wp-content/uploads/New_Text_Books/Grade9/G9-History-STB-2023-ANRSEB.pdf#page=186
[src128]: https://en.wikipedia.org/wiki/Sultanate_of_Aussa
[src129]: https://www.persee.fr/doc/ethio_0066-2127_2014_num_29_1_1572?pageId=T13_262
[src130]: https://en.wikipedia.org/wiki/Kingdom_of_Damot
[src131]: https://selectacademy.edu.et/wp-content/uploads/2025/01/G11-History-STB-2023-web.pdf#page=219
[src132]: https://en.wikipedia.org/wiki/Kingdom_of_Jimma
[src133]: https://en.wikipedia.org/wiki/Kingdom_of_Limmu-Ennarea
[src134]: https://www.sarpn.org/documents/d0001277/PNADC475_Darfur_Febr2005.pdf#page=31
[src135]: https://en.wikipedia.org/wiki/Tunjur_kingdom
