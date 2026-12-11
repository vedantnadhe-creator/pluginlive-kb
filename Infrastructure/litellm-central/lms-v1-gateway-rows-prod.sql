-- LMS v1 PROD (banking_prod): text AI uses the gateway only, same rows as UAT. Run BEFORE the v1.1.126 code; safe with today's code.
\set ON_ERROR_STOP on
begin;
create table private.bak_llm_provider_configs_20261211 as table public.llm_provider_configs;
update llm_provider_configs set default_model='pl/lms-general', priority=0, updated_at=now()
 where provider='litellm' and application_feature='global';
insert into llm_provider_configs (application_feature, provider, api_key, base_url, default_model, enabled, priority, provider_key, label, metadata, capabilities)
select v.f, 'litellm', g.api_key, g.base_url, v.m, true, 1, 'litellm', 'PluginLive gateway - '||v.f, '{}'::jsonb, g.capabilities
  from (select * from llm_provider_configs where provider='litellm' and application_feature='global' limit 1) g,
       (values ('ai-interview','pl/lms-long-form'),('generate-topics','pl/lms-long-form'),('ai-video-suggest','pl/lms-video-search'),
               ('ai-video-checker','pl/lms-video-check'),('ai-video-listen','pl/banking-video-check')) v(f,m)
 where not exists (select 1 from llm_provider_configs c where c.provider='litellm' and c.application_feature=v.f);
-- Kept enabled on purpose: global gemini (voice and video generation read its key), youtube, elevenlabs, deepgram, sarvam, veo, runway.
update llm_provider_configs set enabled=false, updated_at=now()
 where enabled and ((application_feature='global' and provider in ('lovable','openai','nvidia','deepseek','glm'))
    or (provider in ('openai','gemini') and application_feature in ('ai-video-suggest','ai-video-checker','ai-video-listen','simulation-turn','transcribe-audio')));
select application_feature, provider, default_model, priority, enabled from llm_provider_configs order by enabled desc, 1, 4;
commit;
