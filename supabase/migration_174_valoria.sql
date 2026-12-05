-- Migration 174 (Upgrade 174): SHADOW OF VALORIA, Act I (free 3D stealth-parkour game).
-- A new game is added SWITCHED OFF. Turn it on from Admin > Command Centre > Games (flip "Active"), or run the last line. Safe to run again.
insert into public.games (slug, name, icon, category, accent_color, tagline, component_key, access_type, subscription_plan_id, price_paise, price_display, sort_order, is_active)
values ('valoria', 'Shadow of Valoria', '🗡️', 'Action', '#c9a24a', 'Climb bell towers, blend into crowds and strike from the shadows in a sunset harbor city. Act I of The Ashen Ledger. Free.', 'valoria', 'free', null, null, null, 34, false)
on conflict (slug) do update set name = excluded.name, icon = excluded.icon, category = excluded.category, accent_color = excluded.accent_color, tagline = excluded.tagline, component_key = excluded.component_key, access_type = excluded.access_type, sort_order = excluded.sort_order;
-- To switch it on without the admin screen:
-- update public.games set is_active = true where slug = 'valoria';
