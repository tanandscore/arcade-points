-- Migration 186: lock down the four points / XP / streak functions.
-- They are SECURITY DEFINER and were callable by anyone with the public key (even signed-out),
-- which let a player give any account any number of points from the browser console.
-- The server now calls them with the service key (lib/supabaseServer.js createCounterSupabase),
-- so nobody else needs access. Deploy the app change FIRST, then run this.
revoke execute on function public.increment_lifetime_points(uuid, integer) from public, anon, authenticated;
revoke execute on function public.increment_platform_xp(uuid, integer) from public, anon, authenticated;
revoke execute on function public.increment_season_xp(uuid, text, integer) from public, anon, authenticated;
revoke execute on function public.update_longest_streak(uuid, integer) from public, anon, authenticated;
grant execute on function public.increment_lifetime_points(uuid, integer) to service_role;
grant execute on function public.increment_platform_xp(uuid, integer) to service_role;
grant execute on function public.increment_season_xp(uuid, text, integer) to service_role;
grant execute on function public.update_longest_streak(uuid, integer) to service_role;
