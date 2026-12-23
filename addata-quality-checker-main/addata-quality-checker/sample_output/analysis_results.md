# SQL Analysis Results

## ads_per_channel

```
media_channel  ads  total_spend
        Print   79  205320000.0
      Outdoor   79  215210000.0
        Radio   78  205870000.0
      Digital   77  209240000.0
           TV   76  186460000.0
       Social   76  178810000.0
```

## top_5_advertisers_by_spend

```
      advertiser  ads  total_spend
        SwiftTel   80  203300000.0
      BrightHome   61  157490000.0
       UrbanCart   54  150050000.0
GreenLeaf Energy   56  149050000.0
 FreshBite Foods   54  148660000.0
```

## monthly_ad_volume

```
  month  ads
2025-01   19
2025-02   27
2025-03   28
2025-04   24
2025-05   19
2025-06   23
2025-07   16
2025-08   22
2025-09   17
2025-10   26
2025-11   21
2025-12   24
2026-01   18
2026-02   11
2026-03   31
2026-04   24
2026-05   23
2026-06   13
2026-07   21
2026-08   22
2026-09   18
2026-10   18
```

## traditional_vs_digital (JOIN)

```
channel_type  ads  total_spend
     Digital  153  388050000.0
 Traditional  312  812860000.0
```

## channels_above_average_spend (subquery)

```
media_channel  total_spend
      Outdoor  215210000.0
      Digital  209240000.0
        Radio  205870000.0
        Print  205320000.0
```

## top_brand_per_channel (window function)

```
media_channel             brand  total_spend
      Digital   GreenLeaf Solar   27870000.0
      Outdoor   GreenLeaf Solar   25820000.0
        Print   GreenLeaf Solar   27930000.0
        Radio   GreenLeaf Solar   27050000.0
       Social FreshBite Noodles   22020000.0
           TV   GreenLeaf Solar   22380000.0
```

## rejection_reasons

```
                  rule  rows_affected  pct_of_rejects
 Unknown media channel              5            14.3
        Negative spend              5            14.3
Missing required field              5            14.3
         Invalid spend              5            14.3
          Invalid date              5            14.3
           Future date              5            14.3
       Duplicate ad_id              5            14.3
```

## sanity_check_duplicate_ids_in_clean_data

```
(no rows - check passed)
```
