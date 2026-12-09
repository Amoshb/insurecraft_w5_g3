{#
  One row per valid claim: the same table you built in Python in week 3, now in SQL.
  Build it from ref('stg_claims'), ref('stg_claim_payments'), ref('stg_policyholders') and ref('stg_postcodes').

  Columns, in this order:
    claim_id, policy_ref, product, claim_type, peril, region, local_authority, latitude, longitude,
    loss_date, reported_date, days_to_report, status, days_open, total_paid, payment_count

  Hints:
    policy_ref: 'PH-' || left(encode(sha256(convert_to('{{ env_var("PSEUDONYM_SALT") }}' || policy_id, 'UTF8')), 'hex'), 12)
    as-of date for open claims: '{{ var("as_of_date") }}'::date
    In Postgres, date minus date gives a whole number of days.
    Claims whose policy is missing from the export are excluded (as in week 3).

  This is a Jinja comment on purpose: dbt would run the {{ }} hints above inside an ordinary -- comment,
  and put your salt into the compiled SQL and the logs.
#}

with claims as (
    select * from {{ ref('stg_claims') }}
), claim_payments as (
    select * from {{ ref('stg_claim_payments') }}
), policyholders as (
    select * from {{ ref('stg_policyholders') }}
), postcodes as (
    select * from {{ ref('stg_postcodes') }}
)

select
    claims.claim_id,
    'PH-' || left(encode(sha256(convert_to('{{ env_var("PSEUDONYM_SALT") }}' || policyholders.policy_id::text, 'UTF8')), 'hex'), 12) as policy_ref,
    policyholders.product,
    claims.claim_type,
    claims.peril,
    postcodes.region,
    postcodes.local_authority,
    postcodes.latitude,
    postcodes.longitude,
    claims.loss_date,
    claims.reported_date,
    claims.reported_date - claims.loss_date as days_to_report,
    claims.status,
    coalesce(claims.closed_date, '{{ var("as_of_date") }}'::date) - claims.reported_date as days_open,
    coalesce(sum(claim_payments.amount), 0) as total_paid,
    count(claim_payments.payment_id) as payment_count

from claims
inner join policyholders using (policy_id)
left join postcodes using (postcode)
left join claim_payments using (claim_id)

group by
    claims.claim_id,
    policyholders.policy_id,
    policyholders.product,
    claims.claim_type,
    claims.peril,
    postcodes.region,
    postcodes.local_authority,
    postcodes.latitude,
    postcodes.longitude,
    claims.loss_date,
    claims.reported_date,
    claims.closed_date,
    claims.status



    