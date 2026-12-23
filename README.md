# Archive finds

Public archives hold far more pictures and old papers than anyone has time to look at. We asked AI plain questions about a few of them, and these six things turned up. A second AI agent checked each one. No outside expert has checked them yet.

### The biggest space rock explosion on NASA's 2025 list, seen from space

On 27 March 2025 a rock about 3 metres across blew up over the Pacific, 600 miles south of Cabo San Lucas, with the energy of 2,400 tons of TNT. A weather satellite caught the dust cloud it left, and the cloud's shadow on the sea. [Evidence and script](meteor-2025)

![Before and after, GOES-16](meteor-2025/expected/2025-03-27_goes16_before_after.png)

### A nuclear explosion on a dead star, five days before anyone reported it

Observers in Japan reported a nova on 7 July 2012. Two NASA spacecraft that watch the space around the Sun had already caught it in the background of their pictures, about five days earlier. [Evidence and script](nova-2012)

![The nova in STEREO-A](nova-2012/expected/v5592sgr_2012.png)

### A ship stuck in floating rock, and eruptions missing from the list

In August 1917 a small ship in Tonga was stopped dead by a sea of floating volcanic rock. A bucket put over the side filled with rock and ash, and not a drop of water came in. The Smithsonian's public list of the world's eruptions shows nothing starting in Tonga that year. Old reports also have a volcano close by, Fonualei, erupting in 1915 and 1938, and the list has nothing starting there in those years either. [Evidence and script](tonga-1914-1939)

![Where the ship met the floating rock](tonga-1914-1939/expected/map.png)

### A star that erupted in February 1935

A star too faint for a backyard telescope got about a thousand times brighter for a few weeks. Its one known bright eruption was in 2010, and Harvard's old glass photographs show one 75 years earlier. [Evidence and script](star-1935)

![Harvard plates from 1935](star-1935/expected/v1675her_1935.png)

### Dust from a 2022 meteor, found by one ordinary Claude chat

A single chat with nothing but web access took nine minutes to find this one: the dust from a meteor off Namibia, caught at night by two weather satellites. The exact question is in the folder. [Evidence and script](one-chat-2022)

![Before and after, Meteosat](one-chat-2022/expected/namibia_2022.png)

### Both sides burning in one spy-satellite photo, 28 September 1980

Six days into the Iran-Iraq war, one frame shows smoke at the Basra refinery in Iraq and at Abadan in Iran. Other satellite photos of Abadan burning were already public. [Evidence and script](refineries-1980)

![Basra and Abadan](refineries-1980/expected/basra-abadan.jpg)

## Check them yourself

Each folder has a script that fetches material from the public archives and redraws our pictures. You need Python 3.12 and no accounts. The star, for example, on Mac or Linux (on Windows, activate with `venv\Scripts\activate`):

    cd star-1935
    python3 -m venv venv
    . venv/bin/activate
    pip install -r requirements.txt
    python check_plates.py

Each folder also has a `SEARCHED.md` that lists where we looked for an earlier report and what we could not open.

## Tell us we're wrong

If you know of an earlier report, or you find a mistake, please [open an issue](../../issues). We will fix it and credit you.

## Licence

The scripts are under the MIT licence. The pictures come from the archives credited in each folder, which set their own terms: Harvard's DASCH project, NASA, NOAA, the Japan Meteorological Agency, the US Geological Survey, EUMETSAT and the Internet Archive.
