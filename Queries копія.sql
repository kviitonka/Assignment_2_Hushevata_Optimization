explain analyze
select 
	c.username,
	c.niche,
	count(e.engagement_id) as total_reactions
from creators c
join posts p on c.id = p.creator_id
join engagements e on p.post_id = e.post_id
where c.status = 'active'
group by c.username, c.niche
having count(e.engagement_id) > (
	select avg(creator_count)
	from(
		select count(e2.engagement_id) as creator_count
		from creators c2
		join posts p2 on c2.id = p2.creator_id
		join engagements e2 on p2.post_id = e2.post_id
		where c2.status = 'active'
		group by c2.id
	) as sub
)
order by total_reactions desc
limit 10;


create index if not exists idx_super_posts on posts(creator_id, post_id);
create index if not exists idx_super_engagements on engagements(post_id, engagement_id);
create index if not exists idx_super_creators on creators(id, username, niche) where status = 'active';


set enable_seqscan = off;

explain analyze
with creator_totals as(
	select
		c.username,
		c.niche,
		count(e.engagement_id) as total_reactions
	from creators c 
	join posts p on c.id = p.creator_id
	join engagements e on p.post_id = e.post_id
	where c.status = 'active'
	group by c.username, c.niche	
),
platform_avg as (
	select avg(total_reactions) as avg_reactions
	from creator_totals
)
select 
	ct.username,
	ct.niche,
	ct.total_reactions
from creator_totals ct
where ct.total_reactions > (select avg_reactions from platform_avg)
order by ct.total_reactions desc
limit 10;

set enable_seqscan = on;