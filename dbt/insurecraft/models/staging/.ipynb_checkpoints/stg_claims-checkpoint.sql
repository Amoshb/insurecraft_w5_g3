-- Valid claims: rebuild clean_claims() from week 3 in SQL. The peril mapping is done for you.
with source as (
    select distinct * from {{ source('insurecraft_raw', 'raw_claims') }}   -- removes exact duplicate rows
),

standardised as (
    select
        claim_id,
        policy_id,
        loss_date::date      as loss_date,
        reported_date::date  as reported_date,
        closed_date::date    as closed_date,
        case lower({{ tidy('peril') }})
            when 'escape of water'   then 'Escape of water'
            when 'storm'             then 'Storm'
            when 'flood'             then 'Flood'
            when 'theft'             then 'Theft'
            when 'fire'              then 'Fire'
            when 'accidental damage' then 'Accidental damage'
            when 'subsidence'        then 'Subsidence'
        end as peril,
        claim_type,
        -- TODO: map to Open / Settled / Declined / Closed / Reopened the same way ('clsd' means Closed)
        CASE WHEN LOWER(TRIM(status)) = 'clsd' THEN 'Closed' ELSE INITCAP(TRIM(status)) END AS status,
        description
    from source
)

-- TODO: keep only valid claims (same rules as week 3), then keep one row per claim_id
select distinct on (claim_id) *
from standardised
where claim_id is not null
    and policy_id is not null
    and peril is not null
    and status is not null
    and loss_date is not null
    and reported_date is not null
    and reported_date >= loss_date
    and lower(trim(status)) not in ('?', 'unknown')
    and (closed_date is null or closed_date >= reported_date)
order by claim_id, reported_date asc, closed_date asc nulls last
