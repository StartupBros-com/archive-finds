# V1675 Herculis erupting in February 1935

V1675 Herculis is a pair of stars about 1,200 light years away. For decades at a time it is far too faint for a small telescope, around magnitude 20. Then it erupts and becomes about a thousand times brighter for a few weeks. The one bright eruption in the records we read was found by Koichi Itagaki on 21 November 2010.

Harvard's photographic plates show it bright on 1, 6 and 7 February 1935, 75 years earlier.

![Five plates from 1935](expected/v1675her_1935.png)

The red circles mark the star's catalogued place. The pictures from 6 and 7 February at 10:00 come from one camera. Those from 1 February and 7 February at 09:39 come from a second, smaller camera, so the star is faint and blurred there and we raised the contrast more. The last picture, eleven weeks later, is empty.

## Check it yourself

    pip install -r requirements.txt
    python check_plates.py

It takes one to three minutes, needs no account, and uses only Harvard's public plate archive and a public star catalogue. Tested on Python 3.12. Our own output is in `expected/`.

## What the script measures

It lines up each plate with other stars, never with V1675 Her itself, then measures the spot at the star's place. Strength is the height of the spot over the plate's own grain.

| Plate | Middle of exposure (UT) | Strength at the star | Random empty places as strong, of 4,000 | Blue magnitude |
|---|---|---|---|---|
| AI 31990, second camera | 1 Feb 1935, 08:25 | 7.1 | 7 | about 12.6 |
| RH 6441 | 6 Feb 1935, 10:14 | 24.9 | none | about 12.5 |
| AI 32001, second camera | 7 Feb 1935, 09:39 | 7.3 | 11 | about 12.6 |
| RH 6447 | 7 Feb 1935, 10:00 | 37.8 | none | about 12.5 |
| RH 6556 | 26 Apr 1935, 06:44 | 0.8 | 2,293 | not seen; all 22 catalogue stars from 12.0 to 13.5 are |

A second agent measured the 1935 plates with its own code. It was given the plates and the position, and was not told what to expect. It found the star on the same four February plates.

That agent first gave blue magnitudes of 12.6, 13.2, 12.8 and 12.8. The 13.2, for plate RH 6441, was too faint. Its brightness scale was a straight line drawn mostly through fainter stars, and bright stars level off on this plate. With comparison stars about as bright as V1675 Her, the same data give 12.8 for both RH plates. A third measurement, by adding up the light in a small circle, gives 12.6 to 12.8 for both. Our best figure for 6 and 7 February is 12.7, give or take 0.2, with no sign of a change between the two nights. The script's quicker method gives the 12.5 in the table, which agrees within the errors.

The second camera's two plates are weaker evidence. Each has a few flaws as strong as the star's spot, so neither would be enough alone. Both have a spot in the right place, and both show every catalogue star of similar brightness.

Harvard's automatic pointing for AI 31990 is off by a quarter of a degree. We found the right line-up with a wider search over the brighter stars, and the second agent's code found the same one within a few arcseconds. The script starts near it and works out the exact line-up from the stars.

## Why we think it is this star

- The spot is at the same place on every date, so it is not an asteroid.
- On the sharper camera it is within about 2 arcseconds of where Gaia's measured motion puts V1675 Her in 1935. Other stars on the plates scatter by about the same amount. We measured this separately, and the script does not print it.
- Gaia lists no other star within 30 arcseconds.
- The brightness, about 12.7, is close to the 2010 eruption, which was found at 12.0 and was near 13.0 four days later.
- Two further plates, AC 32575 (28 February) and AX 3373 (9 March), show nothing there. They reach about magnitude 13 to 14.

## What we looked for and did not find

We found no earlier mention of a 1935 eruption in the places listed in [SEARCHED.md](SEARCHED.md).

We also ran the same kind of detector on 439 other plates taken from 1890 to 1989. 201 were good enough to use, and only February 1935 showed the star. That is a thin sample: an eruption lasting 20 days could fall between those plates about nine times in ten. So this does not say how often the star erupts.

## Limits

- The filter for the second camera was set to a width near that of its star images, after we had seen the spots. With filters from about 0.4 to 2 times that width, the spot stays stronger than at least 98 of 100 random empty places on both plates.
- The magnitudes are approximate. They compare blue-sensitive 1935 plates with modern catalogue colours.
- We do not know when the eruption began or its peak. The last earlier plate of this field is from November 1934, and we could not measure it.
- No outside expert has checked this.

## Credits

Plates: Harvard College Observatory, digitised by [DASCH](https://dasch.cfa.harvard.edu/), Digital Access to a Sky Century at Harvard, partly supported by NSF grants AST-0407380, AST-0909073 and AST-1313370. Star positions: ESA Gaia. Comparison stars: ATLAS-REFCAT2 (Tonry and others, 2018). 2010 eruption: K. Itagaki, [vsnet-alert 12414](http://ooruri.kusastro.kyoto-u.ac.jp/mailarchive/vsnet-alert/12414), and [Kato and others, 2012](https://arxiv.org/abs/1108.5252). The search and measurements were done by AI agents (Claude) and checked by a second agent, as described above.
