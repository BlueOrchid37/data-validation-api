-- Each query starts with a "-- name:" line so load_and_query.py can run and label it.

-- name: ads_per_channel
SELECT media_channel,
       COUNT(*)              AS ads,
       ROUND(SUM(spend))     AS total_spend
FROM ads
GROUP BY media_channel
ORDER BY ads DESC;

-- name: top_5_advertisers_by_spend
SELECT advertiser,
       COUNT(*)          AS ads,
       ROUND(SUM(spend)) AS total_spend
FROM ads
GROUP BY advertiser
ORDER BY total_spend DESC
LIMIT 5;

-- name: monthly_ad_volume
SELECT strftime('%Y-%m', ad_date) AS month,
       COUNT(*)                   AS ads
FROM ads
GROUP BY month
ORDER BY month;

-- name: traditional_vs_digital (JOIN)
SELECT d.channel_type,
       COUNT(*)              AS ads,
       ROUND(SUM(a.spend))   AS total_spend
FROM ads AS a
JOIN dim_channel AS d ON a.media_channel = d.channel
GROUP BY d.channel_type;

-- name: channels_above_average_spend (subquery)
SELECT media_channel, ROUND(SUM(spend)) AS total_spend
FROM ads
GROUP BY media_channel
HAVING SUM(spend) > (
    SELECT AVG(channel_spend)
    FROM (SELECT SUM(spend) AS channel_spend FROM ads GROUP BY media_channel)
)
ORDER BY total_spend DESC;

-- name: top_brand_per_channel (window function)
WITH ranked AS (
    SELECT media_channel,
           brand,
           ROUND(SUM(spend)) AS total_spend,
           RANK() OVER (PARTITION BY media_channel ORDER BY SUM(spend) DESC) AS spend_rank
    FROM ads
    GROUP BY media_channel, brand
)
SELECT media_channel, brand, total_spend
FROM ranked
WHERE spend_rank = 1
ORDER BY media_channel;

-- name: rejection_reasons
SELECT rule,
       COUNT(*) AS rows_affected,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM rejects), 1) AS pct_of_rejects
FROM reject_reasons
GROUP BY rule
ORDER BY rows_affected DESC;

-- name: sanity_check_duplicate_ids_in_clean_data
SELECT ad_id, COUNT(*) AS copies
FROM ads
GROUP BY ad_id
HAVING COUNT(*) > 1;
