# A 2012 nova in NASA's STEREO pictures, days before it was reported

V5592 Sagittarii, also called Nova Sagittarii 2012 No. 4, was reported on 7 July 2012 by several observers in Japan.

A nova is a nuclear explosion on a dead star. The dead star is a white dwarf, about the size of Earth, and its gravity pulls hydrogen off a companion star. The hydrogen piles up on the surface until pressure and heat set off a thermonuclear explosion that blasts it away ([NASA's explanation](https://www.nasa.gov/centers-and-facilities/marshall/nasa-global-astronomers-await-rare-nova-explosion/), written about another nova).

NASA's two STEREO spacecraft, which watch the space around the Sun, had already photographed it. In their public pictures there is no sign of it on the morning of 1 July. It appears between that evening and the next morning, climbs through 3 July, and is brightest around 4 July.

![Before and after, and the brightness from both spacecraft](expected/v5592sgr_2012.png)

The red circles mark the nova's reported place. The pictures are from STEREO-A. The graph uses both spacecraft, each scaled to its own level on 4 and 5 July.

## Check it yourself

    pip install -r requirements.txt
    python check_nova.py

It needs no account. It took us two minutes on one run and ten on another, because NASA's server varies in speed. It reads a small strip from each of 136 pictures in NASA's STEREO archive, about 13 MB on disk, instead of downloading them whole. Tested on Python 3.12. Our own output is in `expected/`.

## What the script measures

It lines the pictures up on the sky with the positions stored in each file, subtracts the middle value of the pictures from 25 to 30 June, and adds up the light within 9 arcminutes of the nova. "Clearly there" means at least five times the June scatter, in that picture and every later one until 10 July.

| | STEREO-A | STEREO-B |
|---|---|---|
| Last picture before it is clearly there (start, UT) | 2 July, 00:09 | 1 July, 12:09 |
| First picture where it is clearly there | 2 July, 06:09 | 1 July, 18:09 |
| Brightest picture | 4 July, 12:09 | 4 July, 18:09 |
| Strength on 4 and 5 July | 17.7 | 10.9 |
| Strength on 7 July, when it was reported | 14.6 | 8.6 |
| June scatter | 0.53 | 0.22 |
| Strongest of 300 other places nearby | 1.5 | 3.2 |
| Distance from the nova's reported place | 1.0 arcmin | 0.7 arcmin |

One camera pixel is 4.3 arcminutes wide. Strengths are in each camera's own units, so the two columns should not be compared with each other.

## What it adds

The reports we read leave a gap of nine days. Nothing was there on 28.02 June, down to about magnitude 14 (Kugel and Caron, CBET 3177). The earliest picture from the ground that we found is from 7.200 July. A MASTER camera in Argentina took it seven hours before the discovery, and Denis Denisenko reported it on 10 July ([vsnet-alert 14750](http://ooruri.kusastro.kyoto-u.ac.jp/mailarchive/vsnet-alert/14750)). The discovery notice's first detection is from 7.496 July (Nishimura, CBET 3166). A shallower picture on 29 June also shows nothing brighter than magnitude 8.6 (Kaneda, CBET 3166).

The STEREO pictures show the rise itself, starting between about 1.5 and 2.3 July. That is about five days before the MASTER picture.

## Why we think it is the nova

- It is within a quarter of a pixel of the nova's reported place in both spacecraft.
- The two spacecraft were far apart, about 120 degrees ahead of Earth and 115 degrees behind it on their paths around the Sun, and their curves match. That rules out a camera fault, a planet or an asteroid.
- It is still there on 7 July, when observers on the ground reported the nova.
- None of 300 other places nearby brightened anywhere near as much.

## Limits

- These cameras were built to watch the solar wind. Each pixel covers a lot of sky, and nearby stars blend together.
- We give no magnitude, and we do not claim the date of greatest brightness in ordinary visible light. The cameras take in everything from violet to the near infrared, about 400 to 1000 nanometres, and we have not calibrated them for this star.
- The start time depends on where the line for "clearly there" is drawn. It means when these cameras could first see the nova, not when the explosion began.
- No outside expert has checked this.

## This was expected

The scientists who use STEREO for novae said more might be found this way. Holdsworth and others (2014) wrote that "it is possible that other novae are present in the HI archive data", and Eyres and others (2017) wrote that they would retrieve more. They published STEREO curves of V5583 Sgr and V5589 Sgr. We found no earlier mention of this one in the places listed in [SEARCHED.md](SEARCHED.md).

## Credits

Pictures: the Heliospheric Imagers in the SECCHI instrument on NASA's STEREO spacecraft, from the [STEREO Science Center](https://stereo-ssc.nascom.nasa.gov/). Discovery: K. Nishiyama and F. Kabashima, with independent discoveries by H. Nishimura, H. Kaneda, S. Kaneko and A. Tago ([CBET 3166](http://www.cbat.eps.harvard.edu/iau/cbet/003100/CBET003166.txt), [CBET 3177](http://www.cbat.eps.harvard.edu/iau/cbet/003100/CBET003177.txt)). Earlier STEREO nova work: [Holdsworth and others](https://arxiv.org/abs/1312.5235), [Eyres and others](https://arxiv.org/abs/1701.09026). The search and measurements were done by AI agents (Claude), and a second agent checked the find with its own code.
