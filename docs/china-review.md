# China chronology and boundary review

This review tests the [Cliopatria v0.2.2](https://github.com/Seshat-Global-History-Databank/cliopatria/releases/tag/v0.2.2) snapshot intervals and polygon membership at selected locations. [GeaCron](https://geacron.com/home-en/) is a separate comparison atlas. No coordinates, outlines or tiles were taken from it. Historical dates below come from the linked chronologies, scholarship, contemporary records and official statements. A point check establishes which source polygon contains a point. It cannot validate the rest of a frontier.

## Corrections

[correct_china.py](../scripts/correct_china.py) applies the changes below to the original non-composite POLITY records, ordered by start year and English name. All row numbers are zero-based offsets in that input, before any editorial changes. The script keeps the input intact and appends six rows. Label changes retain the original shapes. Reassigned shapes use existing Cliopatria vertices and polygon intersections. The parent build recalculates areas.

### Jin and Liu Song dynasties

The original Western Jin records continue through 425. The [Metropolitan Museum of Art chronology](https://artistproject.metmuseum.org/toah/ht/05/eac.html) distinguishes Western Jin through 316, Eastern Jin from 317 until 420, and Liu Song from 420. We split rows 1300 and 1527, label the intervening records Eastern Jin and use the Liu Song label from 421. For the shared transition year 420 the layer retains Eastern Jin. Nanjing (118.79, 32.06) was checked at each transition. The inherited outlines still generalize the northern frontiers.

### Republic of China, 1917–1929

Nine Kuomintang records include Beijing in 1917 and 1920 and combine territory under rival authorities. The [Cambridge History of China](https://www.cambridge.org/core/books/abs/cambridge-history-of-china/warlord-era-politics-and-militarism-under-the-peking-government-191628/04BADE20AB7E9D27E80A97E6DEA7DE58) describes the Beijing government and regional militarism in 1916–28. A [June 1928 diplomatic report](https://history.state.gov/historicaldocuments/frus1928v02/d173) describes the change of control in Beijing. We apply the broader state name Republic of China to these nine records. Local military control varied substantially, and the original gaps remain. These polygons cannot support a map of individual warlords.

### Xinjiang, 1938–1942

Urumqi (87.62, 43.82), Kashgar (75.99, 39.48) and Hami (93.51, 42.83) fell inside the Chinese Communist Party polygon in 1938–39 and the Soviet Union polygon in 1940–42. [Academia Sinica’s Institute of Modern History](https://www.mh.sinica.edu.tw/MHDocument/PublicationDetail/PublicationDetail_750.pdf#page=4) describes Soviet influence and Sheng Shicai’s political realignment. An [August 1942 diplomatic telegram](https://history.state.gov/historicaldocuments/frus1942China/d180) and a [follow-up memorandum](https://history.state.gov/historicaldocuments/frus1942China/d190) identify Sheng’s provincial government and its changing relations with the national government.

The corrected records show Xinjiang under Sheng Shicai as a province of the Republic of China. This five-year interval defines the repair window only. The provincial outline comes from the detached western part of row 10692. The Yan’an portion (109.49, 36.59) stays with the Chinese Communist Party. For 1940–42 we intersect that provincial outline with Soviet rows 10748, 10769 and 10789 and move only the common footprint. The three intersections are identical and cover more than 99.9999% of the reference shape in planar coordinates. This measures geometric consistency, not historical precision.

### Hong Kong, 1998–1999

The [Hong Kong Basic Law preamble](https://www.basiclaw.gov.hk/en/basiclaw/preamble.html) dates the transfer to 1 July 1997. The source keeps Hong Kong in the British Colonial Empire through 1999. We leave the mixed year 1997 as an earlier snapshot and transfer the Hong Kong component from row 11328 to the Chinese geometry of row 11391 for the two full years 1998 and 1999. The source already shows the change in 2000.

Checks cover Kowloon (114.17, 22.32), Hong Kong Island (114.19, 22.26) and Macao (113.54, 22.19) in 1996–2000. Macao remains separate until the 2000 snapshot, following its [20 December 1999 transfer](https://bo.dsaj.gov.mo/bo/i/1999/01/aviso05.asp?printer=1). These are coarse coastal shapes.

## Remaining uncertainties in the original snapshots

The following examples document the input data. Additional editorial layers can change the visible map. The [Columbia University timeline](https://afe.easia.columbia.edu/timelines/china_timeline.htm) supplies conventional dynasty dates. Some dates refer to the proclamation of a dynasty, others to consolidation or the fall of its predecessor.

| Historical event | Observation in the unedited snapshot series | Interpretation |
| --- | --- | --- |
| Qin unification, 221 BCE | Xi’an (108.95, 34.26) has the earlier Qin state label until 219 BCE. The Qin Dynasty label starts in 218 BCE. | The source distinguishes the state and dynasty late. |
| Eastern Han, 25–220 CE | Xi’an is still in Xin in 25 and Han in 221. The Han label persists in other areas through 237. | A single global relabel would conflate several successor regimes. |
| Sui founded in 581, Tang founded in 618 | At Xi’an the first Sui and Tang records start in 587 and 623. | A map start year is a sampling boundary. |
| Northern to Southern Song, 1127 | Hangzhou (120.16, 30.25) still appears under Northern Song through 1138. | The capital and the northern front both changed. Renaming the whole northern polygon would overstate southern control. |
| Yuan proclaimed in [1271](https://www.china.org.cn/english/features/China2004/106424.htm), conquest of Southern Song completed in 1279 | Beijing (116.39, 39.92) carries the Mongol Empire label until 1293. | The Mongol Empire polygon extends beyond Yuan China. A direct rename would affect other regions. |
| Ming founded at Nanjing in 1368 | Nanjing remains under Yuan until 1374. | Territory and control need a geographically specific reconstruction. |
| [Japanese expansion in Manchuria](https://history.state.gov/milestones/1921-1936/mukden-incident), 1931–32 | Shenyang (123.43, 41.80) changes from the Republic of China to the Empire of Japan in 1932. | The source groups occupied areas and the Japanese-controlled regime in Manchuria together. This supplies no evidence of lawful sovereignty. |
| [Japanese surrender and administrative takeover](https://history.state.gov/historicaldocuments/frus1945v07/d421), September 1945 | Beijing, Nanjing and Shanghai (121.46, 31.23) remain under Japan in the 1945 snapshot. | The single snapshot misses the late-year transfer. |
| [PRC proclaimed](https://history.state.gov/milestones/1945-1952/chinese-rev), 1 October 1949 | Beijing appears under the Communist Party in 1949. The PRC label first appears in 1950. | The 1949 military situation changed substantially within the year. |

## Verification

The correction module checks source identity, valid polygon output before and after rounding, and preservation of the union of each pair of transferred territories. A separate local build check confirmed unchanged input properties, city membership before and after the corrections, distinct active names and valid transitions at every start year. With only these corrections applied, the input of 11,504 records becomes 11,510 records with 1,552 distinct names and 511 start years.

## Northeast China and Korea, 1946–1947

In the original 1946 and 1947 snapshots, the Soviet polygon includes Harbin, Changchun, Shenyang, Dalian and the northern part of Korea. The United States polygon includes southern Korea. The source groups occupation areas with the occupying powers.

The [1945 agreement discussed in the diplomatic record](https://history.state.gov/historicaldocuments/frus1945v07/d541) recognized Chinese sovereignty in Manchuria. [The port and railway provisions](https://history.state.gov/historicaldocuments/frus1946v09/d497) gave the Soviet Union specific rights, including joint use of Port Arthur as a naval base. A [Soviet account](https://history.state.gov/historicaldocuments/frus1947v07/d521) dates withdrawal to 3 May 1946. Special arrangements around Port Arthur and Dalian continued. The [Korean occupation record](https://history.state.gov/historicaldocuments/frus1948v06/d776) explains the separate zones either side of the 38th parallel.

[The revision](../scripts/correct_northeast.py) assigns the connected northeastern region containing Harbin to the Republic of China for 1946–47. This represents Chinese sovereignty without reconstructing local front lines in the civil war. It uses the common geographic boundary with the 1950 Chinese polygon and the Natural Earth 1:50m river alignment in the vicinity of Heihe. The Korean zones use the common area of the 1946–47 occupation polygons and 1948 reference shapes. The map retains the wartime snapshot in 1945. From 1948 the source again distinguishes Chinese political and military control. Different annual layers capture different moments of each year.

The test suite checks eight Chinese cities in each affected year, along with Vladivostok, Pyongyang and Seoul. See also the [Qin and Three Kingdoms revisions](unification.md) and [Mongol branches](comparison.md) for other changes following the initial review.
