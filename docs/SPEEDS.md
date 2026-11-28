# Native speed inventory and selected policy

Stock five-code profiles are `[3,5,6,7,8]`, nominally 2/4/8/16/32×.
The final policy is `[7,8,11,15,16]`. Direction is selected separately; the
same last code intentionally has different FF and REW video rates.

| Fast code | HBI index | FF nominal | REW nominal |
|---:|---:|---:|---:|
| 3 | 6 | 2× | 2× |
| 5 | 7 | 4× | 4× |
| 6 | 8 | 8× | 8× |
| 7 | 9 | 16× | 16× |
| 8 | 10 | 32× | 32× |
| 9 | 11 | 20× | 20× |
| 10 | 12 | 50× | 50× |
| 11 | 13 | 64× | 64× |
| 12 | 14 | 100× | 100× |
| 13 | 15 | 10× | 10× |
| 14 | 16 | 30× | 30× |
| 15 | 17 | 120× | 120× |
| 16 | 18 | 192× | 128× |

The original video record units are 100 = 1×; reverse records contain negative
rates. They must not be confused with the separate public scalar SetSpeed API,
which uses 100000 = 1×. HBI index 5 is normal play. Slow modes and special
step/reset operations are separate enums, not additional fast presets.

The independent inventory examined three 113-record stream tables (339 total),
the forward/reverse mappers and four HBI route selectors. The selectors 1/0/8
are Video/Audio/Demux, not three disc/media categories. The selected video family
contains exactly the thirteen fast presets above. It does not contain 128× FF,
or a fast preset beyond FF192/REW128. This is not a universal nonexistence proof
for unclosed DVD/file/streaming manager interfaces.

The inventoried nominal slow video magnitudes are 0.03, 0.06, 0.13, 0.25, 0.50×;
do not silently report rounded records as exact binary fractions. FF/REW+
does not modify them. Disc/control behavior and actual throughput can depend
on media, GOP structure and the native implementation; rate requests are not
instrumented measurements of wall-clock speed.

`data/p89_reference.json` retains selected native rows and all protected rate
guards. The [historical research report](research/NATIVE_SPEED_ANALYSIS_20261102.md) and [inventory](../data/native_speed_inventory.csv) are included; the report predates the later P89 proof and final decision.
