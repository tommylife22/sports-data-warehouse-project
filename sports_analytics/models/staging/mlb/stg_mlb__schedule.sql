with source as (

    select * from {{ source('raw_mlb', 'schedule') }}

),

renamed as (

    select
        -- keys
        game_pk || '-' || schedule_date || '-mlb' as schedule_key,
        game_pk as game_id,
        cast(season as integer) as season,
        'mlb' as source,

        -- dates
        cast(schedule_date as date) as schedule_date,
        cast(official_date as date) as official_date,
        game_date as game_start_at_utc,

        -- game details
        game_type,
        series_description,
        game_number,
        double_header as double_header_code,
        day_night,
        scheduled_innings,
        games_in_series,
        series_game_number,

        -- status
        status__detailed_state as game_status,
        status__reason as status_reason,
        cast(reschedule_game_date as date) as rescheduled_to_date,
        cast(rescheduled_from_date as date) as rescheduled_from_date,

        -- home team
        teams__home__team__id as home_team_id,
        teams__home__team__name as home_team_name,
        teams__home__score as home_score,
        teams__home__is_winner as is_home_winner,
        teams__home__league_record__wins as home_wins,
        teams__home__league_record__losses as home_losses,

        -- away team
        teams__away__team__id as away_team_id,
        teams__away__team__name as away_team_name,
        teams__away__score as away_score,
        teams__away__is_winner as is_away_winner,
        teams__away__league_record__wins as away_wins,
        teams__away__league_record__losses as away_losses,

        -- venue
        venue__id as venue_id,
        venue__name as venue_name

    from source

)

select * from renamed