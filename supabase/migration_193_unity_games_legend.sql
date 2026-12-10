-- Migration 193: the two Unity games move into Legend Pass. Safe to run again.
update public.games set subscription_plan_id = 'premium_plus' where slug in ('midnightburnunity', 'wrathofolympusunity');
