-- Migration 185: Cinderline (Legend Pass 3D squad shooter) goes live. Safe to run again.
insert into public.games (slug, name, icon, category, accent_color, tagline, component_key, access_type, subscription_plan_id, price_paise, price_display, sort_order, is_active)
values ('cinderline', 'Cinderline', '🔥', 'Shooter', '#ff8a3a', 'Hold a night plaza against the Ash Cult through five waves, then face their Warden.', 'cinderline', 'legend', null, null, null, 13, true)
on conflict (slug) do update set name = excluded.name, icon = excluded.icon, category = excluded.category, accent_color = excluded.accent_color, tagline = excluded.tagline, component_key = excluded.component_key, access_type = excluded.access_type, sort_order = excluded.sort_order, is_active = excluded.is_active;
