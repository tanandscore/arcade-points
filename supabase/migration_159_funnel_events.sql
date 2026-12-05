-- Upgrade 159: allow four anonymous funnel counters in performance_events (no personal data).
-- Run once in the Supabase SQL editor. Old rows are still deleted after 90 days by migration_085.
alter table public.performance_events drop constraint if exists performance_events_metric_check;
alter table public.performance_events add constraint performance_events_metric_check
  check (metric in ('lcp','cls','ttfb','fid','load_time','game_launch','resource_count','funnel_view','funnel_play','funnel_finish','funnel_signup_click','funnel_demo_end'));

-- Handy report: run this to see the funnel per game for the last 7 days.
-- select path,
--   count(*) filter (where metric='funnel_view') as viewed,
--   count(*) filter (where metric='funnel_play') as pressed_play,
--   count(*) filter (where metric='funnel_finish') as finished_run,
--   count(*) filter (where metric='funnel_signup_click') as clicked_signup
-- from public.performance_events
-- where created_at > now() - interval '7 days' and metric like 'funnel_%'
-- group by path order by viewed desc;
