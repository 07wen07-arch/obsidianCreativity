# obsidianCreativity

用 [`textbook-to-obsidian`](skills/textbook-to-obsidian/SKILL.md) 把教材和讲义整理成能在 Obsidian 里连续阅读的 Markdown 笔记。给 Codex 一份教材和几篇自己写过的笔记，它会先看你怎么命名、分段、举例和串联小节，再接着写。

## 试写一节

把教材和笔记库放在 Codex 可以访问的位置。下面的书名、目录和章节可以换成自己的。

```text
用 $textbook-to-obsidian 读取《基础会计》PDF 和“会计学基础”目录。
参考我写的“资产”和“负债”，先试写“所有者权益”这一篇。
保留已有正文，自拟例题要标明，标出教材出处。
```

确认写法后，可以继续指定范围和学习重点。

```text
用 $textbook-to-obsidian 按刚才的写法补齐第四至十二章，跳过第十三章。
重点讲会计分录，解释每笔业务为什么这样借、这样贷。
最后检查例题金额、图片和“下一节”链接。
```

可以把[自拟例题及格式样例](skills/textbook-to-obsidian/references/notes.md)当作没有现成笔记时的起点。每篇末尾用 Obsidian 注释记录出处，在 Markdown 源码中可以查看。

## 安装到 Codex

下载仓库并解压，把整个 [textbook-to-obsidian](skills/textbook-to-obsidian) 文件夹复制到个人技能目录 `~/.codex/skills/`。如果设置了 `CODEX_HOME`，改用该目录下的 `skills/`。已有同名技能时先比较内容，保留自己的修改。

安装后确认文件位于 `~/.codex/skills/textbook-to-obsidian/SKILL.md`。重新启动 Codex，在新对话中输入 `$textbook-to-obsidian` 即可调用。

## 单独检查笔记

[检查脚本](skills/textbook-to-obsidian/scripts/check_notes.py) 只读文件，使用 Python 3.10 或更高版本的标准库。在仓库根目录执行，按实际情况替换路径。

```sh
python skills/textbook-to-obsidian/scripts/check_notes.py "笔记库根目录" "会计学基础/第三章" --sources --chain "会计学基础/第三章/3 账户与复式记账.md"
```

- 默认在全库查找链接和嵌入目标，仅报告指定范围中的问题。
- `--sources` 检查是否有非空的 `%% 来源：… %%` 注释。出处是否准确仍需对照教材。
- `--chain` 从指定笔记沿“下一节”检查循环和遗漏。使用其他导航方式时省略该选项。

仓库仅包含技能、说明和自拟示例。教材、截图与个人笔记由使用者在自己的环境中提供。
