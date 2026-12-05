-- Migration 102: Nightrun (free 3D open-city street racing game) goes live. Safe to run again.
insert into public.games (slug, name, icon, category, accent_color, tagline, component_key, access_type, subscription_plan_id, price_paise, price_display, sort_order, is_active)
values ('nightrun', 'Nightrun', '🚓', 'Racing', '#ffb23a', 'Race and escape police through a huge city with rivers, bridges and forest shortcuts.', 'nightrun', 'legend', null, null, null, 12, true)
on conflict (slug) do update set name = excluded.name, icon = excluded.icon, category = excluded.category, accent_color = excluded.accent_color, tagline = excluded.tagline, component_key = excluded.component_key, access_type = excluded.access_type, sort_order = excluded.sort_order, is_active = excluded.is_active;
