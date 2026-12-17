<p align="center">
  <a href="https://www.springing.top" target="blank">
    <img src="images/logo.png" alt="Logo" width="156" height="156">
  </a>
  <h2 align="center" style="font-weight: 600">Spring-Superstar</h2>
  <p align="center">
    学习通在线刷课脚本 超星 学习通 云端刷课
  </p>
</p>

本项目宗旨是帮助大学生们解放双手，根据教程操作后就可以完成刷课，简单易懂，仅需手机就可以使用

>如果本项目对希望各位同学们给本仓库点一个免费的Star或者给小春子点一个Follow 谢谢大家！

![截图](/images/star.png)

## 在 GitHub Actions 运行

1. 在仓库 **Settings → Secrets and variables → Actions → New repository secret** 添加下表四项。账号、密码和密钥请留在 Secrets 中，配置文件的 `username`、`password`、`course_list`、`key` 保持空白。曾提交过明文凭据的用户请先更换密码并重新生成密钥。
2. 直接编辑根目录 [config_template.ini](config_template.ini) 中已有的字段，保留其他配置和分节。工作流运行 `python main.py -c config_template.ini`。提交到 main 会立即触发运行，建议先确认 `submit=false`。
3. 在 **Actions → 刷课 → Run workflow** 手动运行，或等待每天北京时间 08:00 的定时任务。首次使用 Fork 需先启用 Actions。可在运行日志的「运行课程」步骤检查结果。

| Secret | 填写内容 |
| --- | --- |
| CHAOXING_USERNAME | 学习通账号 |
| CHAOXING_PASSWORD | 登录密码 |
| CHAOXING_COURSE_LIST | 课程 ID，多个用英文逗号分隔，如 `12345,67890` |
| AI_API_KEY | 下方 endpoint 对应平台的 API 密钥，直接填原值 |

### 视频与 AI 答题

```ini
[common]
auto_video=true

[tiku]
provider=AI
endpoint=https://api.deepseek.com/v1
model=deepseek-v4-flash
check_llm_connection=true
submit=false
```

- 改为 `auto_video=false` 跳过视频及其音频重试。已开放的章节测验仍会处理，直播、阅读等任务保持原逻辑。若后续章节要求先完成视频，关闭播放不会解锁它。
- 使用其他兼容 OpenAI Chat Completions 的服务时，同时修改 `endpoint`、`model` 和 `AI_API_KEY`。题干和选项会发送给该服务，调用可能收费。仅使用可信地址，并遵守课程要求。
- 保持 `provider=AI` 单独启用。启动后应看到「AI 单选自检通过」，表示模型答对了测试题且程序能解析选项。失败时先检查密钥、余额、模型权限和接口地址。自检通过不代表实际题目一定答对。
- 默认 `submit=false` 只保存，看到「保存答题成功」后去学习通核对。确认需要自动提交再设为 `submit=true`。AI 未返回有效答案时，整份测验本次不保存也不提交，避免随机作答。重试仍失败时工作流报错。公开仓库的日志可能包含课程和题目内容，建议使用私有仓库。

## 赞助
>如果觉着代码对你有帮助，可以赞赏一下开发者

![截图](/images/reward.jpg)
