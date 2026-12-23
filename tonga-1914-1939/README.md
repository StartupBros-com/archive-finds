# A ship stuck in floating rock, and eruptions missing from the list: Tonga, 1914 to 1939

On 19 August 1917 a small ship, the *Janet*, was sailing between two islands in Tonga when floating rock stopped her dead. From high on the mast there was no water to be seen in any direction. The captain's log says:

> Putting a bucket over the side it filled with lumps of pumice and ashes. Not a drop of water entered.

Pumice is volcanic rock so full of bubbles that it floats. The captain blamed "a recent submarine eruption".

The Smithsonian Institution keeps the best-known public list of the world's eruptions. We read it on 23 December 2026. It shows no eruption starting anywhere in Tonga between October 1912 and November 1921.

Old reports also have Fonualei, a small volcanic island close by, erupting in 1914-15 and in July 1938. The list has nothing starting there between 1906 and June 1939.

![Where the ship met the floating rock, and the volcanoes nearby](expected/map.png)

## What the reports say

**1914-15, Fonualei**

- An eruption was reported to have started "at the end of December" 1914. When a steamer passed weeks later, "lava was being thrown about 300 ft in the air" ([New Zealand Herald, 1 March 1915](https://paperspast.natlib.govt.nz/newspapers/NZH19150301.2.22)).
- The steamer *Atua* went in close so her passengers could look. The volcano was "still active and emitting columns of smoke", but much calmer than a few weeks before ([New Zealand Herald, 21 June 1915](https://paperspast.natlib.govt.nz/newspapers/NZH19150621.2.60)).

**August 1917, the floating rock**

- The *Janet*'s log was printed in the [Samoanische Zeitung of 1 September 1917](https://paperspast.natlib.govt.nz/newspapers/SAMZ19170901.2.14), with a longer account in the [Auckland Star of 10 September](https://paperspast.natlib.govt.nz/newspapers/AS19170910.2.28).
- The captain put the field between 17°30' and 18°00' south, and 174°50' and 175°20' west. That is about 35 miles each way, "but it may extend much further North and South".
- There was a strong smell of sulphur, and wet ash. The stones were "not in any way water-worn and very brittle", which suggests they were fresh.
- That September pumice washed up for miles along the shore near Levuka in Fiji, about 400 miles to the west ([Evening Post, 10 October 1917](https://paperspast.natlib.govt.nz/newspapers/EP19171010.2.43)). It may be the same rock.

**1937-38, Fonualei**

- Officers of the freighter *City of Hankow* saw "bursts of flame" from Fonualei at night, 15 miles away. The crew "watched the awesome sight for hours" ([The Sun, Sydney, 14 July 1938, page 9](https://trove.nla.gov.au/newspaper/article/229136446)).
- A British naval handbook of 1944 says Fonualei was active again in late 1937, and "in violent eruption" on 8 July 1938 ([page 29](https://archive.org/details/in.ernet.dli.2015.275462/page/n49)):

![Page 29 of the 1944 handbook](expected/handbook_1944_p29.png)

**November 1939, Fonualei**

- The list has an eruption starting in June 1939, with no end date. On 18 November a small boat sheltered at the island for the night. Nobody landed, partly "because the crater was active" ([Pacific Islands Monthly, 15 January 1940](https://pacificislandsmonthly.com/articles/1940-01-15-nla.obj-315332835/089-ten-days-on-wild.html)). So it was still active five months later.

## Check it yourself

    pip install -r requirements.txt
    python check_reports.py

It takes under a minute and needs no account. Tested on Python 3.12. Our own output is in `expected/`.

The script fetches seven of the printed reports and looks for key phrases in each. It lists every eruption in Tonga that the Smithsonian's public database starts between 1910 and 1940, works out the two dates below, and draws the map.

For 1915 and 1917 it reads other New Zealand papers, because those can be fetched from [DigitalNZ](https://digitalnz.org), a public data service. Their wording differs a little from our quotes, which come from the papers linked above. Those, and the Sydney article, need a browser.

**Two dates we worked out**

- The newspapers print the day of the floating rock as Sunday 20 or 21 August 1917. The Samoan paper says the ship left on "Thursday, August 16th", and that was a Thursday. The Auckland Star prints "Thursday, August 15", which was a Wednesday. Either way, the Sunday after was the 19th.
- The Sydney paper does not give the night of the sighting. Fonualei is about 2,075 sea miles from Sydney. A ship coming straight at 12 to 14 knots and docking on 14 July would have passed it on 7 or 8 July 1938. The handbook says 8 July.

## What was already known

- Fonualei is a well-known volcano. The Smithsonian lists confirmed eruptions there in 1791, 1846, 1906, 1939, 1951 and 1957.
- [A 1921 scientific paper](https://archive.org/details/newzealandj1419181922well/page/n1465) says that after an earthquake on 26 June 1917 "a large pumice-field was observed in the open sea near the Tongan Islands". It gives no ship, position or date.
- A 1920 travel book, [Frank Coffee's *Forty Years on the Pacific*](https://en.wikisource.org/wiki/Forty_Years_On_The_Pacific/Tonga), says the steamer *Ventura* logged "a sea of pumice" off Tonga in August 1917. It gives no day or position, and we have not found that log.
- [Wikipedia's page on Fonualei](https://en.wikipedia.org/wiki/Fonualei) already mentions the July 1938 report and links to the same Sydney article.

We found no earlier list or study that has the 1914-15 eruption, or that says where and on what day the 1917 rock was met. [SEARCHED.md](SEARCHED.md) lists where we looked and what we could not open.

## Limits

- We do not know which volcano made the 1917 pumice. Nobody reported seeing an eruption. The *Janet* sighted Fonualei at 1 pm that day, and the log mentions nothing happening there.
- Both 1915 reports came through one ship, the *Atua*, and the December start is second-hand.
- July 1938 may not be a separate eruption. It could be an early start to the 1939 one. We found no report between July 1938 and June 1939 that would settle it.
- The handbook does not say where its 8 July date came from. It may be the *City of Hankow* again, so do not count them as two witnesses.
- A captain told [a Honolulu paper in February 1916](https://www.loc.gov/resource/sn82014682/1916-02-09/ed-1/?sp=6) that "the volcano of Funnu Lie, east of Fiji, was seen to be active". That is probably Fonualei, but the paper does not give the date of the sighting, and we do not rely on it.
- We have not read two books that may cover some of this, by J. J. Richard (1962) and Karl Sapper (1927).
- No outside expert has checked this.

## Credits

Newspapers: Papers Past, National Library of New Zealand, and Trove, National Library of Australia. The handbook is *Pacific Islands*, volume 3, by the UK Naval Intelligence Division, scanned by the Digital Library of India and hosted by the Internet Archive. Eruption list and volcano positions: Global Volcanism Program, Smithsonian Institution, *Volcanoes of the World*. The Smithsonian has not endorsed this work. We drew the map. The search was done by AI agents (Claude) and checked by a second agent.
