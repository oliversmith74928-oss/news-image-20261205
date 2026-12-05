[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=bounty)
[![Rank](https://make.fun/badge/news-image-20261205/oliversmith74928-oss/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=bounty)
[![Reward](https://make.fun/badge/news-image-20261205/oliversmith74928-oss/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=bounty)

# Sum up 5 December's world news in one image

A make.fun bounty entry: a program that draws a front-page-style image
summing up the world's news of **Saturday 5 December 2026**.

`main.py` (Python standard library only) draws the image and writes it to
`$MAKEFUN_OUTPUT_DIR/entry.png` — a 1024x1024 PNG. It runs twice and both
runs write byte-identical output.

## The day's stories

- **Bitcoin crashes** — falls to $42,000, lowest since February 2024, down
  17% in a day on quantum-security fears
- **Fort Hood execution** — first US military execution since 1961
- **Reko Diq hostages** — militants storm Barrick's copper-gold mine camp
  in Pakistan
- **Gambia votes** — presidential election, cast with marbles in drums
- **Doha Forum opens** — 24th edition, 6,750 people from 126 countries
- **Beirut protests, day 5** — Hezbollah crowds clash with troops
- **Missiles hit Kyiv** — 2 killed, 11 hurt, broadcaster HQ damaged
- **Putin–Modi summit** — trade to widen beyond oil and defence
- **Strongest El Niño on record** — UN: peaks in Dec–Jan, runs into 2027

## Run it

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```
