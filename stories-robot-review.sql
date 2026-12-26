-- Stories Robot review — run ONCE in SEPARATE Stories Supabase
-- (america-life-daily-stories, ref fvwruafwbvocowxyyjqw) SQL Editor.
-- NEVER newspaper project. No passwords/secrets in this file.
-- Robot reviews reader submissions continuously, every minute:
--   clearly good  -> approved
--   clearly bad   -> rejected WITH reason
--   doubtful/sensitive -> left pending = HOLD for Tanvir
-- Robot's OWN stories auto-publish separately (byline Stories Robot).
-- NOTE: heuristic checks only (completeness, length, links, spam words,
-- contact info, duplicates). It cannot prove a story true or original;
-- doubtful cases stay pending for Tanvir. Enable pg_cron first:
-- Dashboard > Database > Extensions > pg_cron (enable), then run this.

create extension if not exists pg_cron;

create or replace function public.ald_stories_robot_review()
returns jsonb language plpgsql security definer
set search_path = public, extensions as $$
declare r record; approved int := 0; rejected int := 0; held int := 0;
  reason text;
begin
  for r in select * from public.stories_submissions
           where status = 'pending' order by created_at limit 50 loop
    reason := null;
    if char_length(trim(r.body)) < 600 then
      reason := 'Thank you for your story. It is too short — please write the full story and submit again.';
    elsif r.body ~* '(whatsapp|telegram\.me|bit\.ly|free money|crypto giveaway|click here to earn)' then
      reason := 'Thank you. Spam or promotional content is not accepted.';
    elsif r.body ~ '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}' then
      reason := 'Thank you. Please remove personal contact information and submit again.';
    elsif exists (select 1 from public.stories_submissions x
                  where x.id <> r.id and x.status = 'approved'
                    and lower(trim(x.title)) = lower(trim(r.title))) then
      reason := 'Thank you. This story is already published on Stories.';
    end if;
    if reason is not null then
      update public.stories_submissions
         set status = 'rejected', reject_reason = reason, reviewed_at = now()
       where id = r.id;
      rejected := rejected + 1;
    elsif r.source_url is not null and r.photo_data is not null
          and char_length(trim(r.body)) >= 1200 then
      update public.stories_submissions
         set status = 'approved', reject_reason = null, reviewed_at = now()
       where id = r.id;
      approved := approved + 1;
    else
      held := held + 1;  -- doubtful: stays pending for Tanvir
    end if;
  end loop;
  return jsonb_build_object('approved', approved, 'rejected', rejected, 'held', held);
end $$;
revoke all on function public.ald_stories_robot_review() from public, anon, authenticated;

-- Every minute:
select cron.schedule('ald-stories-robot-review', '* * * * *',
  $$select public.ald_stories_robot_review()$$);
-- Check: select * from cron.job;  Stop: select cron.unschedule('ald-stories-robot-review');
