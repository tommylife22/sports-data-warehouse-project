with source as (

    select * from {{ source('raw_mlb', 'team_boxscores') }}

),

renamed as (

    select
        -- keys
        game_pk || '-' || team_id || '-mlb' as team_boxscore_key,
        game_pk as game_id,
        team_id,
        'mlb' as source,
        side = 'home' as is_home,

        -- batting
        stats__batting__plate_appearances as batting_plate_appearances,
        stats__batting__at_bats as batting_at_bats,
        stats__batting__runs as batting_runs,
        stats__batting__hits as batting_hits,
        stats__batting__doubles as batting_doubles,
        stats__batting__triples as batting_triples,
        stats__batting__home_runs as batting_home_runs,
        stats__batting__total_bases as batting_total_bases,
        stats__batting__rbi as batting_rbi,
        stats__batting__base_on_balls as batting_walks,
        stats__batting__intentional_walks as batting_intentional_walks,
        stats__batting__hit_by_pitch as batting_hit_by_pitch,
        stats__batting__strike_outs as batting_strikeouts,
        stats__batting__stolen_bases as batting_stolen_bases,
        stats__batting__caught_stealing as batting_caught_stealing,
        stats__batting__pickoffs as batting_pickoffs,
        stats__batting__sac_bunts as batting_sac_bunts,
        stats__batting__sac_flies as batting_sac_flies,
        stats__batting__ground_into_double_play as batting_grounded_into_double_plays,
        stats__batting__ground_into_triple_play as batting_grounded_into_triple_plays,
        stats__batting__left_on_base as batting_player_left_on_base,
        stats__batting__catchers_interference as batting_catchers_interference,
        stats__batting__ground_outs as batting_ground_outs,
        stats__batting__air_outs as batting_air_outs,
        stats__batting__fly_outs as batting_fly_outs,
        stats__batting__pop_outs as batting_pop_outs,
        stats__batting__line_outs as batting_line_outs,

        -- pitching (stats allowed by this team's pitchers)
        stats__pitching__outs as pitching_outs,
        stats__pitching__innings_pitched as innings_pitched,
        stats__pitching__batters_faced as pitching_batters_faced,
        stats__pitching__at_bats as pitching_at_bats,
        stats__pitching__number_of_pitches as pitching_pitches,
        stats__pitching__balls as pitching_balls,
        stats__pitching__strikes as pitching_strikes,
        stats__pitching__runs as pitching_runs,
        stats__pitching__earned_runs as pitching_earned_runs,
        stats__pitching__hits as pitching_hits,
        stats__pitching__doubles as pitching_doubles,
        stats__pitching__triples as pitching_triples,
        stats__pitching__home_runs as pitching_home_runs,
        stats__pitching__rbi as pitching_rbi,
        stats__pitching__base_on_balls as pitching_walks,
        stats__pitching__intentional_walks as pitching_intentional_walks,
        stats__pitching__hit_by_pitch as pitching_hit_by_pitch,
        stats__pitching__strike_outs as pitching_strikeouts,
        stats__pitching__stolen_bases as pitching_stolen_bases,
        stats__pitching__caught_stealing as pitching_caught_stealing,
        stats__pitching__pickoffs as pitching_pickoffs,
        stats__pitching__sac_bunts as pitching_sac_bunts,
        stats__pitching__sac_flies as pitching_sac_flies,
        stats__pitching__wild_pitches as pitching_wild_pitches,
        stats__pitching__balks as pitching_balks,
        stats__pitching__catchers_interference as pitching_catchers_interference,
        stats__pitching__shutouts as pitching_shutouts,
        stats__pitching__ground_outs as pitching_ground_outs,
        stats__pitching__air_outs as pitching_air_outs,
        stats__pitching__fly_outs as pitching_fly_outs,
        stats__pitching__pop_outs as pitching_pop_outs,
        stats__pitching__line_outs as pitching_line_outs,

        -- fielding
        stats__fielding__put_outs as fielding_put_outs,
        stats__fielding__assists as fielding_assists,
        stats__fielding__errors as fielding_errors,
        stats__fielding__chances as fielding_chances,
        stats__fielding__passed_ball as fielding_passed_balls,
        stats__fielding__pickoffs as fielding_pickoffs

    from source

)

select * from renamed