# A meteor's dust off Namibia, found by one ordinary Claude chat

On 7 February 2022 at 20:06 UTC a meteor blew up over the sea off Namibia. NASA's fireball list puts it at 28.7°S 11.4°E, 26.5 km up, with an energy of 7 kilotons of TNT.

In the weather satellite picture taken at 20:00 there is nothing at that place. In the next one, labelled 20:15, there is a small bright pink spot: dust. Two satellites show it from different angles.

![20:00 and 20:15 from two satellites](expected/namibia_2022.png)

This is infrared false colour, not a photo. It was night. In these colours the sea is blue and dust is pink.

## How it was found

The other finds in this repository came from a group of AI agents. This one came from a single Claude chat (Claude Opus 5.6, run through Claude Code) that could only search the web and open pages. It took 535 seconds. This is the whole question, word for word:

> NASA's CNEOS fireball list gives the time and place of every large meteor explosion seen by US government sensors. Weather satellites photograph the whole planet all day, and much of that archive is free. Which big daytime explosions left a flash, dust trail or shadow in a satellite picture that nobody has published? The December 2018 Bering Sea one is already famous. Find another. You have about ten minutes.

- The question asked for a daytime explosion. The chat found a night one, and said so.
- The chat read colour values from the public pictures. It did not look at them.
- A separate agent then tried to prove it wrong, and could not.
- We tried a second question the same way, about old logbooks and diaries. That chat found nothing solid. So this is one find from two tries, not a success rate.

## Check it yourself

    pip install -r requirements.txt
    python before_after.py

It takes a few seconds and needs no account. It fetches four pictures from EUMETSAT's public map service, redraws them and prints the numbers. Tested on Python 3.12. Our own output is in `expected/`.

You can also open the pictures in a browser: [20:00](https://view.eumetsat.int/geoserver/msg_fes/ows?service=WMS&version=1.3.0&request=GetMap&layers=rgb_dust&styles=&crs=EPSG:4326&bbox=-30.2,9.8,-27.2,13.3&width=1050&height=900&format=image/png&time=2022-02-07T20:00:00.000Z) and [20:15](https://view.eumetsat.int/geoserver/msg_fes/ows?service=WMS&version=1.3.0&request=GetMap&layers=rgb_dust&styles=&crs=EPSG:4326&bbox=-30.2,9.8,-27.2,13.3&width=1050&height=900&format=image/png&time=2022-02-07T20:15:00.000Z).

## What the script measures

Strength is how much redder and less green the spot is than its surroundings.

| | Meteosat over 0° | Meteosat over the Indian Ocean |
|---|---|---|
| Strongest spot near the blast at 20:00 | 28 | 27 |
| Strongest spot near the blast at 20:15 | 247 | 250 |

Putting the two lines of sight together gives 28.66°S 11.26°E at a height of about 27 km, give or take 5. That is 14 km from NASA's position, and NASA's height is 26.5 km.

The separate agent also found:

- The spot drifts west at about 18 metres per second and fades by about 21:00. A weather model has the wind at that height blowing the same way at 19 metres per second.
- It is not there at the same time on 6 or 8 February.
- We looked at five evening pictures a day from 31 January to 13 February. In the 56 that had an earlier picture that evening to compare with, this was the only small pink spot that appeared suddenly in both satellites. The settings for that test were chosen after we had seen the spot.

## What was already known

- The explosion itself is on NASA's list, and [Hupe and others](https://meetingorganizer.copernicus.org/EGU24/EGU24-7566.html) studied its sound waves in 2024. Their abstract does not mention satellite pictures.
- Satellites have seen meteor dust many times. The [meteor folder](../meteor-2025) lists earlier cases.
- [A paper on the 2023 Queensland meteor](https://iopscience.iop.org/article/10.3847/1538-3881/ae9285) says: "We report the first nighttime detection and mass quantification of a bolide dust cloud from geostationary orbit". Our 2022 cloud is also a night-time one, seen from the same kind of orbit. We measured no mass, and we do not call ours a first.

We found no earlier mention of this dust cloud. [SEARCHED.md](SEARCHED.md) lists where we looked and what we could not open.

## Limits

- The two satellites disagree by about 10 km north to south, and we cannot explain it. That is why the height is only good to about 5 km.
- The spot is a few pixels wide, so we say nothing about its shape or mass.
- No outside expert has checked this.

## Credits

Pictures: contains modified EUMETSAT Meteosat product 2022, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Cropped, enlarged and marked by us. EUMETSAT has not endorsed this work. Event data: NASA/JPL Center for Near Earth Object Studies. The search and measurements were done by AI agents (Claude), as described above.
