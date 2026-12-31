with schedule as (

    select * from {{ ref('stg_mlb__schedule') }}

),

latest_entry as (

    select *
    from schedule
    qualify row_number() over (
        partition by game_id
        order by schedule_date desc
    ) = 1

)

select * from latest_entry