-- LMS v1 UAT: text AI goes only to the LLM gateway. Untouched on purpose: ai-video-suggest / ai-video-checker /
-- ai-video-listen (on hold), the global gemini row (speech reads its key), voice, STT and video-generation rows.
begin;
update llm_provider_configs set default_model='pl/lms-general', priority=0, updated_at=now()
 where provider='litellm' and application_feature='global';
insert into llm_provider_configs (application_feature, provider, api_key, base_url, default_model, enabled, priority, provider_key, label, metadata, capabilities)
select f, 'litellm', g.api_key, g.base_url, 'pl/lms-long-form', true, 1, 'litellm', 'PluginLive gateway - '||f, '{}'::jsonb, g.capabilities
  from (select * from llm_provider_configs where provider='litellm' and application_feature='global' limit 1) g, unnest(array['ai-interview','generate-topics']) f
 where not exists (select 1 from llm_provider_configs c where c.provider='litellm' and c.application_feature=f);
update llm_provider_configs set enabled=false, updated_at=now()
 where enabled and ((application_feature='global' and provider in ('lovable','openai','nvidia','deepseek','glm'))
    or (application_feature in ('simulation-turn','transcribe-audio') and provider='gemini'));
select application_feature, provider, enabled, priority, default_model from llm_provider_configs
 where application_feature in ('global','ai-interview','generate-topics','simulation-turn','transcribe-audio') or application_feature like 'ai-video%' order by enabled desc,1,4;
commit;
