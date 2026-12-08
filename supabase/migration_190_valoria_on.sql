-- Switch Shadow of Valoria ON (it shipped switched off in migration 174 and was never enabled).
update games set is_active = true where slug = 'valoria';
