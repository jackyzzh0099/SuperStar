import json
import os
import unittest
from unittest.mock import patch, Mock

import httpx

from api.answer import AI
from main import init_chaoxing, load_config_from_file, process_job, StudyResult


class CloudTest(unittest.TestCase):
    def setUp(self):
        env = dict(GITHUB_ACTIONS="true", CHAOXING_USERNAME="test",
                   CHAOXING_PASSWORD="test", CHAOXING_COURSE_LIST="1, 2", AI_API_KEY="fake")
        context = patch.dict(os.environ, env)
        context.start()
        self.addCleanup(context.stop)
        common, config, _ = load_config_from_file("config_template.ini")
        self.assertEqual(common["course_list"], ["1", "2"])
        self.assertEqual(config["key"], "fake")
        config.update(provider="AI", min_interval_seconds="0", check_llm_connection="false",
                      endpoint="https://example.org/v1", model="mock", delay=0, http_proxy="")
        self.cx = init_chaoxing(common, config)
        self.ai = self.cx.tiku
        self.assertIsInstance(self.ai, AI)
        self.addCleanup(self.ai.client.close)

    def test_deepseek_flash(self):
        self.ai.endpoint = "https://api.deepseek.com"
        self.ai.model = "deepseek-flash"
        self.assertEqual(self.ai._completion_kwargs()["extra_body"]["thinking"]["type"], "disabled")

    def test_choices(self):
        q = dict(type="multiple", options="A. 10\nB. 1\nC. 2")
        for raw, expected in [('{"Answer":["2","1"]}', "BC"),
                              ('{"answer":"CA"}', "AC"), ('{"Answer":["A","Z"]}', None)]:
            self.assertEqual(self.ai.parse_answer(q, raw), expected)
        self.assertEqual(self.ai.parse_answer(dict(type="judgement"), '{"Answer":false}'), "false")
        self.assertIsNone(self.ai.parse_answer(dict(type="judgement"), '{"Answer":"不确定"}'))
        self.assertEqual(self.ai.parse_answer(dict(type="completion"), '{"Answer":[1,2]}'), "1\n2")

    @patch("api.base.SessionManager.get_session")
    @patch("api.base.decode_questions_info")
    def test_request_to_form(self, decode, session):
        replies = iter(['{"Answer":"B"}', '```json\n{"Answer":["B"]}\n```', '{"Answer":"2"}', '{}'])

        def reply(request):
            self.assertEqual(request.url.path, "/v1/chat/completions")
            self.assertIn("1+1", json.loads(request.content)["messages"][1]["content"])
            message = {"role": "assistant", "content": next(replies)}
            return httpx.Response(200, json={"choices": [{"message": message, "finish_reason": "stop", "index": 0}]})

        self.ai.client.close()
        self.ai.client = self.ai.client.copy(http_client=httpx.Client(transport=httpx.MockTransport(reply)))
        self.addCleanup(self.ai.client.close)
        self.assertTrue(self.ai.check_llm_connection())
        http = session.return_value
        http.get.return_value = Mock(status_code=200, text="quiz")
        http.post.return_value = Mock(status_code=200, json=lambda: dict(status=True, msg="ok"))
        for submit, flag in [(False, "1"), (True, ""), (True, None)]:
            self.ai.SUBMIT = submit
            http.post.reset_mock()
            decode.return_value = dict(questions=[dict(id="9", title="1+1", type="single",
                options="A. 12\nB. 2", answerField={"answertype9": "0"})])
            result = self.cx.study_work(dict(clazzId=1, courseId=2), dict(jobid="work-1", enc=""),
                                        dict(knowledgeid=1, ktoken="", cpi=1))
            if flag is None:
                self.assertEqual(result, StudyResult.ERROR)
                http.post.assert_not_called()
            else:
                self.assertEqual(result, StudyResult.SUCCESS)
                form = http.post.call_args.kwargs["data"]
                self.assertEqual((form["answer9"], form["pyFlag"]), ("B", flag))

    def test_video(self):
        self.cx.study_video = Mock(return_value=StudyResult.SUCCESS)
        self.cx.study_work = Mock(return_value=StudyResult.SUCCESS)
        for enabled in [False, True]:
            self.cx.kwargs["auto_video"] = enabled
            for kind in ["video", "workid"]:
                process_job(self.cx, {"title": "test"}, dict(type=kind, jobid="1"), {}, 1)
            self.assertEqual(self.cx.study_video.call_count, int(enabled))
        self.assertEqual(self.cx.study_work.call_count, 2)
