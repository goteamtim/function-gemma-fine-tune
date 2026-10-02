# eval_v1 review sheet

Generated from `eval_v1.jsonl` (the source of truth) for review. `new` rows were drafted
on 2026-10-02 and have not been reviewed yet; `golden_v5` rows come from `data/golden_examples.jsonl`.

| id | source | tags | prompt | expected |
|---|---|---|---|---|
| e001 | golden_v5 | reject, offtopic | Can you recommend a good 3D printer? | **reject** |
| e002 | golden_v5 | reject, offtopic | What filament should I use for gridfinity? | **reject** |
| e003 | golden_v5 | reject, offtopic | How do I assemble a gridfinity bin? | **reject** |
| e004 | golden_v5 | reject, offtopic | convert 42mm to inches | **reject** |
| e005 | golden_v5 | reject, missing | Make a 4 wide, 2 deep, solid bin | **reject** |
| e006 | golden_v5 | reject, missing | I want a scoop bin for my desk | **reject** |
| e007 | golden_v5 | reject, out_of_range | Build me a 15x3 bin, 4 tall, solid | **reject** |
| e008 | golden_v5 | reject, out_of_range | Make a 2x2, 22 tall, solid | **reject** |
| e009 | golden_v5 |  | 2x3, 4 tall, solid | `{"width": 2, "depth": 3, "height": 4, "style": "solid"}` |
| e010 | golden_v5 |  | Make a 5x1 bin, 6 tall, flat | `{"width": 5, "depth": 1, "height": 6, "style": "solid"}` |
| e011 | golden_v5 |  | 1 wide, 4 deep, 2 tall, solid | `{"width": 1, "depth": 4, "height": 2, "style": "solid"}` |
| e012 | golden_v5 |  | 4 wide, 3 deep, 5 tall, flat bottom | `{"width": 4, "depth": 3, "height": 5, "style": "solid"}` |
| e013 | golden_v5 |  | I need a solid bin for organizing my cables, 3 wide, 2 deep, 3 tall | `{"width": 3, "depth": 2, "height": 3, "style": "solid"}` |
| e014 | golden_v5 |  | Create a storage bin that's 2 units wide, 5 deep, and 4 tall with a flat base | `{"width": 2, "depth": 5, "height": 4, "style": "solid"}` |
| e015 | golden_v5 | mm, approximate | Make a 2x2 bin, about 56mm tall, solid | `{"width": 2, "depth": 2, "height": 8, "style": "solid"}` |
| e016 | golden_v5 | mm, approximate | Give me a 3x4 flat bin, roughly 35mm high | `{"width": 3, "depth": 4, "height": 5, "style": "solid"}` |
| e017 | golden_v5 | optional | 6x2 bin, 3 tall, solid, label tab | `{"width": 6, "depth": 2, "height": 3, "style": "solid", "label_tab": true}` |
| e018 | golden_v5 | optional | 3 wide, 3 deep, 4 tall, solid, screw holes | `{"width": 3, "depth": 3, "height": 4, "style": "solid", "screw_holes": true}` |
| e019 | golden_v5 | optional | I need a 4x4 bin, 5 tall, flat, with magnet holes and a label tab | `{"width": 4, "depth": 4, "height": 5, "style": "solid", "magnet_holes": true, "label_tab": true}` |
| e020 | golden_v5 |  | 1x1 bin, 1 tall, solid | `{"width": 1, "depth": 1, "height": 1, "style": "solid"}` |
| e021 | golden_v5 |  | 3x2, 4 tall, scoop | `{"width": 3, "depth": 2, "height": 4, "style": "scoop"}` |
| e022 | golden_v5 |  | Make a 2x1 bin, 5 tall, scooped | `{"width": 2, "depth": 1, "height": 5, "style": "scoop"}` |
| e023 | golden_v5 |  | 4 wide, 1 deep, 3 tall, scoop | `{"width": 4, "depth": 1, "height": 3, "style": "scoop"}` |
| e024 | golden_v5 | half_height | 2 wide, 3 deep, 2.5 tall, with a scoop | `{"width": 2, "depth": 3, "height": 2.5, "style": "scoop"}` |
| e025 | golden_v5 |  | I want a scooped bin for easy access to small parts, 5 wide, 2 deep, 4 tall | `{"width": 5, "depth": 2, "height": 4, "style": "scoop"}` |
| e026 | golden_v5 |  | Can you build a 3 by 4 scoop bin, 3 units high? | `{"width": 3, "depth": 4, "height": 3, "style": "scoop"}` |
| e027 | golden_v5 | mm, approximate | Make a 1x3 bin, about 21mm tall, with a scoop | `{"width": 1, "depth": 3, "height": 3, "style": "scoop"}` |
| e028 | golden_v5 | mm, approximate | I need a scooped bin roughly 42mm tall, 4 wide by 1 deep | `{"width": 4, "depth": 1, "height": 6, "style": "scoop"}` |
| e029 | golden_v5 | optional | 5x3 bin, 4 tall, scoop, screw holes | `{"width": 5, "depth": 3, "height": 4, "style": "scoop", "screw_holes": true}` |
| e030 | golden_v5 | optional | 2 wide, 2 deep, 6 tall, scoop, magnet holes | `{"width": 2, "depth": 2, "height": 6, "style": "scoop", "magnet_holes": true}` |
| e031 | golden_v5 | half_height | 6x1, 2.5 tall, scoop | `{"width": 6, "depth": 1, "height": 2.5, "style": "scoop"}` |
| e032 | golden_v5 | divided_counts | 4x3 bin, 3 tall, divided, 4 across and 3 deep | `{"width": 4, "depth": 3, "height": 3, "style": "divided", "divisions_x": 4, "divisions_y": 3}` |
| e033 | golden_v5 | divided_counts | Make a 3x2, 4 tall, divided into 3 by 2 cells | `{"width": 3, "depth": 2, "height": 4, "style": "divided", "divisions_x": 3, "divisions_y": 2}` |
| e034 | golden_v5 | divided_counts | 2 wide, 4 deep, 5 tall, divided, 2 columns and 4 rows | `{"width": 2, "depth": 4, "height": 5, "style": "divided", "divisions_x": 2, "divisions_y": 4}` |
| e035 | golden_v5 | divided_counts | I need a 6x2 bin, 3 tall, divided with 6 sections across and 2 deep | `{"width": 6, "depth": 2, "height": 3, "style": "divided", "divisions_x": 6, "divisions_y": 2}` |
| e036 | golden_v5 | divided_counts, optional | 5x5 bin, 4 tall, divided into 5 by 5, with screw holes and label tab | `{"width": 5, "depth": 5, "height": 4, "style": "divided", "divisions_x": 5, "divisions_y": 5, "screw_holes": true, "label_tab": true}` |
| e037 | golden_v5 | divided_counts | 3x3, 2 tall, divided into 3 columns and 3 rows | `{"width": 3, "depth": 3, "height": 2, "style": "divided", "divisions_x": 3, "divisions_y": 3}` |
| e038 | golden_v5 | divided_counts | Make a 4x1 bin, 6 tall, divided, 4 sections along the width | `{"width": 4, "depth": 1, "height": 6, "style": "divided", "divisions_x": 4}` |
| e039 | golden_v5 | divided_counts | 2x6, 4 tall, divided, 2 across and 6 deep | `{"width": 2, "depth": 6, "height": 4, "style": "divided", "divisions_x": 2, "divisions_y": 6}` |
| e040 | golden_v5 | divided_nocounts | 4x2, 5 tall, divided | `{"width": 4, "depth": 2, "height": 5, "style": "divided"}` |
| e041 | golden_v5 | divided_nocounts | Make a 3x3 bin, 3 tall, with sections | `{"width": 3, "depth": 3, "height": 3, "style": "divided"}` |
| e042 | golden_v5 | divided_nocounts | 2 wide, 4 deep, 4 tall, divided | `{"width": 2, "depth": 4, "height": 4, "style": "divided"}` |
| e043 | golden_v5 | divided_nocounts | 5 wide, 3 deep, 2 tall, with compartments | `{"width": 5, "depth": 3, "height": 2, "style": "divided"}` |
| e044 | golden_v5 | divided_nocounts | I need a divided bin for sorting small parts, 4 wide, 2 deep, 3 tall | `{"width": 4, "depth": 2, "height": 3, "style": "divided"}` |
| e045 | golden_v5 | divided_nocounts | Build a 3x1 bin, 5 tall, with compartments for my tools | `{"width": 3, "depth": 1, "height": 5, "style": "divided"}` |
| e046 | golden_v5 | divided_nocounts, optional | 6x4 bin, 3 tall, divided, magnet holes | `{"width": 6, "depth": 4, "height": 3, "style": "divided", "magnet_holes": true}` |
| e047 | golden_v5 | divided_nocounts, optional | I want a 2x5 divided bin for small parts, 2 tall, with a label tab | `{"width": 2, "depth": 5, "height": 2, "style": "divided", "label_tab": true}` |
| e048 | golden_v5 | divided_nocounts | 1x1, 4 tall, with compartments | `{"width": 1, "depth": 1, "height": 4, "style": "divided"}` |
| e049 | golden_v5 | mm, approximate | Make me a 3x2 bin, about 28mm tall, solid | `{"width": 3, "depth": 2, "height": 4, "style": "solid"}` |
| e050 | golden_v5 | mm, approximate | I need a 2x4 bin roughly 21mm high, scooped | `{"width": 2, "depth": 4, "height": 3, "style": "scoop"}` |
| e051 | golden_v5 | mm, optional, approximate | Give me a 5x3 bin, approximately 35mm tall, solid, screw holes | `{"width": 5, "depth": 3, "height": 5, "style": "solid", "screw_holes": true}` |
| e052 | golden_v5 | mm, divided_nocounts, approximate | Build a 4x2 bin, around 42mm tall, divided | `{"width": 4, "depth": 2, "height": 6, "style": "divided"}` |
| e053 | golden_v5 | mm, optional, approximate | Create a 1x3 bin, about 14mm high, scoop, magnet holes | `{"width": 1, "depth": 3, "height": 2, "style": "scoop", "magnet_holes": true}` |
| e054 | golden_v5 |  | I'm organizing my workshop and need a storage bin for small nuts and bolts, 4 wide, 2 deep, 3 units tall, solid style | `{"width": 4, "depth": 2, "height": 3, "style": "solid"}` |
| e055 | golden_v5 |  | Could you help me design a bin for my 3D printer parts? I need it 2 wide, 3 deep, 5 tall, with a scoop front | `{"width": 2, "depth": 3, "height": 5, "style": "scoop"}` |
| e056 | golden_v5 | divided_nocounts | I want to clean up my desk with a divided bin for pens and pencils, make it 3 wide, 1 deep, 6 tall | `{"width": 3, "depth": 1, "height": 6, "style": "divided"}` |
| e057 | golden_v5 |  | Please generate a bin for my toolbox organizer, 2 units wide, 4 deep, 4 tall, flat bottom | `{"width": 2, "depth": 4, "height": 4, "style": "solid"}` |
| e058 | golden_v5 | divided_nocounts, optional | I need a Gridfinity bin to sort my resistors, 3 wide, 2 deep, 3 tall, with compartments and magnet holes | `{"width": 3, "depth": 2, "height": 3, "style": "divided", "magnet_holes": true}` |
| e059 | golden_v5 | optional | 3x2 bin, 4 tall, solid, screw holes | `{"width": 3, "depth": 2, "height": 4, "style": "solid", "screw_holes": true}` |
| e060 | golden_v5 | optional | I need a 4x4 bin, 3 tall, scoop, with screw holes in the base | `{"width": 4, "depth": 4, "height": 3, "style": "scoop", "screw_holes": true}` |
| e061 | golden_v5 | optional | Give me a 2 wide, 5 deep bin, 5 tall, solid, screws in the base | `{"width": 2, "depth": 5, "height": 5, "style": "solid", "screw_holes": true}` |
| e062 | golden_v5 | divided_nocounts, optional | Build a 1x3 bin, 4 tall, divided, screw holes only | `{"width": 1, "depth": 3, "height": 4, "style": "divided", "screw_holes": true}` |
| e063 | golden_v5 | divided_nocounts | I want a 4x3 bin, 5 tall, divided for parts sorting | `{"width": 4, "depth": 3, "height": 5, "style": "divided"}` |
| e064 | golden_v5 | divided_nocounts | Make a 2x2 bin, 3 tall, with compartments | `{"width": 2, "depth": 2, "height": 3, "style": "divided"}` |
| e065 | golden_v5 | divided_nocounts, optional | Build a 5x2 bin, 4 tall, divided style, label tab | `{"width": 5, "depth": 2, "height": 4, "style": "divided", "label_tab": true}` |
| e066 | golden_v5 | approximate | I need something roughly 3 units wide by 2 deep, about 4 tall, solid | `{"width": 3, "depth": 2, "height": 4, "style": "solid"}` |
| e067 | golden_v5 | approximate | Give me around a 2x5 bin, approximately 3 high, scooped | `{"width": 2, "depth": 5, "height": 3, "style": "scoop"}` |
| e068 | golden_v5 | divided_nocounts, optional, approximate | Make something about 4 wide and 3 deep, 5 units tall, divided, magnet holes | `{"width": 4, "depth": 3, "height": 5, "style": "divided", "magnet_holes": true}` |
| e069 | golden_v5 | half_height | I need a 3x2 bin, three and a half units tall, solid | `{"width": 3, "depth": 2, "height": 3.5, "style": "solid"}` |
| e070 | golden_v5 | optional, half_height | Give me a 4x1 bin, two and a half tall, scoop, label tab | `{"width": 4, "depth": 1, "height": 2.5, "style": "scoop", "label_tab": true}` |
| e071 | new | terse | 3x3 bin 5 tall scoop | `{"width": 3, "depth": 3, "height": 5, "style": "scoop"}` |
| e072 | new | terse | 1x2, 3 tall, solid | `{"width": 1, "depth": 2, "height": 3, "style": "solid"}` |
| e073 | new | terse, divided_nocounts | 2x2 6 tall divided | `{"width": 2, "depth": 2, "height": 6, "style": "divided"}` |
| e074 | new | terse | 7x2 bin, 3 tall, flat | `{"width": 7, "depth": 2, "height": 3, "style": "solid"}` |
| e075 | new | terse | 1x1 scoop 2 tall | `{"width": 1, "depth": 1, "height": 2, "style": "scoop"}` |
| e076 | new | terse, unit_suffix | 4x4, 6u, solid | `{"width": 4, "depth": 4, "height": 6, "style": "solid"}` |
| e077 | new | terse, half_height | 3x1 bin, 3.5 tall, scoop | `{"width": 3, "depth": 1, "height": 3.5, "style": "scoop"}` |
| e078 | new | terse | 2x4, height 5, solid | `{"width": 2, "depth": 4, "height": 5, "style": "solid"}` |
| e079 | new | terse, divided_nocounts | 5x2 bin, 2 tall, divided | `{"width": 5, "depth": 2, "height": 2, "style": "divided"}` |
| e080 | new | terse | 8x1, 4 tall, scoop | `{"width": 8, "depth": 1, "height": 4, "style": "scoop"}` |
| e081 | new | terse | 2 x 2 bin, 3 tall, solid | `{"width": 2, "depth": 2, "height": 3, "style": "solid"}` |
| e082 | new | terse | 6x3 9 tall solid | `{"width": 6, "depth": 3, "height": 9, "style": "solid"}` |
| e083 | new | terse | 1x5, 4 tall, scooped | `{"width": 1, "depth": 5, "height": 4, "style": "scoop"}` |
| e084 | new | terse | 3by3 bin, 2 tall, flat | `{"width": 3, "depth": 3, "height": 2, "style": "solid"}` |
| e085 | new | terse, edge_range | 10x10, 3 tall, solid | `{"width": 10, "depth": 10, "height": 3, "style": "solid"}` |
| e086 | new | terse | 2x1 bin, 12 tall, solid | `{"width": 2, "depth": 1, "height": 12, "style": "solid"}` |
| e087 | new | terse | Make a 7x3 bin, 4 tall, with a scoop | `{"width": 7, "depth": 3, "height": 4, "style": "scoop"}` |
| e088 | new | terse, half_height | A 2x2 scoop bin, 5.5 tall | `{"width": 2, "depth": 2, "height": 5.5, "style": "scoop"}` |
| e089 | new | list | 2 wide, 2 deep, 3 tall, scoop | `{"width": 2, "depth": 2, "height": 3, "style": "scoop"}` |
| e090 | new | list, divided_nocounts | width 3, depth 5, height 4, divided | `{"width": 3, "depth": 5, "height": 4, "style": "divided"}` |
| e091 | new | list | 1 wide, 1 deep, 6 tall, solid | `{"width": 1, "depth": 1, "height": 6, "style": "solid"}` |
| e092 | new | list, half_height | 4 wide, 2 deep, 2.5 tall, scoop | `{"width": 4, "depth": 2, "height": 2.5, "style": "scoop"}` |
| e093 | new | list, optional | 5 wide, 4 deep, 3 tall, solid, magnets | `{"width": 5, "depth": 4, "height": 3, "style": "solid", "magnet_holes": true}` |
| e094 | new | list, divided_nocounts | 3 wide, 6 deep, 4 tall, divided | `{"width": 3, "depth": 6, "height": 4, "style": "divided"}` |
| e095 | new | list, optional | 6 wide, 1 deep, 5 tall, scoop, label tab | `{"width": 6, "depth": 1, "height": 5, "style": "scoop", "label_tab": true}` |
| e096 | new | list | 2 wide, 3 deep, 7 tall, solid | `{"width": 2, "depth": 3, "height": 7, "style": "solid"}` |
| e097 | new | list | w=4 d=3 h=3 style=scoop | `{"width": 4, "depth": 3, "height": 3, "style": "scoop"}` |
| e098 | new | list, half_height | 1 wide, 2 deep, 1.5 tall, solid | `{"width": 1, "depth": 2, "height": 1.5, "style": "solid"}` |
| e099 | new | natural | Can you make me a 2 by 3 bin that's 4 units tall with a scoop? | `{"width": 2, "depth": 3, "height": 4, "style": "scoop"}` |
| e100 | new | natural | I'd like a solid bin, 3 grid units wide and 2 deep, standing 6 units tall. | `{"width": 3, "depth": 2, "height": 6, "style": "solid"}` |
| e101 | new | natural, divided_nocounts | Please make a bin with compartments that's 4 wide, 4 deep and 3 tall. | `{"width": 4, "depth": 4, "height": 3, "style": "divided"}` |
| e102 | new | natural | I'm looking for a scoop-front bin that is 1 unit wide, 2 units deep, and 3 units tall. | `{"width": 1, "depth": 2, "height": 3, "style": "scoop"}` |
| e103 | new | natural | Could I get a flat-bottomed 5 by 3 bin, 2 units high? | `{"width": 5, "depth": 3, "height": 2, "style": "solid"}` |
| e104 | new | natural, divided_counts | Generate a divided bin, 3 across, 3 deep, 5 high, split into 3 by 3 compartments. | `{"width": 3, "depth": 3, "height": 5, "style": "divided", "divisions_x": 3, "divisions_y": 3}` |
| e105 | new | natural | My drill bits need a home: 4 wide, 1 deep, 4 tall, solid please. | `{"width": 4, "depth": 1, "height": 4, "style": "solid"}` |
| e106 | new | natural | We need a scooped bin for the SD cards, 1x1 and 3 tall. | `{"width": 1, "depth": 1, "height": 3, "style": "scoop"}` |
| e107 | new | natural, optional | Make a bin for my hex keys that's 5 wide, 2 deep, 2 tall, flat bottom, with a label tab. | `{"width": 5, "depth": 2, "height": 2, "style": "solid", "label_tab": true}` |
| e108 | new | natural | Build a solid 2x2 that's 10 units tall for my screwdrivers. | `{"width": 2, "depth": 2, "height": 10, "style": "solid"}` |
| e109 | new | natural, optional | I want something to hold loose screws: 2 wide by 2 deep, 3 tall, with a scoop and magnets in the base. | `{"width": 2, "depth": 2, "height": 3, "style": "scoop", "magnet_holes": true}` |
| e110 | new | natural, divided_nocounts | Could you design a 3 by 2 bin with dividers, 4 units tall? | `{"width": 3, "depth": 2, "height": 4, "style": "divided"}` |
| e111 | new | natural | For my soldering station I need a 6 wide by 2 deep bin, 5 tall, flat. | `{"width": 6, "depth": 2, "height": 5, "style": "solid"}` |
| e112 | new | words | two by three, four tall, scoop | `{"width": 2, "depth": 3, "height": 4, "style": "scoop"}` |
| e113 | new | words | Make a three wide, one deep bin, five tall, solid | `{"width": 3, "depth": 1, "height": 5, "style": "solid"}` |
| e114 | new | words, divided_nocounts | one by one, six units tall, with compartments | `{"width": 1, "depth": 1, "height": 6, "style": "divided"}` |
| e115 | new | words, half_height | four by two, three and a half tall, solid | `{"width": 4, "depth": 2, "height": 3.5, "style": "solid"}` |
| e116 | new | words | I need a bin two units wide, two deep and two tall, scooped | `{"width": 2, "depth": 2, "height": 2, "style": "scoop"}` |
| e117 | new | words, divided_counts | six by three bin, four tall, divided into three across and three deep | `{"width": 6, "depth": 3, "height": 4, "style": "divided", "divisions_x": 3, "divisions_y": 3}` |
| e118 | new | mm | 2x3 bin, 28mm tall, solid | `{"width": 2, "depth": 3, "height": 4, "style": "solid"}` |
| e119 | new | mm, mm_footprint | 84mm wide, 126mm deep, 4 tall, scoop | `{"width": 2, "depth": 3, "height": 4, "style": "scoop"}` |
| e120 | new | mm | 1x2 bin, 42mm tall, with a scoop | `{"width": 1, "depth": 2, "height": 6, "style": "scoop"}` |
| e121 | new | mm, divided_nocounts | a 3x3 divided bin about 21mm high | `{"width": 3, "depth": 3, "height": 3, "style": "divided"}` |
| e122 | new | mm, mm_footprint | 168mm x 84mm bin, 3 units tall, solid | `{"width": 4, "depth": 2, "height": 3, "style": "solid"}` |
| e123 | new | mm | 2x2, 35mm tall, flat | `{"width": 2, "depth": 2, "height": 5, "style": "solid"}` |
| e124 | new | mm | Make a 4x1 bin roughly 49mm tall, scooped | `{"width": 4, "depth": 1, "height": 7, "style": "scoop"}` |
| e125 | new | mm | 1x1 bin, 70mm tall, solid | `{"width": 1, "depth": 1, "height": 10, "style": "solid"}` |
| e126 | new | mm, divided_nocounts | 3x2 with compartments, 14mm tall | `{"width": 3, "depth": 2, "height": 2, "style": "divided"}` |
| e127 | new | mm, half_height | 5x2 bin, 31.5mm tall, solid | `{"width": 5, "depth": 2, "height": 4.5, "style": "solid"}` |
| e128 | new | mm, mm_footprint | A 42mm by 42mm bin, 4 units tall, scoop | `{"width": 1, "depth": 1, "height": 4, "style": "scoop"}` |
| e129 | new | mm | 2x4 bin, 56mm, solid | `{"width": 2, "depth": 4, "height": 8, "style": "solid"}` |
| e130 | new | mm, mm_rounding | 2x2 bin, 50mm tall, solid | `{"width": 2, "depth": 2, "height": 7.0, "style": "solid"}` |
| e131 | new | mm, mm_rounding | 3x1 bin, about 38mm tall, scoop | `{"width": 3, "depth": 1, "height": 5.5, "style": "scoop"}` |
| e132 | new | mm, mm_rounding | 1x3, around 30mm high, solid | `{"width": 1, "depth": 3, "height": 4.5, "style": "solid"}` |
| e133 | new | mm, mm_rounding, divided_nocounts | 4x2 bin, roughly 20mm tall, divided | `{"width": 4, "depth": 2, "height": 3.0, "style": "divided"}` |
| e134 | new | mm, mm_rounding | 2x1 bin, 60mm tall, scoop | `{"width": 2, "depth": 1, "height": 8.5, "style": "scoop"}` |
| e135 | new | mm, mm_rounding | 3x3 bin about 25mm high, flat | `{"width": 3, "depth": 3, "height": 3.5, "style": "solid"}` |
| e136 | new | mm, mm_rounding | 5x1, 45mm tall, solid | `{"width": 5, "depth": 1, "height": 6.5, "style": "solid"}` |
| e137 | new | casual | 2x3 bin 4 tal scoop | `{"width": 2, "depth": 3, "height": 4, "style": "scoop"}` |
| e138 | new | casual | pls make 3x2 solid 5 high | `{"width": 3, "depth": 2, "height": 5, "style": "solid"}` |
| e139 | new | casual | need a 1x4 w/ scoop, 3 tall | `{"width": 1, "depth": 4, "height": 3, "style": "scoop"}` |
| e140 | new | casual | 4X4 BIN 2 TALL SOLID | `{"width": 4, "depth": 4, "height": 2, "style": "solid"}` |
| e141 | new | casual, divided_nocounts | gimme a 2x2 divded bin 4 tall | `{"width": 2, "depth": 2, "height": 4, "style": "divided"}` |
| e142 | new | casual | 3x1 bin 6 tall, flat bottomed | `{"width": 3, "depth": 1, "height": 6, "style": "solid"}` |
| e143 | new | casual | yo can u do a 5x3 scoop bin, 3 tall | `{"width": 5, "depth": 3, "height": 3, "style": "scoop"}` |
| e144 | new | casual, divided_nocounts, optional | 2x5 bin. 4 tall. compartments. magnets. | `{"width": 2, "depth": 5, "height": 4, "style": "divided", "magnet_holes": true}` |
| e145 | new | distractor | I have about 30 M3 screws to store. Make a 2x2 bin, 3 tall, with a scoop. | `{"width": 2, "depth": 2, "height": 3, "style": "scoop"}` |
| e146 | new | distractor | My drawer is 3 units deep. Make a bin 3 wide, 3 deep, 4 tall, solid. | `{"width": 3, "depth": 3, "height": 4, "style": "solid"}` |
| e147 | new | distractor | I printed 12 of these last week and need one more: 2x1, 6 tall, scoop | `{"width": 2, "depth": 1, "height": 6, "style": "scoop"}` |
| e148 | new | distractor, divided_counts | For my 0.4mm nozzles, a 1x1 bin, 2 tall, divided into 2 by 2 | `{"width": 1, "depth": 1, "height": 2, "style": "divided", "divisions_x": 2, "divisions_y": 2}` |
| e149 | new | distractor | Our shop has 5 drawers; for the top one I want a 6x4 bin, 2 tall, flat. | `{"width": 6, "depth": 4, "height": 2, "style": "solid"}` |
| e150 | new | distractor, divided_counts | I need to store M2, M3, M4 and M5 bolts separately: 4x1 bin, 3 tall, divided into 4 across | `{"width": 4, "depth": 1, "height": 3, "style": "divided", "divisions_x": 4}` |
| e151 | new | distractor | My printer bed is 256mm so keep it small: 2x3 bin, 5 tall, scoop | `{"width": 2, "depth": 3, "height": 5, "style": "scoop"}` |
| e152 | new | divided_counts | 4x2 bin, 3 tall, divided 4 by 2 | `{"width": 4, "depth": 2, "height": 3, "style": "divided", "divisions_x": 4, "divisions_y": 2}` |
| e153 | new | divided_counts, single_axis | 3x3, 4 tall, divided into 3 columns | `{"width": 3, "depth": 3, "height": 4, "style": "divided", "divisions_x": 3}` |
| e154 | new | divided_counts, single_axis | 2x4 bin, 5 tall, divided into 4 rows | `{"width": 2, "depth": 4, "height": 5, "style": "divided", "divisions_y": 4}` |
| e155 | new | divided_counts, single_axis | 6x2, 3 tall, with 3 compartments across | `{"width": 6, "depth": 2, "height": 3, "style": "divided", "divisions_x": 3}` |
| e156 | new | divided_counts | 5x3 bin, 2 tall, divided, 5 across and 2 deep | `{"width": 5, "depth": 3, "height": 2, "style": "divided", "divisions_x": 5, "divisions_y": 2}` |
| e157 | new | divided_counts, single_axis | 1x3 bin, 6 tall, divided into 3 sections front to back | `{"width": 1, "depth": 3, "height": 6, "style": "divided", "divisions_y": 3}` |
| e158 | new | divided_counts | 4x4, 4 tall, 2x2 compartments | `{"width": 4, "depth": 4, "height": 4, "style": "divided", "divisions_x": 2, "divisions_y": 2}` |
| e159 | new | divided_counts | 3x2 bin, 3 tall, split into 6 cells, 3 by 2 | `{"width": 3, "depth": 2, "height": 3, "style": "divided", "divisions_x": 3, "divisions_y": 2}` |
| e160 | new | divided_counts, single_axis, edge_range | 1x8 bin, 3 tall, divided into 8 rows | `{"width": 1, "depth": 8, "height": 3, "style": "divided", "divisions_y": 8}` |
| e161 | new | divided_counts, optional | 6x6 bin, 4 tall, divided 3 by 3, magnets | `{"width": 6, "depth": 6, "height": 4, "style": "divided", "divisions_x": 3, "divisions_y": 3, "magnet_holes": true}` |
| e162 | new | divided_nocounts | 3x4, 3 tall, with dividers | `{"width": 3, "depth": 4, "height": 3, "style": "divided"}` |
| e163 | new | divided_nocounts | 2x1 bin, 5 tall, sectioned | `{"width": 2, "depth": 1, "height": 5, "style": "divided"}` |
| e164 | new | divided_nocounts, optional | 1x2, 4 tall, divided, label tab | `{"width": 1, "depth": 2, "height": 4, "style": "divided", "label_tab": true}` |
| e165 | new | divided_nocounts, optional | 5x2, 6 tall, compartments, screw holes | `{"width": 5, "depth": 2, "height": 6, "style": "divided", "screw_holes": true}` |
| e166 | new | optional | 2x2, 3 tall, solid, magnets and screws | `{"width": 2, "depth": 2, "height": 3, "style": "solid", "magnet_holes": true, "screw_holes": true}` |
| e167 | new | optional | 3x1 bin, 4 tall, scoop, magnetic base | `{"width": 3, "depth": 1, "height": 4, "style": "scoop", "magnet_holes": true}` |
| e168 | new | optional | 4x2, 5 tall, flat, with screw mounting holes | `{"width": 4, "depth": 2, "height": 5, "style": "solid", "screw_holes": true}` |
| e169 | new | optional | 1x1 bin, 3 tall, scoop, magnets, screw holes and a label tab | `{"width": 1, "depth": 1, "height": 3, "style": "scoop", "magnet_holes": true, "screw_holes": true, "label_tab": true}` |
| e170 | new | optional | 2x3, 2 tall, solid, with a spot for a label | `{"width": 2, "depth": 3, "height": 2, "style": "solid", "label_tab": true}` |
| e171 | new | optional | 5x5, 3 tall, scoop, magnet holes | `{"width": 5, "depth": 5, "height": 3, "style": "scoop", "magnet_holes": true}` |
| e172 | new | optional, divided_counts | 3x2, 6 tall, divided 3 by 2, label tab and magnets | `{"width": 3, "depth": 2, "height": 6, "style": "divided", "divisions_x": 3, "divisions_y": 2, "label_tab": true, "magnet_holes": true}` |
| e173 | new | negation | 2x2 bin, 4 tall, solid, no magnets | `{"width": 2, "depth": 2, "height": 4, "style": "solid"}` |
| e174 | new | negation | 3x3, 3 tall, scoop, no label tab, no screw holes | `{"width": 3, "depth": 3, "height": 3, "style": "scoop"}` |
| e175 | new | negation, optional | 4x1 bin, 5 tall, solid with magnets but no screw holes | `{"width": 4, "depth": 1, "height": 5, "style": "solid", "magnet_holes": true}` |
| e176 | new | edge_range | 1x1, 20 tall, solid | `{"width": 1, "depth": 1, "height": 20, "style": "solid"}` |
| e177 | new | edge_range | 2x2, 1 tall, solid | `{"width": 2, "depth": 2, "height": 1, "style": "solid"}` |
| e178 | new | edge_range | 10x1 bin, 2 tall, scoop | `{"width": 10, "depth": 1, "height": 2, "style": "scoop"}` |
| e179 | new |  | 3x3, 15 tall, solid | `{"width": 3, "depth": 3, "height": 15, "style": "solid"}` |
| e180 | new |  | 4x3 bin, 8 tall, scoop | `{"width": 4, "depth": 3, "height": 8, "style": "scoop"}` |
| e181 | new | reject, offtopic | What's the best infill percentage for gridfinity bins? | **reject** |
| e182 | new | reject, offtopic | Who invented Gridfinity? | **reject** |
| e183 | new | reject, offtopic | Write me a python script to sort a list | **reject** |
| e184 | new | reject, offtopic | Recommend a good podcast for my commute | **reject** |
| e185 | new | reject, offtopic | write me a haiku about filament | **reject** |
| e186 | new | reject, offtopic, distractor | How many grid units fit on a 220mm bed? | **reject** |
| e187 | new | reject, offtopic | thanks! | **reject** |
| e188 | new | reject, missing | can you make a 2x3 bin, solid? | **reject** |
| e189 | new | reject, missing | 4 wide 3 deep 2 tall bin please | **reject** |
| e190 | new | reject, missing | I need a tall skinny bin for markers | **reject** |
| e191 | new | reject, missing | a scoop bin, 5 tall | **reject** |
| e192 | new | reject, missing | Make a 3 wide bin, 4 tall, with compartments | **reject** |
| e193 | new | reject, missing | make a bin | **reject** |
| e194 | new | reject, missing | 2x2 with magnets | **reject** |
| e195 | new | reject, out_of_range | Make a 12x2 bin, 3 tall, solid | **reject** |
| e196 | new | reject, out_of_range | 2x11 bin, 4 tall, scoop | **reject** |
| e197 | new | reject, out_of_range | 1x1 bin, 25 tall, solid | **reject** |
| e198 | new | reject, out_of_range | 2x2 bin, half a unit tall, solid | **reject** |
| e199 | new | reject, out_of_range | 0x3 bin, 4 tall, scoop | **reject** |
| e200 | new | reject, out_of_range, mm | 3x3 bin, 210mm tall, solid | **reject** |
