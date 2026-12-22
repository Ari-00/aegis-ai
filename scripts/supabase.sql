-- Run once in a new, dedicated Supabase project.
create extension if not exists vector with schema extensions;
create schema if not exists aegis;
revoke all on schema aegis from public, anon, authenticated;
insert into storage.buckets (id, name, public, file_size_limit)
values ('aegis-files', 'aegis-files', false, 4194304)
on conflict (id) do nothing;
do $$
begin
  if exists (select 1 from storage.buckets where id='aegis-files' and public) then
    raise exception 'aegis-files must be a private bucket';
  end if;
end $$;
