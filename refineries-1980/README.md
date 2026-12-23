# Basra and Abadan burning in one spy-satellite photo, 28 September 1980

The Iran-Iraq war began on 22 September 1980. Six days in, an American KH-9 HEXAGON satellite photographed the Shatt al-Arab river on film. One frame shows dark smoke rising at the Basra refinery in Iraq and at Abadan in Iran. The film has since been declassified, and the US Geological Survey keeps it.

![The labelled photo](expected/basra-abadan.jpg)

This is the free online preview, with the contrast raised. The labels are ours.

## Check it yourself

    pip install -r requirements.txt
    python label_photo.py

It takes under a minute and needs no account. It downloads the preview from the US Geological Survey, about 4 MB, and redraws the picture. Tested on Python 3.12. Our own output is in `expected/`.

To find the frame by hand, search for `D3C1216-300815F018` in the Declass 3 collection on [EarthExplorer](https://earthexplorer.usgs.gov/).

## What was already known

The fires are not news, and neither is a photo of Abadan burning from this kind of satellite.

- The CIA's photo analysts saw it at the time. Report IAR-A257/80 describes at least two fuel fires at the Basra refinery, seen "through the heavy smoke" ([CIA-RDP80T01782R000200080001-7](https://www.cia.gov/readingroom/docs/CIA-RDP80T01782R000200080001-7.pdf)). A second report covers fires at Abadan and damaged tanks at Basra ([CIA-RDP80T01782R000200090001-6](https://www.cia.gov/readingroom/docs/CIA-RDP80T01782R000200090001-6.pdf)).
- In 2024 [The National](https://www.thenationalnews.com/news/mena/2024/11/22/satellite-images-show-historic-battles-in-the-middle-east-as-they-happened/) published a frame of Abadan burning taken on 11 October 1980.
- SpaceFromSpace shows Abadan on [11 October 1980](https://spacefromspace.com/declassified-satellite-images/abadan-khorramshahr-iran-iraq-border-19801011-d3c1216-300912a020/) and [27 February 1981](https://spacefromspace.com/declassified-satellite-images/abadan-iran-19810227-d3c1216-401383f023/).
- [UPI](https://www.upi.com/Archives/1980/09/26/Iranian-jets-bomb-Basra-Iraqi-push-set-for-Saturday/1518338788800/) reported on 26 September 1980 that jets had hit an oil plant outside Basra and that Abadan's refinery was burning.

What we add is this one frame, which shows both sides at once. We found no earlier post of it in the places listed in [SEARCHED.md](SEARCHED.md).

## How we placed the smoke

We matched rivers and runways in the preview to a modern map. The Basra smoke starts at about 30.455°N 47.665°E, at the refinery near Az Zubayr. The Abadan smoke starts at several points around 30.35 to 30.38°N, 48.26 to 48.28°E. The control points were picked by hand, so treat these as approximate. The Basra smoke also shows in a frame from the satellite's second camera, `D3C1216-300815A019`.

## Limits

- The catalogue gives the date and no time of day.
- The preview shows about 11 to 14 metres per pixel. The film is far sharper, but the Survey has no full scan of this frame online, and we did not order one.
- The photo shows smoke. It does not show who hit what, or when.
- No outside expert has checked this.

## Credits

Photo: U.S. Geological Survey. Place names: OpenStreetMap contributors. The search was done by AI agents (Claude) and checked by a second agent.
