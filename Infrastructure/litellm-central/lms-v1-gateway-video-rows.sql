-- Video suggestion (GPT maker) and checking (Gemini checker) go through the gateway. The direct rows stay, disabled, for rollback.
begin;
insert into llm_provider_configs (application_feature, provider, api_key, base_url, default_model, enabled, priority, provider_key, label, metadata, capabilities)
select v.f, 'litellm', g.api_key, g.base_url, v.m, true, 1, 'litellm', v.l, '{}'::jsonb, g.capabilities
  from (select * from llm_provider_configs where provider='litellm' and application_feature='global' limit 1) g,
       (values ('ai-video-suggest','pl/lms-video-search','PluginLive gateway - video suggestion'),('ai-video-checker','pl/lms-video-check','PluginLive gateway - video checking')) v(f,m,l)
 where not exists (select 1 from llm_provider_configs c where c.provider='litellm' and c.application_feature=v.f);
update llm_provider_configs set enabled=false, updated_at=now()
 where enabled and provider in ('openai','gemini') and application_feature in ('ai-video-suggest','ai-video-checker');
select application_feature,provider,enabled,default_model from llm_provider_configs where application_feature like 'ai-video%' order by 1,3;
commit;
