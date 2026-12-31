with positions as (

    select * from {{ source('raw_mlb', 'player_boxscores__all_positions') }}

),

player_boxscores as (

    select * from {{ source('raw_mlb', 'player_boxscores') }}

),

-- the child table has no game or player id, so get them from its parent row
joined as (

    select
        -- keys
        player_boxscores.game_pk
            || '-' || player_boxscores.player_id
            || '-' || (positions._dlt_list_idx + 1)
            || '-mlb' as player_position_key,
        player_boxscores.game_pk || '-' || player_boxscores.player_id || '-mlb'
            as player_boxscore_key,
        player_boxscores.game_pk as game_id,
        player_boxscores.player_id,
        player_boxscores.team_id,
        'mlb' as source,

        -- position
        positions._dlt_list_idx + 1 as position_order,
        positions.code as position_code,
        positions.abbreviation as position_abbreviation,
        positions.name as position_name,
        positions.type as position_type

    from positions
    inner join player_boxscores
        on positions._dlt_parent_id = player_boxscores._dlt_id

)

select * from joined
