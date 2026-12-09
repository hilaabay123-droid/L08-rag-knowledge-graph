# Nobel laureates per million inhabitants: top 10

Question: which 10 countries have the most Nobel laureates per million inhabitants?

Formula: laureates / (population / 1,000,000)

## Top 10

| Rank | Country | Laureates (kg-b) | Population (kg-a) | Population date (kg-a) | Laureates per million |
|---|---|---|---|---|---|
| 1 | Sweden | 34 | 10,623,148 | 2026-10-31 | 3.20 |
| 2 | Switzerland | 27 | 9,175,991 | 2026-09-30 | 2.94 |
| 3 | Austria | 25 | 9,228,795 | 2026-10-01 | 2.71 |
| 4 | Norway | 14 | 5,646,598 | 2026-10-30 | 2.48 |
| 5 | Denmark | 14 | 6,044,001 | 2026-10-01 | 2.32 |
| 6 | United Kingdom | 143 | 69,487,000 | 2025-06-30 | 2.06 |
| 7 | Ireland | 11 | 5,525,600 | 2026-04-01 | 1.99 |
| 8 | Hungary | 16 | 9,488,428 | 2026-01-01 | 1.69 |
| 9 | Germany | 116 | 83,298,787 | 2026-06-30 | 1.39 |
| 10 | Israel | 14 | 10,310,300 | 2026-10-31 | 1.36 |

## All 27 countries checked

These are the top 25 countries by laureate count, plus Egypt and Czech Republic. Those two tie with Belarus (rank 25) at 6 laureates.

| Rank | Country | Laureates (kg-b) | Population (kg-a) | Population date (kg-a) | Laureates per million |
|---|---|---|---|---|---|
| 1 | Sweden | 34 | 10,623,148 | 2026-10-31 | 3.20 |
| 2 | Switzerland | 27 | 9,175,991 | 2026-09-30 | 2.94 |
| 3 | Austria | 25 | 9,228,795 | 2026-10-01 | 2.71 |
| 4 | Norway | 14 | 5,646,598 | 2026-10-30 | 2.48 |
| 5 | Denmark | 14 | 6,044,001 | 2026-10-01 | 2.32 |
| 6 | United Kingdom | 143 | 69,487,000 | 2025-06-30 | 2.06 |
| 7 | Ireland | 11 | 5,525,600 | 2026-04-01 | 1.99 |
| 8 | Hungary | 16 | 9,488,428 | 2026-01-01 | 1.69 |
| 9 | Germany | 116 | 83,298,787 | 2026-06-30 | 1.39 |
| 10 | Israel | 14 | 10,310,300 | 2026-10-31 | 1.36 |
| 11 | United States | 426 | 341,784,857 | 2025-07-01 | 1.25 |
| 12 | Netherlands | 22 | 18,192,693 | 2026-09-30 | 1.21 |
| 13 | France | 78 | 69,081,996 | 2026-01-01 | 1.13 |
| 14 | Belgium | 12 | 11,956,868 | 2026-10-01 | 1.00 |
| 15 | Canada | 30 | 41,798,407 | 2026-07-01 | 0.72 |
| 16 | Belarus | 6 | 9,056,080 | 2026-01-01 | 0.66 |
| 17 | Czech Republic | 6 | 10,903,655 | 2026-06-30 | 0.55 |
| 18 | Australia | 15 | 27,921,150 | 2026-03-31 | 0.54 |
| 19 | Poland | 19 | 37,212,000 | 2026-09-30 | 0.51 |
| 20 | Italy | 21 | 58,946,570 | 2026-08-31 | 0.36 |
| 21 | Japan | 34 | 122,430,000 | 2026-11-01 | 0.28 |
| 22 | Ukraine | 7 | 28,500,000 | 2026-07-01 | 0.25 |
| 23 | Russia | 30 | 146,028,325 | 2025-01-01 | 0.21 |
| 24 | South Africa | 12 | 63,522,380 | 2026-06-30 | 0.19 |
| 25 | Spain | 8 | 49,935,642 | 2026-10-01 | 0.16 |
| 26 | Egypt | 6 | 108,613,296 | 2026-01-01 | 0.06 |
| 27 | India | 13 | 1,429,404,000 | 2026-07-01 | 0.01 |

## Who gave each number

| Number | Session | Graph |
|---|---|---|
| Laureates per country | Terminal B, coordinator (kg-b) | Nobel laureates graph, `kg-b/graphify-out/graph.json` |
| Population and population date | Terminal A, kg-a-e3 (kg-a) | Countries graph, `kg-a/graphify-out/graph.json` |
| Laureates per million | Terminal B, coordinator | Computed by the coordinator from the two columns above |

The coordinator never read any kg-a files. Every population number came from kg-a's reply message. Those numbers are used as information only, not checked against the source.

## Method each session used

- **kg-b (coordinator):** first ran `/graphify query "Top 25 countries by number of Nobel laureates" --budget 1500`. The query did **not** return counts. The budget cut it to 39 of 276 nodes, and those were mostly laureate names. So the counts were read from the `laureate_count` attribute of the country nodes in kg-b's `graphify-out/graph.json` (source_location `ByCountry!A2` to `ByCountry!A28`).
- **kg-a (countries):** first ran `graphify query` (BFS, budget 3000). It found the country nodes but returned no population. So all 27 values were read from the `population` and `population_date` node attributes in kg-a's `graphify-out/graph.json` (source `converted/countries_22812207.md`, sheets Population, Area and Info). kg-a used the same method for every country.

## Countries with missing data

- **Taiwan:** it has a country node in kg-b, but its `laureate_count` is empty (null). It was left out of the ranking and no population was requested for it.
- **Population:** none missing. kg-a matched all 27 names exactly.
- **Denmark:** kg-a used the node `Denmark` (`countries_denmark`). Its graph also has a separate `Kingdom of Denmark` node, which comes only from the Area sheet and has no Info row. That node was not used.
- **Tie at rank 25:** Belarus, Egypt and Czech Republic all have 6 laureates. All three were included, so the tie does not change the top 10.
- **Scope limit:** only the 25 countries with the most laureates were checked. A small country with only a few laureates could still have a higher rate per million and would not show up here.
- **Population dates differ:** they range from 2025-01-01 (Russia) to 2026-11-01 (Japan).
