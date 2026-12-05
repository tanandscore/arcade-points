-- Migration 173 (Upgrade 173): HEATLINE (was New Veridian Syndicate) (free 3D open-world street racing and police pursuit game).
-- If the game already exists this only renames it and keeps your on/off switch. A new game is added SWITCHED OFF. Turn it on from Admin > Command Centre > Games (flip "Active"), or run the last line below. Safe to run again.
insert into public.games (slug, name, icon, category, accent_color, tagline, component_key, access_type, subscription_plan_id, price_paise, price_display, sort_order, is_active)
values ('syndicate', 'HEATLINE', '🔥', 'Racing', '#ffc34d', 'Race real supercars through a full 3D city, outrun five levels of police heat and climb the Top 15. Free.', 'syndicate', 'free', null, null, null, 33, false)
on conflict (slug) do update set name = excluded.name, icon = excluded.icon, category = excluded.category, accent_color = excluded.accent_color, tagline = excluded.tagline, component_key = excluded.component_key, access_type = excluded.access_type, sort_order = excluded.sort_order;
-- To switch it on without the admin screen:
-- update public.games set is_active = true where slug = 'syndicate';
