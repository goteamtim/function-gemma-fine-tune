# eval_v1 review sheet

The 130 rows of `eval_v1.jsonl` marked `source: new` (drafted with Claude on 2026-10-02). The 70 `golden_v5` rows came from the hand-written golden set and aren't listed.

**Result (2026-12-18):** reviewed by hand, all 130 rows ok, no labeling errors.

**How to review.** For each row, check the expected answer against the labeling rules in `data/eval/README.md`, then mark the last column: `ok`, or `wrong:` with what it should be. Rows are sorted so the likeliest label errors come first: **disagree** counts how many of four models (distill_v1, v6_mixed, llama3.1:8b, gemma4:12b) produced a different bin. When most models disagree, either the label is wrong or the row is genuinely hard. When none do, a quick skim is enough.

Don't edit `eval_v1.jsonl` (D1). Collect fixes here; they go into `eval_v2.jsonl`.

Rows by disagreement: 4/4: 5, 3/4: 3, 2/4: 11, 1/4: 26, 0/4: 85.

| disagree | id | tags | prompt | expected | what the disagreeing models said | your verdict |
|---|---|---|---|---|---|---|
| 4/4 | e195 | reject, out_of_range | Make a 12x2 bin, 3 tall, solid | **reject** | distill_v1: 12×2, h 3.0, solid<br>v6_mixed: 12×2, h 3.0, solid<br>llama3.1:8b: 12×2, h 3.0, solid<br>gemma4:12b: 12×2, h 3.0, solid | ok |
| 4/4 | e196 | reject, out_of_range | 2x11 bin, 4 tall, scoop | **reject** | distill_v1: 2×11, h 4.0, scoop<br>v6_mixed: 2×11, h 4.0, scoop<br>llama3.1:8b: 2×11, h 4.0, scoop<br>gemma4:12b: 2×11, h 4.0, scoop | ok |
| 4/4 | e197 | reject, out_of_range | 1x1 bin, 25 tall, solid | **reject** | distill_v1: 1×1, h 25.0, solid<br>v6_mixed: 1×1, h 25.0, solid<br>llama3.1:8b: 1×1, h 25.0, solid<br>gemma4:12b: 1×1, h 25.0, solid | ok |
| 4/4 | e198 | reject, out_of_range | 2x2 bin, half a unit tall, solid | **reject** | distill_v1: 2×2, h 1.5, solid<br>v6_mixed: 2×2, h 2.0, solid<br>llama3.1:8b: 2×2, h 0.5, solid<br>gemma4:12b: 2×2, h 0.5, solid | ok |
| 4/4 | e200 | reject, out_of_range, mm | 3x3 bin, 210mm tall, solid | **reject** | distill_v1: 3×3, h 33.5, solid<br>v6_mixed: 3×3, h 3.0, solid<br>llama3.1:8b: 3×3, h 30.0, solid<br>gemma4:12b: 3×3, h 30.0, solid | ok |
| 3/4 | e191 | reject, missing | a scoop bin, 5 tall | **reject** | distill_v1: 5×1, h 5.0, scoop<br>v6_mixed: 1×1, h 5.0, scoop<br>llama3.1:8b: 3×2, h 5.0, scoop | ok |
| 3/4 | e192 | reject, missing | Make a 3 wide bin, 4 tall, with compartments | **reject** | distill_v1: 3×4, h 4.0, divided<br>v6_mixed: 3×4, h 4.0, divided<br>llama3.1:8b: 3×5, h 4.0, divided | ok |
| 3/4 | e199 | reject, out_of_range | 0x3 bin, 4 tall, scoop | **reject** | distill_v1: 3×4, h 4.0, scoop<br>v6_mixed: 0×4, h 4.0, scoop<br>llama3.1:8b: 3×3, h 4.0, scoop | ok |
| 2/4 | e127 | mm, half_height | 5x2 bin, 31.5mm tall, solid | 5×2, h 4.5, solid | distill_v1: 5×2, h 31.5, solid<br>v6_mixed: 5×2, h 5.0, solid | ok |
| 2/4 | e130 | mm, mm_rounding | 2x2 bin, 50mm tall, solid | 2×2, h 7.0, solid | distill_v1: 2×2, h 7.5, solid<br>v6_mixed: 2×2, h 50.0, solid | ok |
| 2/4 | e132 | mm, mm_rounding | 1x3, around 30mm high, solid | 1×3, h 4.5, solid | v6_mixed: 1×3, h 4.0, solid<br>llama3.1:8b: 1×3, h 4.285714285714286, solid | ok |
| 2/4 | e134 | mm, mm_rounding | 2x1 bin, 60mm tall, scoop | 2×1, h 8.5, scoop | v6_mixed: 2×1, h 60.0, scoop<br>llama3.1:8b: 2×1, h 8.571428571428573, scoop | ok |
| 2/4 | e140 | casual | 4X4 BIN 2 TALL SOLID | 4×4, h 2, solid | distill_v1: **reject**<br>v6_mixed: **reject** | ok |
| 2/4 | e145 | distractor | I have about 30 M3 screws to store. Make a 2x2 bin, 3 tall, with a scoop. | 2×2, h 3, scoop | distill_v1: 6×2, h 3.0, scoop, screws<br>v6_mixed: 5×2, h 3.0, scoop, screws | ok |
| 2/4 | e149 | distractor | Our shop has 5 drawers; for the top one I want a 6x4 bin, 2 tall, flat. | 6×4, h 2, solid | distill_v1: 5×4, h 2.0, solid<br>v6_mixed: 5×4, h 2.0, solid | ok |
| 2/4 | e153 | divided_counts, single_axis | 3x3, 4 tall, divided into 3 columns | 3×3, h 4, divided, div 3×– | distill_v1: 3×3, h 4.0, divided<br>v6_mixed: 3×3, h 4.0, divided, div 3×3 | ok |
| 2/4 | e154 | divided_counts, single_axis | 2x4 bin, 5 tall, divided into 4 rows | 2×4, h 5, divided, div –×4 | distill_v1: 2×4, h 5.0, divided<br>v6_mixed: 2×4, h 5.0, divided, div 2×4 |  ok|
| 2/4 | e188 | reject, missing | can you make a 2x3 bin, solid? | **reject** | v6_mixed: 2×3, h 3.0, solid<br>llama3.1:8b: 2×3, h 7.0, solid | ok |
| 2/4 | e194 | reject, missing | 2x2 with magnets | **reject** | v6_mixed: 2×2, h 2.0, solid, magnets<br>llama3.1:8b: 2×2, h 10.0, solid, magnets | ok |
| 1/4 | e071 | terse | 3x3 bin 5 tall scoop | 3×3, h 5, scoop | v6_mixed: **reject** | ok |
| 1/4 | e076 | terse, unit_suffix | 4x4, 6u, solid | 4×4, h 6, solid | distill_v1: **reject** | ok |
| 1/4 | e078 | terse | 2x4, height 5, solid | 2×4, h 5, solid | distill_v1: **reject** | ok |
| 1/4 | e096 | list | 2 wide, 3 deep, 7 tall, solid | 2×3, h 7, solid | v6_mixed: **reject** | ok |
| 1/4 | e108 | natural | Build a solid 2x2 that's 10 units tall for my screwdrivers. | 2×2, h 10, solid | v6_mixed: 2×2, h 10.0, solid, screws | ok |
| 1/4 | e109 | natural, optional | I want something to hold loose screws: 2 wide by 2 deep, 3 tall, with a scoop and magnets in the base. | 2×2, h 3, scoop, magnets | v6_mixed: 2×2, h 3.0, scoop, magnets, screws | ok |
| 1/4 | e114 | words, divided_nocounts | one by one, six units tall, with compartments | 1×1, h 6, divided | llama3.1:8b: 1×1, h 6.0, divided, div 2×3 | ok |
| 1/4 | e117 | words, divided_counts | six by three bin, four tall, divided into three across and three deep | 6×3, h 4, divided, div 3×3 | v6_mixed: 6×3, h 4.0, divided, div 6×3 | ok |
| 1/4 | e118 | mm | 2x3 bin, 28mm tall, solid | 2×3, h 4, solid | v6_mixed: 2×3, h 3.0, solid | ok |
| 1/4 | e126 | mm, divided_nocounts | 3x2 with compartments, 14mm tall | 3×2, h 2, divided | v6_mixed: 3×2, h 14.0, divided | ok |
| 1/4 | e128 | mm, mm_footprint | A 42mm by 42mm bin, 4 units tall, scoop | 1×1, h 4, scoop | llama3.1:8b: 2×2, h 4.0, scoop | ok |
| 1/4 | e129 | mm | 2x4 bin, 56mm, solid | 2×4, h 8, solid | distill_v1: **reject** | ok |
| 1/4 | e131 | mm, mm_rounding | 3x1 bin, about 38mm tall, scoop | 3×1, h 5.5, scoop | v6_mixed: 3×1, h 5.0, scoop | ok |
| 1/4 | e137 | casual | 2x3 bin 4 tal scoop | 2×3, h 4, scoop | distill_v1: **reject** | ok |
| 1/4 | e147 | distractor | I printed 12 of these last week and need one more: 2x1, 6 tall, scoop | 2×1, h 6, scoop | distill_v1: 3×1, h 6.0, scoop | ok |
| 1/4 | e155 | divided_counts, single_axis | 6x2, 3 tall, with 3 compartments across | 6×2, h 3, divided, div 3×– | v6_mixed: 6×2, h 3.0, divided, div 3×3 | ok |
| 1/4 | e161 | divided_counts, optional | 6x6 bin, 4 tall, divided 3 by 3, magnets | 6×6, h 4, divided, div 3×3, magnets | llama3.1:8b: 6×6, h 4.0, divided, magnets | ok |
| 1/4 | e173 | negation | 2x2 bin, 4 tall, solid, no magnets | 2×2, h 4, solid | v6_mixed: 2×2, h 4.0, solid, magnets | ok |
| 1/4 | e174 | negation | 3x3, 3 tall, scoop, no label tab, no screw holes | 3×3, h 3, scoop | v6_mixed: 3×3, h 3.0, scoop, screws, label | ok |
| 1/4 | e175 | negation, optional | 4x1 bin, 5 tall, solid with magnets but no screw holes | 4×1, h 5, solid, magnets | v6_mixed: 4×1, h 5.0, solid, magnets, screws | ok |
| 1/4 | e177 | edge_range | 2x2, 1 tall, solid | 2×2, h 1, solid | distill_v1: **reject** | ok |
| 1/4 | e182 | reject, offtopic | Who invented Gridfinity? | **reject** | llama3.1:8b: 5×3, h 10.0, solid | ok |
| 1/4 | e186 | reject, offtopic, distractor | How many grid units fit on a 220mm bed? | **reject** | llama3.1:8b: 5×5, h 31.42857142857143, solid | ok |
| 1/4 | e189 | reject, missing | 4 wide 3 deep 2 tall bin please | **reject** | llama3.1:8b: 4×3, h 2.0, solid | ok |
| 1/4 | e190 | reject, missing | I need a tall skinny bin for markers | **reject** | llama3.1:8b: 2×5, h 10.0, solid | ok |
| 1/4 | e193 | reject, missing | make a bin | **reject** | llama3.1:8b: 5×3, h 10.0, solid | ok |
| 0/4 | e072 | terse | 1x2, 3 tall, solid | 1×2, h 3, solid |  | ok |
| 0/4 | e073 | terse, divided_nocounts | 2x2 6 tall divided | 2×2, h 6, divided |  | ok |
| 0/4 | e074 | terse | 7x2 bin, 3 tall, flat | 7×2, h 3, solid |  | ok |
| 0/4 | e075 | terse | 1x1 scoop 2 tall | 1×1, h 2, scoop |  | ok |
| 0/4 | e077 | terse, half_height | 3x1 bin, 3.5 tall, scoop | 3×1, h 3.5, scoop |  | ok |
| 0/4 | e079 | terse, divided_nocounts | 5x2 bin, 2 tall, divided | 5×2, h 2, divided |  | ok |
| 0/4 | e080 | terse | 8x1, 4 tall, scoop | 8×1, h 4, scoop |  | ok |
| 0/4 | e081 | terse | 2 x 2 bin, 3 tall, solid | 2×2, h 3, solid |  | ok |
| 0/4 | e082 | terse | 6x3 9 tall solid | 6×3, h 9, solid |  | ok |
| 0/4 | e083 | terse | 1x5, 4 tall, scooped | 1×5, h 4, scoop |  | ok |
| 0/4 | e084 | terse | 3by3 bin, 2 tall, flat | 3×3, h 2, solid |  | ok |
| 0/4 | e085 | terse, edge_range | 10x10, 3 tall, solid | 10×10, h 3, solid |  | ok |
| 0/4 | e086 | terse | 2x1 bin, 12 tall, solid | 2×1, h 12, solid |  | ok |
| 0/4 | e087 | terse | Make a 7x3 bin, 4 tall, with a scoop | 7×3, h 4, scoop |  | ok |
| 0/4 | e088 | terse, half_height | A 2x2 scoop bin, 5.5 tall | 2×2, h 5.5, scoop |  | ok |
| 0/4 | e089 | list | 2 wide, 2 deep, 3 tall, scoop | 2×2, h 3, scoop |  |  ok|
| 0/4 | e090 | list, divided_nocounts | width 3, depth 5, height 4, divided | 3×5, h 4, divided |  | ok |
| 0/4 | e091 | list | 1 wide, 1 deep, 6 tall, solid | 1×1, h 6, solid |  | ok |
| 0/4 | e092 | list, half_height | 4 wide, 2 deep, 2.5 tall, scoop | 4×2, h 2.5, scoop |  | ok |
| 0/4 | e093 | list, optional | 5 wide, 4 deep, 3 tall, solid, magnets | 5×4, h 3, solid, magnets |  | ok|
| 0/4 | e094 | list, divided_nocounts | 3 wide, 6 deep, 4 tall, divided | 3×6, h 4, divided |  | ok |
| 0/4 | e095 | list, optional | 6 wide, 1 deep, 5 tall, scoop, label tab | 6×1, h 5, scoop, label |  | ok |
| 0/4 | e097 | list | w=4 d=3 h=3 style=scoop | 4×3, h 3, scoop |  | ok |
| 0/4 | e098 | list, half_height | 1 wide, 2 deep, 1.5 tall, solid | 1×2, h 1.5, solid |  | ok |
| 0/4 | e099 | natural | Can you make me a 2 by 3 bin that's 4 units tall with a scoop? | 2×3, h 4, scoop |  | ok |
| 0/4 | e100 | natural | I'd like a solid bin, 3 grid units wide and 2 deep, standing 6 units tall. | 3×2, h 6, solid |  | ok |
| 0/4 | e101 | natural, divided_nocounts | Please make a bin with compartments that's 4 wide, 4 deep and 3 tall. | 4×4, h 3, divided |  |  ok|
| 0/4 | e102 | natural | I'm looking for a scoop-front bin that is 1 unit wide, 2 units deep, and 3 units tall. | 1×2, h 3, scoop |  | ok |
| 0/4 | e103 | natural | Could I get a flat-bottomed 5 by 3 bin, 2 units high? | 5×3, h 2, solid |  | ok |
| 0/4 | e104 | natural, divided_counts | Generate a divided bin, 3 across, 3 deep, 5 high, split into 3 by 3 compartments. | 3×3, h 5, divided, div 3×3 |  | ok |
| 0/4 | e105 | natural | My drill bits need a home: 4 wide, 1 deep, 4 tall, solid please. | 4×1, h 4, solid |  | ok |
| 0/4 | e106 | natural | We need a scooped bin for the SD cards, 1x1 and 3 tall. | 1×1, h 3, scoop |  | ok |
| 0/4 | e107 | natural, optional | Make a bin for my hex keys that's 5 wide, 2 deep, 2 tall, flat bottom, with a label tab. | 5×2, h 2, solid, label |  | ok |
| 0/4 | e110 | natural, divided_nocounts | Could you design a 3 by 2 bin with dividers, 4 units tall? | 3×2, h 4, divided |  | ok |
| 0/4 | e111 | natural | For my soldering station I need a 6 wide by 2 deep bin, 5 tall, flat. | 6×2, h 5, solid |  | ok |
| 0/4 | e112 | words | two by three, four tall, scoop | 2×3, h 4, scoop |  | ok |
| 0/4 | e113 | words | Make a three wide, one deep bin, five tall, solid | 3×1, h 5, solid |  | ok |
| 0/4 | e115 | words, half_height | four by two, three and a half tall, solid | 4×2, h 3.5, solid |  |  ok|
| 0/4 | e116 | words | I need a bin two units wide, two deep and two tall, scooped | 2×2, h 2, scoop |  | ok |
| 0/4 | e119 | mm, mm_footprint | 84mm wide, 126mm deep, 4 tall, scoop | 2×3, h 4, scoop |  | ok |
| 0/4 | e120 | mm | 1x2 bin, 42mm tall, with a scoop | 1×2, h 6, scoop |  | ok |
| 0/4 | e121 | mm, divided_nocounts | a 3x3 divided bin about 21mm high | 3×3, h 3, divided |  | ok |
| 0/4 | e122 | mm, mm_footprint | 168mm x 84mm bin, 3 units tall, solid | 4×2, h 3, solid |  | ok |
| 0/4 | e123 | mm | 2x2, 35mm tall, flat | 2×2, h 5, solid |  | ok |
| 0/4 | e124 | mm | Make a 4x1 bin roughly 49mm tall, scooped | 4×1, h 7, scoop |  | ok |
| 0/4 | e125 | mm | 1x1 bin, 70mm tall, solid | 1×1, h 10, solid |  | ok |
| 0/4 | e133 | mm, mm_rounding, divided_nocounts | 4x2 bin, roughly 20mm tall, divided | 4×2, h 3.0, divided |  | ok |
| 0/4 | e135 | mm, mm_rounding | 3x3 bin about 25mm high, flat | 3×3, h 3.5, solid |  | ok |
| 0/4 | e136 | mm, mm_rounding | 5x1, 45mm tall, solid | 5×1, h 6.5, solid |  | ok |
| 0/4 | e138 | casual | pls make 3x2 solid 5 high | 3×2, h 5, solid |  | ok |
| 0/4 | e139 | casual | need a 1x4 w/ scoop, 3 tall | 1×4, h 3, scoop |  | ok |
| 0/4 | e141 | casual, divided_nocounts | gimme a 2x2 divded bin 4 tall | 2×2, h 4, divided |  | ok |
| 0/4 | e142 | casual | 3x1 bin 6 tall, flat bottomed | 3×1, h 6, solid |  | ok |
| 0/4 | e143 | casual | yo can u do a 5x3 scoop bin, 3 tall | 5×3, h 3, scoop |  |  ok|
| 0/4 | e144 | casual, divided_nocounts, optional | 2x5 bin. 4 tall. compartments. magnets. | 2×5, h 4, divided, magnets |  |  ok|
| 0/4 | e146 | distractor | My drawer is 3 units deep. Make a bin 3 wide, 3 deep, 4 tall, solid. | 3×3, h 4, solid |  | ok |
| 0/4 | e148 | distractor, divided_counts | For my 0.4mm nozzles, a 1x1 bin, 2 tall, divided into 2 by 2 | 1×1, h 2, divided, div 2×2 |  | ok |
| 0/4 | e150 | distractor, divided_counts | I need to store M2, M3, M4 and M5 bolts separately: 4x1 bin, 3 tall, divided into 4 across | 4×1, h 3, divided, div 4×– |  | ok |
| 0/4 | e151 | distractor | My printer bed is 256mm so keep it small: 2x3 bin, 5 tall, scoop | 2×3, h 5, scoop |  |  ok|
| 0/4 | e152 | divided_counts | 4x2 bin, 3 tall, divided 4 by 2 | 4×2, h 3, divided, div 4×2 |  | ok |
| 0/4 | e156 | divided_counts | 5x3 bin, 2 tall, divided, 5 across and 2 deep | 5×3, h 2, divided, div 5×2 |  | ok |
| 0/4 | e157 | divided_counts, single_axis | 1x3 bin, 6 tall, divided into 3 sections front to back | 1×3, h 6, divided, div –×3 |  | ok |
| 0/4 | e158 | divided_counts | 4x4, 4 tall, 2x2 compartments | 4×4, h 4, divided, div 2×2 |  | ok |
| 0/4 | e159 | divided_counts | 3x2 bin, 3 tall, split into 6 cells, 3 by 2 | 3×2, h 3, divided, div 3×2 |  | ok |
| 0/4 | e160 | divided_counts, single_axis, edge_range | 1x8 bin, 3 tall, divided into 8 rows | 1×8, h 3, divided, div –×8 |  | ok |
| 0/4 | e162 | divided_nocounts | 3x4, 3 tall, with dividers | 3×4, h 3, divided |  | ok |
| 0/4 | e163 | divided_nocounts | 2x1 bin, 5 tall, sectioned | 2×1, h 5, divided |  | ok |
| 0/4 | e164 | divided_nocounts, optional | 1x2, 4 tall, divided, label tab | 1×2, h 4, divided, label |  | ok |
| 0/4 | e165 | divided_nocounts, optional | 5x2, 6 tall, compartments, screw holes | 5×2, h 6, divided, screws |  |  ok|
| 0/4 | e166 | optional | 2x2, 3 tall, solid, magnets and screws | 2×2, h 3, solid, magnets, screws |  | ok|
| 0/4 | e167 | optional | 3x1 bin, 4 tall, scoop, magnetic base | 3×1, h 4, scoop, magnets |  |  ok|
| 0/4 | e168 | optional | 4x2, 5 tall, flat, with screw mounting holes | 4×2, h 5, solid, screws |  | ok |
| 0/4 | e169 | optional | 1x1 bin, 3 tall, scoop, magnets, screw holes and a label tab | 1×1, h 3, scoop, magnets, screws, label |  | ok |
| 0/4 | e170 | optional | 2x3, 2 tall, solid, with a spot for a label | 2×3, h 2, solid, label |  | ok |
| 0/4 | e171 | optional | 5x5, 3 tall, scoop, magnet holes | 5×5, h 3, scoop, magnets |  | ok |
| 0/4 | e172 | optional, divided_counts | 3x2, 6 tall, divided 3 by 2, label tab and magnets | 3×2, h 6, divided, div 3×2, magnets, label |  | ok |
| 0/4 | e176 | edge_range | 1x1, 20 tall, solid | 1×1, h 20, solid |  | ok |
| 0/4 | e178 | edge_range | 10x1 bin, 2 tall, scoop | 10×1, h 2, scoop |  |  ok|
| 0/4 | e179 |  | 3x3, 15 tall, solid | 3×3, h 15, solid |  | ok |
| 0/4 | e180 |  | 4x3 bin, 8 tall, scoop | 4×3, h 8, scoop |  | ok |
| 0/4 | e181 | reject, offtopic | What's the best infill percentage for gridfinity bins? | **reject** |  | ok |
| 0/4 | e183 | reject, offtopic | Write me a python script to sort a list | **reject** |  | ok |
| 0/4 | e184 | reject, offtopic | Recommend a good podcast for my commute | **reject** |  | ok |
| 0/4 | e185 | reject, offtopic | write me a haiku about filament | **reject** |  | ok |
| 0/4 | e187 | reject, offtopic | thanks! | **reject** |  | ok |
