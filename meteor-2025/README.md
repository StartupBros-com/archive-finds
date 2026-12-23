# A meteor's dust cloud, and its shadow on the sea

On 27 March 2025 at 16:05 UTC a meteor broke up over the eastern Pacific. NASA's fireball list puts it at 14.3°N 111.5°W with an energy of 2.4 kilotons of TNT.

NOAA's weather satellites photographed the dust it left. In the GOES-16 scan about eight minutes later there is a small pale cloud, and beside it a dark spot on the water: the cloud's shadow. Neither is in the scan from 20 minutes earlier.

![Before and after, GOES-16](expected/2025-03-27_goes16_before_after.png)

The contrast is raised. In an ordinary view the shadow is hard to see.

## How big it was

These figures come from [NASA's fireball list](https://cneos.jpl.nasa.gov/fireballs/), read on 23 December 2026. NASA says the list is not complete.

- **The largest of 2025.** At 2.4 kilotons it tops the 33 events listed for that year. The next is 1.8 kilotons, on 13 March.
- **About twice a year.** The list has 37 events of 2.4 kilotons or more from 2005 to 2025, or 1.8 a year.
- **Speed:** 21.3 km per second, about 47,600 miles per hour.
- **Size:** about 44 tonnes, worked out from the energy and the speed. That makes it roughly 3 to 3.5 metres across, for rock of 3,300 down to 2,000 kg per cubic metre. This is our own estimate.
- **Place:** about 970 km (600 miles) south of Cabo San Lucas, Mexico, where it was 9:05 in the morning.
- **No warning that we know of.** It is not on [the list of asteroids found before they hit Earth](https://en.wikipedia.org/wiki/List_of_predicted_asteroid_impacts_on_Earth), which has none for 2025.

## Check it yourself

    pip install -r requirements.txt
    python rebuild.py

Tested on Python 3.12. On 3.15 the install failed, because h5py had no ready-made build for it. It takes one to three minutes. The script reads small windows of the raw files in NOAA's public archive, asks NASA for the event record, redraws the pictures and prints the numbers. No account is needed. Our own output is in `expected/`.

## What the script measures

| | |
|---|---|
| Height of the cloud, from two satellites' lines of sight | 33.3 km at 16:10, 34.3 km at 16:20 |
| How closely the two lines of sight meet | 0.2 and 0.3 km |
| Distance from NASA's position at 16:10 | 5.8 km |
| Where the sun should put the shadow at 16:10 | 14.34°N 111.92°W |
| Dark spot there, GOES-16 | none of 491 other clear-sea spots is as dark |
| Dark spot there, GOES-18 | none of 1,080 other clear-sea spots is as dark |
| Same place in the scan before the blast | ordinary sea |

NASA gives 38.1 km for the height of peak brightness. The cloud we measure is a few kilometres lower.

The clear-sea spots overlap each other, so they are a comparison, not that many independent tests.

## Three more from the same search

- **5 July 2021, 03:46 UTC, 1.8 kilotons, North Pacific.** `python rebuild.py 2021-07-05`. Japan's Himawari-8 shows a small dark puff that appears over a bright cloud deck and drifts west. GOES-17 sees it too. Height about 43 km.
- **5 August 2023, 19:54 UTC, 3.8 kilotons, eastern Pacific.** `python rebuild.py 2023-08-05`. Clear in GOES-18, faint in GOES-16. Height about 42 km from one pair of scans; two earlier measurements of ours gave 43 and 44.
- **23 October 2020, 20:51 UTC, 1.1 kilotons, western Atlantic.** `python rebuild.py 2020-10-23`. A bright streak in a single GOES-16 scan: the fireball itself, not dust.

![Himawari-8, 5 July 2021](expected/2021-07-05_himawari.png)

## What was already known

Satellites have photographed meteor dust before.

- Cuba, 1 February 2019: a debris cloud and its faint shadow, [CIMSS Satellite Blog](https://cimss.ssec.wisc.edu/satellite-blog/archives/31584).
- Bering Sea, 18 December 2018: a debris trail, [CIMSS Satellite Blog](https://cimss.ssec.wisc.edu/satellite-blog/archives/32516), and [Borovička and others](https://arxiv.org/abs/2010.13597), who describe the trail and its shadow.
- NASA already lists all four events on its [public fireball site](https://neo-bolide.ndc.nasa.gov), with their lightning-sensor flashes.

We found no earlier publication of these particular pictures. `SEARCHED.md` lists where we looked and what we could not open.

## Limits

- These are four events picked from a list. They do not say how often a meteor leaves a visible cloud.
- The cloud covers only a few pixels in the high band, so its shape and mass are not measured.
- No outside expert has checked this.

## Credits

Images: NOAA GOES-16, GOES-17 and GOES-18; Himawari-8, Japan Meteorological Agency, served by NOAA Open Data. Event data: NASA/JPL Center for Near Earth Object Studies. The search and measurements were done by AI agents (Claude) and rechecked by a separate agent with its own code.
