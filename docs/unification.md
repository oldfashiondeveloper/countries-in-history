# Unification under Qin and Western Jin

[The correction script](../scripts/correct_unification.py) adjusts two periods where the source map's intervals obscured a sequence of conquests. It uses [Cliopatria](borders.md) polygons as geographic references. The historical texts establish the sequence of events and identify places. They do not supply surveyed outlines. Years below are inclusive, and an acquisition generally appears in the year of the decisive event.

## Qin and the last Warring States

The main chronology follows Sima Qian's *Records of the Grand Historian*, especially the [Basic Annals of the First Emperor of Qin](https://ctext.org/shiji/qin-shi-huang-ben-ji/zhs), [Chronological Table of the Six States](https://ctext.org/shiji/liu-guo-nian-biao/zh) and [biographies of Bai Qi and Wang Jian](https://ctext.org/shiji/bai-qi-wang-jian-lie-zhuan/zh). Regnal years 17–26 of the king of Qin cover the conquests completed in 230–221 BCE.

| BCE | Cartographic decision |
| --- | --- |
| 247–231 | Reconstruct the interior around Han's capital Xinzheng, Wei's Daliang, Zhao's Handan and Yan's Ji. This moves Wei south of Zhao relative to the source placement. |
| 230–229 | Han falls to Qin. The state of Han here predates the imperial Han dynasty. |
| 228–227 | Handan falls after the campaign of 229–228. Zhao's core passes to Qin. A successor regime survives in the Dai basin. |
| 226 | The capture of Ji reduces Yan to a generalized Liaodong remnant. |
| 225–224 | Wei disappears after the flooding and surrender of Daliang. Chu remains through 224. |
| 223 | The defeat of Chu in the Huainan region closes its independent map interval. Dai and Liaodong remain separate. |
| 222 | The conquests of Liaodong and Dai leave the source's Qin and Qi outlines. |
| 221 | The surrender of Qi completes the sequence. The map introduces the unified Qin dynasty in this year. |

For 247–223 BCE the script takes the combined footprint of Qin, Han, Zhao, Wei, Chu and Yan at the 231 BCE reference date. It partitions that area using broad regional masks. Each step assigns the remainder to Qin after accounting for surviving states. Qi remains on its own source geometry. This preserves a common outer extent while illustrating a changing interior. Local advances, contested enclaves and the marches of individual armies are omitted.

The unified outline in 221–213 BCE comes from the source's 218 BCE reference. It may anticipate frontier operations, especially in the south. The atlas dates the Baiyue campaign separately. The [ancient conflict supplement](../scripts/china_ancient.json) and [Warring States entries](../scripts/china_warring.json) distinguish multi-year conquests from individual sieges, advances and battles. For example, the fall of Handan has a 229–228 BCE event interval and a 228 BCE map change.

## From the late Han to Western Jin

For the imperial succession, compare the [Library of Congress country study's dynastic table](https://tile.loc.gov/storage-services/master/frd/frdcstdy/ch/chinacountrystud00word/chinacountrystud00word.pdf#page=23) with Sima Guang's *Comprehensive Mirror in Aid of Governance*, especially [volume 69](https://zh.wikisource.org/wiki/%E8%B3%87%E6%B2%BB%E9%80%9A%E9%91%91/%E5%8D%B7069), [volume 78](https://zh.wikisource.org/wiki/%E8%B3%87%E6%B2%BB%E9%80%9A%E9%91%91/%E5%8D%B7078) and [volume 81](https://zh.wikisource.org/wiki/%E8%B3%87%E6%B2%BB%E9%80%9A%E9%91%91/%E5%8D%B7081).

- **215–219 CE.** The map retains the source division between Han and Sun Quan's territory. The Eastern Wu label identifies Sun Quan's administration before his imperial proclamation in 229.
- **220 CE.** Cao Wei appears in the north. The southwest retains the Han label for one transitional year to represent Liu Bei's position before he proclaimed himself emperor. The source's southern Han remnant is joined to Sun Quan's territory.
- **221–237 CE.** The southwest is labelled Shu Han. The reconstruction reuses the source's 224 reference shapes for Cao Wei and Shu Han and carries forward the adjusted Eastern Wu outline. The resulting division generalizes the changing situation around Jing Province.
- **263 and 265 CE.** The source intervals show the fall of Shu Han to Wei and Western Jin succeeding Wei. These map years compress changes that took place over several months.
- **279–280 CE.** The Jin campaign begins in 279. Eastern Wu remains on the map through that year. The fall of Jianye in 280 marks reunification, represented by bringing forward the source's 283 Western Jin outline.

[Three Kingdoms event data](../scripts/china_threekingdoms.json) include individual operations at Jiange, Mianzhu, Jiangling, Wuchang and Jianye. See the [source and location notes](china-threekingdoms.md) for dating conventions. A battle point marks an approximate locality. It cannot determine how far an army exercised authority beyond that place.
