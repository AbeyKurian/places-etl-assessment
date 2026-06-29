with source as (
    select
        chapter_id,
        chapter_name,
        trim(city) as city,
        trim(state) as state,
        longitude,
        latitude
    from {{ source('raw', 'du_university_chapters_raw') }}
    where chapter_id is not null
      and chapter_name is not null
),

deduplicated as (
    select *
    from source
    qualify row_number() over (
        partition by chapter_id
        order by chapter_name
    ) = 1
)

select *
from deduplicated