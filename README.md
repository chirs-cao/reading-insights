# 阅读轨迹 · Reading Insights

**这一年，翻过这么多本书，你一直想弄明白什么？**

Reading Insights 是一款主要面向微信读书的阅读分析技能。它把散落在不同书里的划线、想法和书评放在一起，找出你反复追问的问题，再回到书中寻找答案。你可以先在对话里看一份阅读复盘，也可以生成一本能翻页、能离线打开的 HTML 年报。

你可以在支持 Agent Skills 的 AI 工具中安装它。如果你在其他平台读书，也可以直接上传书单、摘录或个人笔记。

[快速开始](#快速开始) · [试试这些提问](#试试这些提问) · [查看分析规则](reading-insights/references/analysis.md)

## 年报预览

这六张截图来自同一份翻页版年报，已隐去昵称。点击图片可查看大图。

| 年报封面 | 阅读时长前十 | 阅读主线 |
| :---: | :---: | :---: |
| ![年报封面](reading-insights/assets/preview-cover.jpg) | ![阅读时长前十](reading-insights/assets/preview-books.jpg) | ![阅读主线](reading-insights/assets/preview-themes.jpg) |

| 主线拆解 | 不同书籍之间的隐藏联系 | 年度阅读书签 |
| :---: | :---: | :---: |
| ![主线拆解](reading-insights/assets/preview-questions.jpg) | ![不同书籍之间的隐藏联系](reading-insights/assets/preview-insight.jpg) | ![年度阅读书签](reading-insights/assets/preview-bookmark.jpg) |


## 快速开始

### 1. 安装 Reading Insights

如果你的 AI 工具支持从 GitHub 安装技能，可以把这段话发给它。

> 请帮我安装 https://github.com/chirs-cao/reading-insights/tree/main/reading-insights 里的 Reading Insights 技能，并检查 SKILL.md、references、assets 和 scripts 是否齐全。

也可以在仓库首页选择 **Code → Download ZIP**。解压后，按照所用工具的安装说明，导入包含 [SKILL.md](reading-insights/SKILL.md) 的内层 `reading-insights` 文件夹。

### 2. 选择阅读数据来源

**使用微信读书**

要直接读取账号里的记录，请先安装腾讯的 [微信读书 Skills](https://github.com/Tencent/WeChatReading)。如果电脑上已有 `npx`，可以在终端运行下面的命令。

~~~bash
npx skills add Tencent/WeChatReading -g
~~~

然后前往[微信读书授权页面](https://weread.qq.com/r/weread-skills)获取 API Key，按官方说明在本地设置环境变量 `WEREAD_API_KEY`。配置完成后，微信读书 Skills 负责获取阅读统计、划线和笔记，Reading Insights 负责分析这些记录并生成报告。

**直接上传阅读记录**

如果你已有导出的文件，或者平时在其他平台读书，可以跳过微信读书的安装和授权，直接把书单、摘录、书评或笔记上传到对话中。尽量保留书名和日期，并把书中原文和自己的想法分开。

只有书名和阅读时长，也能看出你在哪些书上花了最多时间。如果想回顾自己的看法如何变化，最好再附上不同时期写下的笔记。

### 3. 生成第一份报告

> 请用 Reading Insights 分析我今年的微信读书记录，找出我反复思考的问题。每条主线都请列出书籍和具体依据，最后帮我生成一份可离线打开的 HTML 年报。

如果已上传文件，把“我今年的微信读书记录”换成“我上传的阅读记录”即可。

生成互动报告需要 AI 工具能运行 **Python 3.9 或更高版本**。渲染脚本只使用 Python 标准库。打开生成的 HTML 文件，就能用滑动、滚轮或方向键翻页，通过目录跳转，并把最后一页的阅读书签保存为图片。

## 报告里能看到什么

| 模块 | 它帮你回看什么 |
| --- | --- |
| 阅读轨迹 | 哪些书陪伴你最久？哪些书隔了几个月又被翻开？ |
| 年度阅读主线 | 最多提炼三条主线。每条从一个大问题出发，拆成几个子问题，逐一展开，最后综合回答。 |
| 不同书籍之间的隐藏联系 | 一本书里的方法，能帮你看懂另一本书里的什么难题？ |
| 认知变化 | 对同一件事，你过去怎么想？后来补充、怀疑或修正了什么？ |
| 你的思考方式 | 你怎样举例、提出反驳，或给作者的说法找到另一种解释？ |
| 年度阅读书签 | 从不同主线里提炼你反复想弄清的事，用一个关键词和几段阅读记忆收尾。 |

报告会按材料取舍。划线能说明你留意过一句话，但无法单独证明你认同它。如果只有一次明确的反思，报告就只讲那一次。缺少共同线索时，也可以用一段具体的阅读往事收尾。

## 了解实现

[技能入口](reading-insights/SKILL.md) · [分析规则](reading-insights/references/analysis.md) · [写作规则](reading-insights/references/report.md) · [互动报告格式](reading-insights/references/html.md) · [渲染脚本](reading-insights/scripts/render.py) · [网页模板](reading-insights/assets/report.html)
