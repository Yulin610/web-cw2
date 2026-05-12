# CW2 Search Engine 人工验证操作手册

本文档用于人工检查 `cw2` Python 搜索引擎项目是否满足作业要求。验证对象包括：环境安装、命令行交互、爬虫构建索引、索引加载、单词打印、多词搜索、边界情况、索引文件和自动化测试。

## 1. 验证前准备

### 1.1 进入项目目录

在 PowerShell 或 CMD 中执行：

```powershell
cd D:\4\web\cw2
```

确认当前目录下包含以下内容：

```text
src/
tests/
data/
requirements.txt
README.md
VIDEO_SCRIPT.md
```

### 1.2 安装依赖

```powershell
python -m pip install -r requirements.txt
```

预期结果：安装或显示已安装以下依赖：

```text
requests
beautifulsoup4
pytest
pytest-cov
```

如果出现网络问题，可稍后重试；如果提示权限问题，可使用管理员终端或虚拟环境。

## 2. 源码结构人工检查

请检查 `src` 目录下是否包含以下文件：

```text
src/crawler.py
src/indexer.py
src/search.py
src/main.py
src/__init__.py
```

### 2.1 `crawler.py` 检查点

人工确认以下功能点存在：

- 使用 `requests` 发送 HTTP 请求。
- 使用 `BeautifulSoup` 解析 HTML。
- 起始地址为 `https://quotes.toscrape.com/`。
- 使用 `li.next a` 查找下一页链接。
- 没有下一页链接时停止爬取。
- 使用 `time.sleep(6)` 或常量 `POLITENESS_DELAY_SECONDS = 6` 保证礼貌间隔。
- 对 `requests.exceptions.RequestException` 有异常处理或重试逻辑。
- 返回结构为 `{url: text}`。

### 2.2 `indexer.py` 检查点

人工确认以下功能点存在：

- 使用正则表达式提取单词。
- 对文本执行 `.lower()`，保证大小写不敏感。
- 构建倒排索引结构：

```text
{word: {url: {freq: int, positions: list}}}
```

- 使用 `enumerate` 记录词在页面文本中的位置。
- 提供 `save_index` 保存 JSON。
- 提供 `load_index` 加载 JSON。

### 2.3 `search.py` 检查点

人工确认以下功能点存在：

- `print_word(index, word)` 能输出词频和位置。
- 不存在的词返回或显示 `Word not found`。
- `find_pages(index, words)` 使用 URL 集合交集实现多词 AND 搜索。
- 空查询或不存在词返回空列表。

### 2.4 `main.py` 检查点

人工确认命令行支持以下命令：

```text
build
load
print <word>
find <words...>
exit
```

同时确认：未加载索引时执行 `print` 或 `find`，会提示：

```text
Index not loaded. Please use 'load' first.
```

## 3. 命令行功能人工验证

### 3.1 启动程序

在项目根目录执行：

```powershell
python src/main.py
```

预期看到类似输出：

```text
Simple Search Engine CLI
Available commands: build, load, print <word>, find <words...>, exit
>
```

## 4. 边界情况验证：未加载索引时搜索

在程序提示符中输入：

```text
print life
```

预期输出：

```text
Index not loaded. Please use 'load' first.
```

继续输入：

```text
find life love
```

预期输出：

```text
Index not loaded. Please use 'load' first.
```

验证结论：程序能阻止用户在未加载索引时进行搜索。

## 5. 加载示例索引验证

项目已提供示例索引文件：

```text
data/index.json
```

在程序提示符中输入：

```text
load
```

预期输出类似：

```text
Index loaded from D:\4\web\cw2\data\index.json
```

## 6. `print <word>` 单词查询验证

### 6.1 查询存在的词

输入：

```text
print life
```

预期输出应包含：

```text
Word: life
https://quotes.toscrape.com/
freq
positions
```

说明：只要输出中包含 URL、频率 `freq` 和位置 `positions`，即可认为该功能正常。

### 6.2 查询大小写不敏感

输入：

```text
print LIFE
```

预期：结果应与 `print life` 逻辑一致，输出中的词会被规范化为小写：

```text
Word: life
```

### 6.3 查询不存在的词

输入：

```text
print thisworddoesnotexist
```

预期输出：

```text
Word not found
```

### 6.4 查询特殊字符

输入：

```text
print !!!
```

预期输出：

```text
Word not found
```

## 7. `find <words...>` 多词 AND 查询验证

### 7.1 单词搜索

输入：

```text
find life
```

预期输出类似：

```text
Matching pages:
https://quotes.toscrape.com/
https://quotes.toscrape.com/page/2/
```

说明：实际 URL 数量取决于当前 `data/index.json` 的内容。如果运行过 `build`，索引会被真实爬取结果覆盖，输出可能更多。

### 7.2 多词 AND 搜索

输入：

```text
find life inspiration
```

预期：只返回同时包含 `life` 和 `inspiration` 的页面。例如示例索引中应返回：

```text
Matching pages:
https://quotes.toscrape.com/
```

### 7.3 多词无交集

输入：

```text
find inspiration notexistingword
```

预期输出：

```text
No pages found containing all query words.
```

### 7.4 空参数验证

输入：

```text
find
```

预期输出：

```text
Please provide one or more words to find.
```

## 8. `build` 构建真实索引验证

注意：`build` 会访问真实网站 `https://quotes.toscrape.com/`，并且每次页面请求之间至少等待 6 秒。该网站通常有多页，因此运行时间可能超过 1 分钟，这是正常现象。

### 8.1 执行构建

在程序提示符中输入：

```text
build
```

预期输出类似：

```text
Index built and saved to D:\4\web\cw2\data\index.json
```

如果出现网络异常，预期输出可能类似：

```text
Build failed: ...
```

这通常说明当前网络无法访问目标网站，或请求超时。

### 8.2 构建后立即查询

`build` 成功后，程序会把新索引保存在内存中，因此无需再次 `load`，可直接输入：

```text
print life
```

预期：输出真实网站中 `life` 的词频和位置。

再输入：

```text
find life love
```

预期：输出同时包含两个词的页面 URL；如果没有匹配页面，则输出无结果提示。

### 8.3 检查索引文件

打开文件：

```text
D:\4\web\cw2\data\index.json
```

人工检查 JSON 是否符合以下结构：

```json
{
  "word": {
    "https://quotes.toscrape.com/...": {
      "freq": 1,
      "positions": [0]
    }
  }
}
```

验证重点：

- 最外层 key 是单词。
- 单词统一为小写。
- 第二层 key 是页面 URL。
- 每个 URL 下包含 `freq` 和 `positions`。
- `positions` 是数字列表。

## 9. 自动化测试人工运行验证

### 9.1 使用 pytest 和覆盖率运行

在项目根目录执行：

```powershell
python -m pytest tests/ --cov=src --cov-report=term-missing
```

预期结果：

```text
23 passed
TOTAL ... 92%
```

覆盖率达到 85% 以上即可满足要求。

### 9.2 使用 unittest 运行

如果不使用覆盖率，也可以执行：

```powershell
python -m unittest discover -s tests
```

预期结果：

```text
OK
```

## 10. 视频录制材料检查

确认项目根目录存在：

```text
VIDEO_SCRIPT.md
```

该文件应包含英文 5 分钟视频台本，覆盖：

- 功能演示。
- 代码讲解。
- 测试演示。
- Git 提交历史说明。
- AI 批判性反思。

## 11. 退出程序

在命令行交互界面输入：

```text
exit
```

预期输出：

```text
Goodbye.
```

## 12. 常见问题与排查

### 12.1 `ModuleNotFoundError: No module named 'bs4'`

原因：未安装 `beautifulsoup4`。

解决：

```powershell
python -m pip install -r requirements.txt
```

### 12.2 `Build failed` 或网络超时

原因：网络无法访问 `https://quotes.toscrape.com/`，或连接超时。

解决：

- 检查网络连接。
- 浏览器打开 `https://quotes.toscrape.com/` 测试是否能访问。
- 稍后重试 `build`。

### 12.3 `print` 或 `find` 一直提示未加载

原因：还没有执行 `load` 或 `build`。

解决：先输入：

```text
load
```

或：

```text
build
```

### 12.4 `build` 执行很慢

这是正常现象。程序按照作业要求设置了至少 6 秒请求间隔，用于礼貌爬取。

## 13. 人工验收记录表

| 验证项 | 操作 | 预期结果 | 是否通过 |
| --- | --- | --- | --- |
| 安装依赖 | `python -m pip install -r requirements.txt` | 依赖安装成功 |  |
| 启动 CLI | `python src/main.py` | 显示命令提示符 |  |
| 未加载搜索 | `print life` | 提示先 load |  |
| 加载索引 | `load` | 成功加载 `data/index.json` |  |
| 打印存在词 | `print life` | 显示 URL、freq、positions |  |
| 打印不存在词 | `print missingword` | 显示 `Word not found` |  |
| 单词搜索 | `find life` | 返回匹配页面 |  |
| 多词 AND 搜索 | `find life inspiration` | 返回共同包含页面 |  |
| 无结果搜索 | `find life missingword` | 显示无匹配页面 |  |
| 构建索引 | `build` | 保存到 `data/index.json` |  |
| 自动化测试 | `python -m pytest tests/ --cov=src --cov-report=term-missing` | 全部通过且覆盖率 > 85% |  |
| 退出程序 | `exit` | 显示 `Goodbye.` |  |

## 14. 最终验收结论

如果以上项目均通过，则可以认为该项目满足以下核心要求：

- 使用 Python、`requests`、`BeautifulSoup4` 实现爬虫。
- 支持 `build`、`load`、`print <word>`、`find <words...>` 四个核心命令。
- 构建并保存符合要求的倒排索引。
- 搜索大小写不敏感。
- 爬虫包含至少 6 秒请求间隔。
- 有可运行的测试套件，覆盖率达到 85% 以上。
- 提供 README、索引文件和视频脚本材料。
