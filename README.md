# Minerva · 《漩涡之在》

> 《漩涡之在》——以「关系先于实体」为核心的关系本体论写作计划，涵盖哲学、科学、艺术与日常生活的交叉视域。

站点：<https://www.cloudhan.me>　｜　作者：韩兴宇（Xingyu Han）

## 这个站在做什么

一句话：**把一部哲学书稿拆成可以单独读的部分，全部放在线上，让人不必先读完二百七十页才能判断值不值得读。**

《漩涡之在》并不试图颠覆绵延两千年的形而上学传统。恰恰相反，它要在历代前贤的肩膀上，完成一次面向现代的重构：存在不是实体，而是持续交换维持的动态过程。围绕这个命题，站上分成两半——书稿本体，和书稿之外的写作。

### 书稿

入口在 [`/vortex/`](https://www.cloudhan.me/vortex/)。《漩涡之在——一场哲学侦探的真相求索》借一个侦探故事的骨架，从实体论的失败开始，经由关系优先、涌现、上行与下行因果，一路推到物理、生命、意识、社会与语言。

- 十九篇章节在线，已按 3.8 修订稿校订（书稿此后已出到 3.17，在线正文未同步）；
- 三种读法：只有半小时（序章与第一章）、想看方法怎么落地（第二至第四章）、只要结论（第十六、十七章）；
- 全本 PDF（3.17 版，270 页）在 [Zenodo](https://doi.org/10.5281/zenodo.23754111)，CC BY 4.0；
- 英文预印本 [*The Vortex of Being*](https://doi.org/10.5281/zenodo.23733500)，亦收入 PhilArchive。

### 书外的四条写作线

导读在 [`/essays/`](https://www.cloudhan.me/essays/)。它们不是书稿的草稿，也不是附录，而是同一套关系动力学的四种不同用法，所以体例与读法各不相同：

| 板块 | 篇数 | 是什么 | 怎么读 |
|---|---|---|---|
| [看见漩涡](https://www.cloudhan.me/categories/) | 55 | 书稿的分章普及版，一篇只讲一个论点，八百到一千二百字 | 按顺序读，顺序就是论证推进的次序 |
| [哲学对话篇](https://www.cloudhan.me/categories/) | 18 | 与十七位哲学家的虚构对话 | 挑人在意的读 |
| [人文篇](https://www.cloudhan.me/categories/) | 6 | 书外的独立作品 | 随手翻 |
| [交叉视域](https://www.cloudhan.me/categories/) | 6 | 方法论向其他领域的延伸 | 当方法样本读 |

另有「漩涡之在」分类，是书稿章节的连载存档。[`/archive/`](https://www.cloudhan.me/archive/) 按时间、[`/tags/`](https://www.cloudhan.me/tags/) 按标签，各有一套索引。

## 站内功能

- **中文模糊搜索**：全站文章建一份 JSON 索引，前端匹配，不依赖外部服务
- **目录悬浮窗与阅读进度**：长文右侧挂章节锚点，显示读到哪儿
- **深浅色跟随系统**：不设手动开关，跟着操作系统走
- **Mermaid 图表**：正文里可直接画流程图与时序图
- 归档、分类、标签三套入口，另有全站访客计数

## 怎么写、怎么发

纯 Jekyll 站点，GitHub Pages 原生构建，推 `main` 即上线，没有 CI 配置需要维护。文章放在 `_posts/`，文件名即日期；站点结构由 `_config.yml`、`_data/navigation.yml`、`_layouts/`、`_includes/` 决定，样式在 `_sass/tao/`。

改样式记得同步 `_includes/head.html` 里 `override.css?v={{ site.time }}` 的缓存参数——`.css` 走 Cloudflare，有四小时 TTL。

## 声明

> Blog Theme 来源于 [`jekyll-theme-tao`](https://github.com/vfvong/jekyll-theme-tao)。
>
> 书稿的构思与写作，有 DeepSeek 人工智能语言模型的帮助。所有的核心思想、论证判断和最终定稿，均由作者本人完成。
