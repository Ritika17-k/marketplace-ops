# Late-rate anomaly detector

Each week is compared with the previous 8 weeks. Tested by adding
artificial spikes of 10 percentage points.

| Version | Tune recall | Tune alerts | Holdout recall | Holdout alerts |
|---|---|---|---|---|
| Average, z = 2 (kept) | 95% | 13% | 26% | 14% |
| Median, z = 3 | 95% | 19% | 40% | 17% |

I kept the average version because it gave fewer alerts on the tuning
weeks. It misses most spikes on later data, so it is only a screening aid.
The median version was tried after seeing the holdout results.