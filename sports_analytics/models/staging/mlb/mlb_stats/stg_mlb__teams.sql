with source as (

    select * from {{ source('raw_mlb', 'teams') }}

),

renamed as (

    select
        -- keys
        id || '-' || sport__id || '-' || season || '-mlb' as team_season_key,
        id as team_id,
        season,
        sport__id as sport_id,
        sport__name as sport_name,
        'mlb' as source,

        -- names
        abbreviation as team_abbreviation,
        name as team_name,
        team_name as team_nickname,
        location_name,
        franchise_name,

        -- league
        league__id as league_id,
        league__name as league_name,
        division__id as division_id,
        division__name as division_name,

        -- venue
        venue__id as venue_id,
        venue__name as venue_name,

        -- other
        cast(first_year_of_play as integer) as first_year_of_play

    from source

)

select * from renamed