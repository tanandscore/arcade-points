-- Migration 187: the seven first Power Pass games become free "Retro" games (the store catalogue in lib/catalog.js decides the tier;
-- this keeps the database rows in step).
update public.games set access_type = 'free', subscription_plan_id = null, category = 'Retro'
where slug in ('skylinesiege','hollowdeep','starlinevanguard','emberdeck','ironbloomclash','lumentrail','gloamreach');
