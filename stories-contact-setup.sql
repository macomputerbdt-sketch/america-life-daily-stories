-- Stories Version 9.10 contact — run ONCE in SQL Editor of the SEPARATE
-- Stories Supabase project ONLY (america-life-daily-stories,
-- ref fvwruafwbvocowxyyjqw). NEVER in the newspaper project.
-- No passwords in this file. Safe to re-run.
-- Contact messages: sender email admin-only, never public. Owner replies
-- from Stories Admin (Gmail compose). Separate from newspaper contact.

create table if not exists public.stories_contact_messages (
  id uuid primary key default gen_random_uuid(),
  created_at timestamptz not null default now(),
  name text not null check (char_length(trim(name)) between 2 and 80),
  email text not null check (char_length(email) <= 160 and email like '%@%'),
  subject text not null check (char_length(trim(subject)) between 3 and 160),
  message text not null check (char_length(trim(message)) between 10 and 5000)
);
alter table public.stories_contact_messages enable row level security;
revoke all on public.stories_contact_messages from anon, authenticated;

create or replace function public.ald_stories_contact_submit(
  p_name text, p_email text, p_subject text, p_message text)
returns jsonb language plpgsql security definer
set search_path = public, extensions as $$
begin
  if (select count(*) from public.stories_contact_messages
      where created_at > now() - interval '1 hour') >= 30 then
    return jsonb_build_object('ok', false,
      'error', 'Too many messages right now. Please try again later.');
  end if;
  if exists (select 1 from public.stories_contact_messages
      where lower(email) = lower(trim(p_email))
        and lower(subject) = lower(trim(p_subject))
        and created_at > now() - interval '24 hours') then
    return jsonb_build_object('ok', false,
      'error', 'This message was already sent today.');
  end if;
  insert into public.stories_contact_messages (name, email, subject, message)
  values (trim(p_name), trim(p_email), trim(p_subject), trim(p_message));
  return jsonb_build_object('ok', true);
exception when check_violation then
  return jsonb_build_object('ok', false,
    'error', 'Please check the form fields and try again.');
end $$;

create or replace function public.ald_stories_contact_list(p_password text)
returns jsonb language plpgsql security definer
set search_path = public, extensions as $$
begin
  if not public.ald_stories_check_admin(p_password) then
    return jsonb_build_object('ok', false, 'error', 'owner only');
  end if;
  return jsonb_build_object('ok', true, 'messages', coalesce((
    select jsonb_agg(to_jsonb(m) order by m.created_at desc)
    from (select * from public.stories_contact_messages
          order by created_at desc limit 200) m), '[]'::jsonb));
end $$;

create or replace function public.ald_stories_contact_delete(
  p_password text, p_id uuid)
returns jsonb language plpgsql security definer
set search_path = public, extensions as $$
begin
  if not public.ald_stories_check_admin(p_password) then
    return jsonb_build_object('ok', false, 'error', 'owner only');
  end if;
  delete from public.stories_contact_messages where id = p_id;
  return jsonb_build_object('ok', true);
end $$;

grant execute on function public.ald_stories_contact_submit(text,text,text,text) to anon;
grant execute on function public.ald_stories_contact_list(text) to anon;
grant execute on function public.ald_stories_contact_delete(text,uuid) to anon;
