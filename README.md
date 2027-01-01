# 黄绘莉律师个人网站

纯静态网站，没有构建步骤，也不加载任何第三方资源。首屏介绍律师本人，随后用一个货款案件的证据目录说明她怎么办案，再依次是其他案例、业务、工作方法、材料准备、常见问题和联系方式。

## 文件

```text
├─ index.html                     页面内容、SEO 和结构化数据
├─ styles.css                     全部样式，断点 1020px 和 720px
├─ script.js                      窄屏目录、证据目录、章节高亮、手机电话栏
├─ robots.txt / sitemap.xml       搜索引擎收录
├─ CNAME                          GitHub Pages 域名
├─ assets/
│  ├─ huang-huili-portrait.webp   首屏照片，1600×2000
│  ├─ huang-huili-profile.webp    关于区照片，1200×1500
│  ├─ og-cover.png                分享封面，1200×630
│  ├─ favicon.svg                 浏览器图标
│  └─ fonts/                      标题字体子集与 OFL 许可
├─ tools/
│  ├─ subset_font.py              按页面用字裁剪标题字体
│  └─ og-cover.html               分享封面源文件
└─ tests/test_site_structure.py   结构与合规检查
```

## 本地预览

```powershell
py -3 -m http.server 8081
```

访问 `http://localhost:8081/`。

## 修改文字后要重新裁剪字体

标题字体是朱雀仿宋，只打包了页面用到的字。标题里出现新字时需要重新生成，否则新字会显示成系统字体。

```powershell
pip install fonttools brotli
python tools/subset_font.py <ZhuqueFangsong-Regular.ttf 的路径>
```

字体原件从 [TrionesType/zhuque](https://github.com/TrionesType/zhuque/releases) 下载，采用 OFL 1.1 许可。

## 视觉规则

| 用途 | 颜色 |
|---|---|
| 页面底色 | `#F2F4F5` |
| 纸面 | `#FFFFFF` |
| 正文与深色区 | `#16243A` |
| 次要文字 | `#4A586B` |
| 分隔线 | `#C9D0D8` |
| 荧光笔 | `#FFE45C` |

- 标题用仿宋，正文用系统无衬线字体。
- 荧光黄是唯一的强调色，只用来划重点、标示当前状态和电话入口。
- 照片只用律师本人的，不加图库配图。

## 案例维护

- 首个案例写在证据目录里。表格行的 `data-proves` 写明该材料能证明哪些事，取值与按钮的 `data-fact` 对应。
- 其余案例使用 `details.case`，包含案情、难在哪里、怎么处理、结果。
- 隐去当事人身份和其他可识别信息，不写资料无法支持的法院、案号、日期或金额。
- 结果只描述个案，不得写成对同类案件的承诺。

## 公开信息边界

页面只公开姓名、专职律师身份、律所、办公地址、电话和业务方向。执业证号不进入页面、元数据或结构化数据。

发布前由律师本人或律所确认：

1. 姓名、律所、地址和电话准确。
2. 案例真实、脱敏充分，可以公开。
3. 证据目录中“能说明什么”的表述准确。
4. 文案符合律师业务推广规范和网站备案用途。
5. 照片可以公开使用。

## 分享封面

`og:image` 使用 PNG，因为微信等平台不解析 SVG。修改 `tools/og-cover.html` 后，以 1200×630 视口截图，覆盖 `assets/og-cover.png`。

## 测试

```powershell
py -3 -m unittest discover -s tests -v
```

发布前另需在 1440、820、390、320 宽度下检查横向溢出和控制台错误，并确认键盘操作、减少动态效果、禁用 JavaScript 时页面可用。

## 部署

网站托管在腾讯云 EdgeOne Makers，域名 DNS 在阿里云。正式域名是 `https://黄绘莉律师.com/`，代码中写作 `xn--etto7a200ej6d294b.com`。更换域名时，同步修改 `index.html` 的 canonical、Open Graph、结构化数据，以及 `sitemap.xml`、`robots.txt` 和 `CNAME`。

公开目录只需要 `index.html`、`styles.css`、`script.js`、`robots.txt`、`sitemap.xml`、`CNAME` 和 `assets/`。

## 搜索引擎收录

在以下平台验证站点并提交 `https://xn--etto7a200ej6d294b.com/sitemap.xml`：

- [百度搜索资源平台](https://ziyuan.baidu.com/)
- [必应网站管理员工具](https://www.bing.com/webmasters)
- [Google Search Console](https://search.google.com/search-console)
- [360 站长平台](https://zhanzhang.so.com/)
- [搜狗站长平台](https://zhanzhang.sogou.com/)
