# T15: Matched source splits/C grid/seeds; maximum budget is not identical semantic capacity

| variant | input | maximum_features | calibration | threshold | comparison_status |
| --- | --- | --- | --- | --- | --- |
| prior | class priors | 1 | Platt on calibration only | Own r*, FN5:FP1 threshold-validation only | v1 locked protocol |
| segment | target segment | 12000 | Platt on calibration only | Own r*, FN5:FP1 threshold-validation only | v1 locked protocol |
| context | target plus observed neighbors | 24000 | Platt on calibration only | Own r*, FN5:FP1 threshold-validation only | v1 locked protocol |
| segment_wide | target segment | 24000 | Platt on calibration only | Own r*, FN5:FP1 threshold-validation only | exploratory follow-up after v1 |
