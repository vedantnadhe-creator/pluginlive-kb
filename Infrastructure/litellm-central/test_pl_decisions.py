"""Offline checks for the decision provider: python3 test_pl_decisions.py."""
import importlib.util
from pathlib import Path
import sys
import types
import unittest

for name in ('httpx', 'litellm', 'litellm.llms', 'litellm.llms.custom_llm'):
    sys.modules.setdefault(name, types.ModuleType(name))
if not hasattr(sys.modules['litellm.llms.custom_llm'], 'CustomLLM'):
    class CustomLLMError(Exception):
        def __init__(self, status_code, message):
            super().__init__(message)
            self.status_code = status_code
    sys.modules['litellm.llms.custom_llm'].CustomLLM = object
    sys.modules['litellm.llms.custom_llm'].CustomLLMError = CustomLLMError
spec = importlib.util.spec_from_file_location('pl_decisions', Path(__file__).with_name('pl_decisions.py'))
decisions = importlib.util.module_from_spec(spec)
spec.loader.exec_module(decisions)

MESSAGES = [
    {'role': 'system', 'content': 'Is a phone visible?'},
    {'role': 'user', 'content': [{'type': 'text', 'text': 'Webcam snapshot.'},
                                 {'type': 'image_url', 'image_url': {'url': 'data:image/jpeg;base64,QUJD'}}]},
]


class DecisionProviderTests(unittest.TestCase):
    def test_gemini_request_carries_question_image_and_resolution(self):
        question, parts = decisions.split_messages(MESSAGES)
        url, headers, body, _ = decisions.provider_request('gemini-decision-1', 'k', decisions.parse_questions(question), parts, 'low')
        self.assertEqual(url, decisions.GEMINI_URL)
        self.assertEqual(headers, {'x-goog-api-key': 'k'})
        self.assertEqual(body['questions'], {'answer': {'type': 'noul', 'instructions': 'Is a phone visible?'}})
        self.assertEqual(body['input'][1], {'type': 'image', 'data': 'QUJD', 'mime_type': 'image/jpeg', 'resolution': 'low'})

    def test_api_base_alone_moves_gemini_to_vertex(self):
        """Same task and deployment name, same body; only the address and the login differ."""
        question, parts = decisions.split_messages(MESSAGES)
        questions = decisions.parse_questions(question)
        vertex = 'https://aiplatform.googleapis.com/v1/projects/p/locations/global/decisions'
        studio = decisions.provider_request('gemini-decision-1', 'k', questions, parts, 'low')
        moved = decisions.provider_request('gemini-decision-1', 'k', questions, parts, 'low', vertex, 'tok')
        self.assertEqual(moved[:2], (vertex, {'Authorization': 'Bearer tok'}))
        self.assertEqual(moved[2:], studio[2:])

    def test_only_google_endpoints_are_accepted(self):
        self.assertFalse(decisions.is_vertex_url(decisions.GEMINI_URL))
        self.assertTrue(decisions.is_vertex_url('https://aiplatform.googleapis.com/v1/x'))
        self.assertTrue(decisions.is_vertex_url('https://asia-south1-aiplatform.googleapis.com/v1/x'))
        for bad in ('http://aiplatform.googleapis.com/v1', 'https://aiplatform.googleapis.com.evil.com/v1',
                    'https://evil.com/aiplatform.googleapis.com', 'https://aiplatform.googleapis.com@evil.com/', 'nonsense'):
            with self.assertRaises(decisions.CustomLLMError, msg=bad):
                decisions.is_vertex_url(bad)

    def test_vertex_endpoint_without_credentials_fails_explicitly(self):
        import asyncio
        with self.assertRaises(decisions.CustomLLMError) as caught:
            asyncio.run(decisions.vertex_token({'vertex_project': 'p'}))
        self.assertEqual(caught.exception.status_code, 500)

    def test_openai_request_uses_predicate_and_model_suffix(self):
        question, parts = decisions.split_messages(MESSAGES)
        url, headers, body, _ = decisions.provider_request('openai-decision-gpt-6-luna', 'k', decisions.parse_questions(question), parts, None)
        self.assertEqual(url, decisions.OPENAI_URL)
        self.assertEqual(body['model'], 'gpt-6-luna')
        self.assertEqual(body['questions'][0]['type'], 'predicate')
        self.assertEqual(body['input'][0]['content'][1], {'type': 'input_image', 'image_url': 'data:image/jpeg;base64,QUJD'})

    def test_vertex_request_keeps_evidence_and_asks_one_number_per_question(self):
        questions = decisions.parse_questions('{"questions": {"face": "Face?", "phone": "Phone?"}}')
        chat, fmt = decisions.vertex_request(questions, MESSAGES)
        self.assertEqual(chat[0]['role'], 'system')
        self.assertIn('face: Face?', chat[0]['content'])
        self.assertEqual(chat[1:], [MESSAGES[1]])
        schema = fmt['json_schema']['schema']
        self.assertEqual(schema['required'], ['face', 'phone'])
        self.assertEqual(schema['properties']['phone'], {'type': 'number'})

    def test_vertex_parse_and_bad_answers(self):
        usage = types.SimpleNamespace(prompt_tokens=300, completion_tokens=12)
        ok = types.SimpleNamespace(choices=[types.SimpleNamespace(message=types.SimpleNamespace(content='{"answer": 0.8}'))], usage=usage)
        self.assertEqual(decisions.parse_vertex(ok), ({'answer': 0.8}, 300, 12))
        for content in ('not json', '[0.8]', None):
            bad = types.SimpleNamespace(choices=[types.SimpleNamespace(message=types.SimpleNamespace(content=content))], usage=usage)
            with self.assertRaises(decisions.CustomLLMError):
                decisions.parse_vertex(bad)

    def test_vertex_deployment_without_project_fails_explicitly(self):
        import asyncio
        with self.assertRaises(decisions.CustomLLMError) as caught:
            asyncio.run(decisions.vertex_decide('vertex-decision-gemini-3.1-flash-lite', MESSAGES, {'answer': 'q'},
                                                {'vertex_project': 'p'}, 5))
        self.assertEqual(caught.exception.status_code, 500)

    def test_parsers_and_refusal(self):
        self.assertEqual(decisions.parse_gemini({'answers': {'answer': {'noul': 0.9}}, 'usage': {'total_input_tokens': 5}}), ({'answer': 0.9}, 5))
        self.assertEqual(decisions.parse_openai({'answers': [{'name': 'answer', 'type': 'predicate', 'probability': 0.1}],
                                                'usage': {'input_tokens': 7}}), ({'answer': 0.1}, 7))
        with self.assertRaises(decisions.CustomLLMError):
            decisions.parse_openai({'answers': [{'name': 'answer', 'type': 'refusal'}]})

    def test_response_names_the_answering_deployment(self):
        import json as _json
        message = types.SimpleNamespace(content=None)
        response = types.SimpleNamespace(choices=[types.SimpleNamespace(message=message, finish_reason=None)])
        decisions.litellm.Usage = lambda **kw: kw
        decisions.to_response(response, 'openai-decision-gpt-6-luna', {'answer': 'q'}, {'answer': 0.25}, 9)
        self.assertEqual(_json.loads(message.content), {'probability': 0.25, 'model': 'openai-decision-gpt-6-luna'})
        with self.assertRaises(decisions.CustomLLMError):
            decisions.to_response(response, 'gemini-decision-1', {'answer': 'q'}, {'answer': None}, 0)

    def test_several_named_questions_share_one_call(self):
        import json as _json
        q = _json.dumps({'questions': {'face': 'Face?', 'phone': 'Phone?'}})
        questions = decisions.parse_questions(q)
        _, parts = decisions.split_messages(MESSAGES)
        _, _, g, _ = decisions.provider_request('gemini-decision-1', 'k', questions, parts, 'low')
        self.assertEqual(g['questions'], {'face': {'type': 'noul', 'instructions': 'Face?'},
                                          'phone': {'type': 'noul', 'instructions': 'Phone?'}})
        _, _, o, _ = decisions.provider_request('openai-decision-gpt-6-luna', 'k', questions, parts, None)
        self.assertEqual([x['name'] for x in o['questions']], ['face', 'phone'])
        message = types.SimpleNamespace(content=None)
        response = types.SimpleNamespace(choices=[types.SimpleNamespace(message=message, finish_reason=None)])
        decisions.litellm.Usage = lambda **kw: kw
        decisions.to_response(response, 'gemini-decision-1', questions, {'face': 0.7, 'phone': 0.1}, 9)
        self.assertEqual(_json.loads(message.content), {'probabilities': {'face': 0.7, 'phone': 0.1}, 'model': 'gemini-decision-1'})
        with self.assertRaises(decisions.CustomLLMError):  # one answer missing = no verdict at all
            decisions.to_response(response, 'gemini-decision-1', questions, {'face': 0.7}, 9)

    def test_bad_question_sets_fail_explicitly(self):
        import json as _json
        for bad in ('{not json', _json.dumps({'questions': {}}), _json.dumps({'questions': {'Face': 'x'}}),
                    _json.dumps({'questions': {'answer': 'x'}}), _json.dumps({'questions': {'a': ''}}),
                    _json.dumps({'questions': {c: 'x' for c in 'abcdef'}}), _json.dumps({'questions': ['x']})):
            with self.assertRaises(decisions.CustomLLMError, msg=bad):
                decisions.parse_questions(bad)
        self.assertEqual(decisions.parse_questions('Is a phone visible?'), {'answer': 'Is a phone visible?'})

    def test_audio_goes_to_gemini_and_is_refused_by_openai(self):
        messages = [MESSAGES[0], {'role': 'user', 'content': [
            {'type': 'text', 'text': 'Answer audio.'},
            {'type': 'input_audio', 'input_audio': {'data': 'QUJD', 'format': 'webm'}}]}]
        question, parts = decisions.split_messages(messages)
        _, _, body, _ = decisions.provider_request('gemini-decision-1', 'k', decisions.parse_questions(question), parts, 'low')
        self.assertEqual(body['input'][1], {'type': 'audio', 'data': 'QUJD', 'mime_type': 'audio/webm'})
        with self.assertRaises(decisions.CustomLLMError):
            decisions.provider_request('openai-decision-gpt-6-luna', 'k', decisions.parse_questions(question), parts, None)
        with self.assertRaises(decisions.CustomLLMError):
            decisions.split_messages([MESSAGES[0], {'role': 'user', 'content': [
                {'type': 'input_audio', 'input_audio': {'data': 'QUJD', 'format': 'exe'}}]}])

    def test_bad_input_fails_explicitly(self):
        with self.assertRaises(decisions.CustomLLMError):
            decisions.split_messages([MESSAGES[1]])
        with self.assertRaises(decisions.CustomLLMError):
            decisions.split_messages([MESSAGES[0], {'role': 'user', 'content': [{'type': 'input_audio'}]}])
        with self.assertRaises(decisions.CustomLLMError):
            decisions.provider_request('gpt-6-luna', 'k', {'answer': 'q'}, [], None)


if __name__ == '__main__':
    unittest.main()
