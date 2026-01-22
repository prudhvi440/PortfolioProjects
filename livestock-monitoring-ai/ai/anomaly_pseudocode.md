# Movement Deviation Alert (Pseudo-code)

```
Inputs:
  - movement_series[animal_id]: rolling list of activity scores per minute
  - threshold = 0.20  # 20% deviation

For each animal_id:
  current = movement_series[animal_id].latest()
  baseline = mean(movement_series[animal_id].window(N))

  if baseline == 0:
    continue  # avoid divide-by-zero; need more data

  deviation = (baseline - current) / baseline

  if deviation >= threshold:
    emit alert:
      type = "movement_deviation"
      message = "Movement dropped >= 20% vs rolling baseline"
      severity = "medium"
```

Notes:
- Use a minimum window size (e.g., 10 minutes) before alerting.
- Clamp alerts to one per animal per time window to reduce noise.
