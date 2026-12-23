# Historical border review outside China

## Method and limits

[GeaCron's published examples](https://geacron.com/assets/assets.html) identify North America in 1803, Persia in 331 BCE, Germany in 1945 and a sequence for Portugal. They supply useful comparison cases. The checks below use [Cliopatria v0.2.2](https://github.com/Seshat-Global-History-Databank/cliopatria/releases/tag/v0.2.2) geometry and the independent historical sources linked in each section. No GeaCron boundaries, tiles or graphics were copied or traced.

For each case, we selected the original records active in the year, decoded the polygons, and tested whether representative points fell inside them. Coordinates below use longitude first. Modern city names identify test locations even when a settlement had a different historical name. An interior point can reveal a wrong assignment, but cannot establish where an entire frontier ran. A blank point means the source has no polygon there.

The source uses irregular snapshots. It sometimes depicts administration or military occupation, sometimes longer-lived political units. A year has no consistent January or December cutoff. The atlas retains the original interval unless the evidence supports a specific correction. The changes in [correct_world.py](../scripts/correct_world.py) use only shapes from the same release. The code checks dates, reference locations and geometry before replacing a record.

## Corrections applied

### Alexander's empire, 331 to 324 BCE

The source put the Cairo area (31.24, 30.05) in the Ptolemaic Kingdom in 331 BCE. The second such polygon also covered Persepolis (52.89, 29.93) in 326 BCE. [The Metropolitan Museum of Art](https://artistproject.metmuseum.org/toah/ht/04/afe.html) dates Alexander's conquest of Egypt to 332 BCE and the transfer to Ptolemy to the period after Alexander's death in 323 BCE.

The atlas joins those two polygons to their respective Macedonian Empire records for 331–327 and 326–324 BCE. This preserves the external footprint. The Persian front still has a dating problem. The original 331–327 BCE snapshot keeps Babylon and Susa under the Achaemenids throughout. [Encyclopaedia Iranica](https://www.iranicaonline.org/articles/chronology-of-iranian-history-part-1/) places Gaugamela in 331 BCE, Darius III's death in 330 BCE and Alexander's eastern campaigns in 330–328 BCE. Applying the entire 326 BCE outline several years early would overstate the speed of conquest. Exact campaign frontiers remain unresolved.

### Poland and Czechoslovakia after the war

The original USSR polygon encompassed Warsaw (21.01, 52.23) in 1945–1952 and Prague (14.43, 50.08) in 1945–1946. [UN records of the founding members](https://research.un.org/en/unmembers/founders) and the [UN history of Czechoslovakia](https://www.un.org/en/about-us/member-states/czechoslovakia) establish that both countries existed separately in 1945.

The atlas reconstructs approximate areas by intersecting the source's 1953 Polish and 1947 Czechoslovak outlines with each affected Soviet polygon and removing the assigned areas from it. More than 99% of each reference footprint fits inside its source polygon. The approximation preserves the outer coverage and can miss local postwar boundary adjustments. It does not resolve the changing military situation within 1945.

### Czechoslovakia from 1969 through 1992

Prague and Bratislava (17.11, 48.15) both fell within the Soviet polygon from 1969 through 1991. The [Warsaw Pact invasion in 1968](https://history.state.gov/milestones/1961-1968/soviet-invasion-czechoslavkia) left a separate Czechoslovak state. The atlas recovers the portion of the 1968 outline contained within the Soviet polygon for each affected snapshot. The intersection covers over 99% of that outline.

The source also showed Czechia and Slovakia separately one year early. The [UN succession record](https://www.un.org/en/about-us/member-states/czechoslovakia) and [US diplomatic chronology](https://history.state.gov/countries/czech-republic) place the transition at the turn of 1992–1993. The atlas joins both polygons for 1992 and starts the successor records in 1993.

### Baltic states in 1991

The source showed Lithuania separately but placed Tallinn (24.75, 59.44) and Riga (24.11, 56.95) within the USSR through 1991. The [UN Juridical Yearbook](https://legal.un.org/unjuridicalyearbook/pdfs/english/by_volume/1991/chpIII.pdf#page=21) records the Baltic states' admission on 17 September 1991. The atlas uses the parts of the 1992 Estonian and Latvian outlines contained in the 1991 Soviet shape, each exceeding 99% of the reference area. This represents the later part of the year.

### North Macedonia and the South Caucasus

The source retained the provisional name for North Macedonia through 2024. The atlas switches the name in 2019 without altering its polygon, following the [UN record of the February 2019 change](https://www.un.org/en/node/123222).

The 1996–2024 Armenian polygon included the Khankendi/Stepanakert area (46.75, 39.82). The [UK government's Armenia country profile](https://assets.publishing.service.gov.uk/media/65b78d4e0c75e3000dd801a1/Armenia_Toponymic_Factfile.pdf#page=6) identifies Azerbaijani control of Nagorno-Karabakh by January 2024. For 2024, the atlas uses the contiguous Armenian component containing Yerevan from 1992 as a mask and assigns the eastern portion beyond it to Azerbaijan. The combined outer perimeter is preserved. This gives a regional approximation and leaves the 2023 transition year, enclave details and fine-scale demarcation unresolved.

## Further findings and limits of the unmodified layers

| Case | Observed in the atlas | Evidence and interpretation |
| --- | --- | --- |
| North America, 1803 | New Orleans (−90.07, 29.95) switches from French Louisiana to the US, but the US polygon grows by only 61,905 km². The Kansas City and Omaha test points remain blank. | The [US National Archives](https://www.archives.gov/historical-docs/louisiana-purchase-treaty) gives 828,000 square miles for the purchase, approximately 2.14 million km². The [National Park Service](https://www.nps.gov/articles/000/louisiana-territory-officially-transferred.htm) dates the transfer ceremony to December 20. The local shape substantially understates the treaty claim. A separate sourced claim layer would be preferable to extrapolating settlement or control over Indigenous lands. |
| Portugal, 1910 | Coimbra (−8.42, 40.21) falls in the Kingdom of Portugal through 1910 and in the republic in 1911. | The [Portuguese parliament](https://www.parlamento.pt/Parlamento/Paginas/republica.aspx) dates the proclamation to October 5, 1910. The source reflects the monarchy earlier that year. |
| Belgium, 1914 | Brussels (4.35, 50.84) falls in Belgium in 1914 and Germany in 1915. | [1914–1918 Online](https://encyclopedia.1914-1918-online.net/article/brussels/) documents German entry on August 20, 1914. The 1914 map cannot show the entire year's occupation sequence. |
| Java, 1942 | Jakarta (106.84, −6.21) remains in the Dutch East Indies in 1942, switching to Japan in 1943. | The [Australian War Memorial](https://www.awm.gov.au/articles/atwar/mar) dates the fall of Java to March 1942. The later source snapshot misses most of 1942's occupation. |
| Germany and Japan, 1945 | The Berlin test point (13.40, 52.52) reads as France, Hamburg as Britain, Munich as the US and Dresden as the USSR. Tokyo reads as Japan in 1945 and the US in 1946. | The [US Office of the Historian on Germany](https://history.state.gov/countries/germany) describes four occupation zones after surrender. Its [Japan history](https://history.state.gov/milestones/1945-1952/japan-reconstruction) records an Allied occupation led by the US. Occupation colors cannot establish sovereignty. The Berlin assignment and coarse sector boundaries remain unreliable. |
| Soviet Union and Yugoslavia, 1991–1992 | Kyiv and Moscow remain together through 1991. Ljubljana and Zagreb appear in Yugoslavia in 1991 and separately in 1992. | The [Soviet collapse](https://history.state.gov/milestones/1989-1992/collapse-soviet-union) culminated in December 1991. [Yugoslav dissolution](https://history.state.gov/milestones/1989-1992/breakup-yugoslavia) involved separate declaration and recognition dates. The two frames omit intermediate stages. |
| Ukraine, 2024 | Simferopol falls inside the Russian polygon and Donetsk inside the Ukrainian one. | [UN monitoring in Ukraine](https://ukraine.un.org/en/261842-russian-federation%E2%80%99s-decade-long-occupation-crimea-marked-widespread-violations) identifies Crimea as part of Ukraine under Russian occupation. A [UN map of occupied areas](https://ukraine.un.org/sites/default/files/2025-02/2024-12-31%20OHCHR%2041st%20periodic%20report%20on%20Ukraine.pdf#page=5) also shows occupation in the east. The source mixes conventions. It is unsuitable for determining either recognized sovereignty or 2024 front lines. |
| West Bank and Gaza, 2024 | The Ramallah and Gaza City test points fall within the Israeli polygon. The separate Gaza polygon is too small to represent the whole strip. | The [ICJ advisory opinion summary](https://www.un.org/unispal/en/document/summary-of-the-icj-order-icj-19jul24) addresses the Occupied Palestinian Territory, including East Jerusalem. The source polygons do not delineate these legal boundaries or track operations during 2024. |

These spot checks cannot verify every polity or year. The records support broad historical exploration. Users investigating a specific date, military front or legal boundary should consult the relevant primary and specialist sources.
