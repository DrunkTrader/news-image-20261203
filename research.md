# 3 December 2026: ranked world news

Research run on 4 December 2026 with the deep-research workflow: Firecrawl and Exa searches per domain, then page reads of the key sources. About 25 queries, 40 or so pages. Confidence: medium-high for the ranked stories, each backed by two or more outlets unless marked.

## How the ranking works

Stories were scored on four things, in this order: consequence, spread across regions and fields, how many independent outlets confirm it, and whether it happened on 3 December (not 2 December, not scheduled for later). The top 12 are the picture's cards, in rank order. Ranks 13 to 18 are the "Also 3 Dec" strip. The strip keeps domains the cards lack (Gaza, Sudan, US law-making, culture, courts) so no major field is missing.

| Rank | Domain | Story | Why it ranks here |
|---|---|---|---|
| 1 | Tech and markets | NSA and eight tech firms urge a faster move to post-quantum encryption; bitcoin falls to about $51K, a two-year low; cybersecurity shares jump 13% | Hit markets, security and crypto in a day; Reuters, Guardian, BBC, AP, Euronews agree |
| 2 | US politics and AI | Nvidia's Jensen Huang tells the Senate Banking Committee chips were smuggled to China | Three-hour public hearing; AP, BBC, Reuters, plus the testimony PDF |
| 3 | War: Ukraine | Russian missile hits a Kyiv shopping mall, 4 killed; 33 civilians dead in three days | Deadliest event of the day in Europe; German and UK premises damaged; AP, BBC, Reuters |
| 4 | War: Iran | IRGC says a tanker hit a sea mine in Hormuz; Senate weighs war limits in funding talks | Oil-route and US-politics link; the mine claim is Iran's own, so tagged REPORTED |
| 5 | Health | DRC Ebola: 6,162 dead of 12,484 confirmed cases | Largest Ebola outbreak in DRC history, WHO emergency; ministry figure via WAM, WHO |
| 6 | War: Middle East | Houthi missile debris hits a Riyadh tower, 4 hurt; Syrian navy chief among 4 officers killed at a Saudi base | New Saudi front; AP, AFP, Wikipedia log |
| 7 | Climate | WMO: strongest El Niño since 1950 | Global, but single-chain (BBC via Just Security), so ranked mid-table |
| 8 | Politics: Asia | India's upper house votes to expand parliament from 550 to 850 seats | Largest democracy; AP, Reuters |
| 9 | Economy | US jobless claims 181,000, lowest since 1969; Fed expected to hike on 9 Dec | Hard data; CNBC, Reuters, Labor Dept |
| 10 | Disaster | Nepal declares 3,915 flood-missing dead; toll 5,366 | AP, BBC |
| 11 | Science | Europa Clipper passes Earth on its way to Jupiter | Only major science event of the day; AP, NASA |
| 12 | Europe security | Denmark joins France's nuclear deterrence | Reuters, Just Security |
| 13-18 | Strip | Gaza troop timeline, UAE leaves Sudan Quad, Trump signs permitting law, Ethiopia presidential system, AFI honorees, Washington judge blocks trans-athlete ban | Breadth: conflict, Africa, US policy, culture, law |

## Left out, and why

- **Kim Keon Hee sentence:** a Wikipedia-log line says the Supreme Court upheld five years. A search found the court upheld four years on 19 November, so the claim conflicts. Dropped.
- **Philippines 7.8 earthquake (55 dead):** the Manila Times page is dated 3 December but reports an 8 June quake. Not 3 December news.
- **2 December, not 3 December:** Premier League midweek games, Gaia DR4 release, Epstein settlement approval, Lutnick hearing date, Nidal Hasan appeal ruling, Kalshi lawsuit.
- **Scheduled later:** Fed decision (9 Dec), BepiColombo arrival (9-10 Dec), Hasan execution (5 Dec), Congress funding deadline (11 Dec).
- **Older news:** the Supreme Court's tariff ruling was February 2026.
- **Anonymous sourcing only:** Trump weighing replacements for Hegseth (Washington Post).
- **Thin or single-outlet:** Norway's Nobel chair removal, Haiti indemnity vote, Mexican mayors' arrests, Edmundo González's return announcement, Israel coalition talks. All true to the logs, but outranked.

## Gaps

AP and Reuters article pages block direct reads, so some figures come from their syndicated copies. Wounded counts for the Kyiv strike differ (12 in AP, 26 in the Wikipedia log), so none is printed. Ebola counts keep rising: later reports show 12,550 cases and 6,209 deaths on 4 December; the picture uses the 3 December announcement. Reddit, X and YouTube were not covered.

## Sources

Reuters (3 Dec): Wall Street wrap, Huang takeaways, tech-firms encryption call. AP: Huang hearing, Kyiv mall strike, Mideast summary, Nepal floods, Europa Clipper, permitting law, news summary. BBC: Huang hearing, bitcoin low, Nepal. The Guardian: bitcoin two-year low. Euronews: bitcoin and NSA. CNBC: market close, jobless claims. WAM: Ebola toll. WHO Disease Outbreak News, 20 Nov. Al Jazeera: UAE Quad exit. AFI release. White House bill notice. Just Security Early Edition, 3 Dec. Wikipedia current events, 3 Dec. URLs are in `sources.csv`.
