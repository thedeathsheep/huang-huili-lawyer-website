# 黄绘莉律师个人网站

纯静态网站，没有构建步骤，也不加载任何第三方资源。首屏介绍律师本人，随后是法谚、业务领域、代表案例、律师简介、咨询准备和联系方式。

## 文件

```text
├─ index.html                     页面内容、SEO 和结构化数据
├─ styles.css                     全部样式，断点 1100px、1020px 和 760px
├─ script.js                      窄屏目录、章节高亮、手机电话栏
├─ robots.txt / sitemap.xml       搜索引擎收录
├─ llms.txt                       供生成式引擎引用的事实摘要
├─ edgeone.json                   www 跳转到主域名
├─ 3594217c0c0d37c13b8f2695b5511d86.txt  IndexNow 密钥
├─ CNAME                          站点域名
├─ assets/
│  ├─ portrait-oval.webp          首屏椭圆照片，1000×1336
│  ├─ portrait-oval-600.webp      首屏照片窄屏尺寸，600×802
│  ├─ huang-huili-portrait.webp   站姿照片，1600×2137
│  ├─ huang-huili-profile.webp    简介区照片，1200×1603
│  ├─ og-cover.png                分享封面，1200×630
│  ├─ favicon.svg                 浏览器图标
│  ├─ apple-touch-icon.png        主屏幕图标
│  └─ fonts/                      标题字体子集与 OFL 许可
├─ tools/
│  ├─ build_fonts.py              按页面用字裁剪标题字体
│  └─ og-cover.html               分享封面源文件
└─ tests/test_site_structure.py   结构与合规检查
```

## 本地预览

```powershell
py -3 -m http.server 8081
```

访问 `http://localhost:8081/`。

## 修改文字后要重新裁剪字体

标题使用思源宋体，英文花体使用 Pinyon Script，只打包了页面用到的字。标题、法谚或花体文字出现新字时需要重新生成，否则新字会显示成系统字体。

```powershell
pip install fonttools brotli
python tools/build_fonts.py <SourceHanSerifSC-Light.otf> <SourceHanSerifSC-Regular.otf> <PinyonScript-Regular.ttf>
```

字体来源：

- 思源宋体：[adobe-fonts/source-han-serif](https://github.com/adobe-fonts/source-han-serif)
- Pinyon Script：[google/fonts](https://github.com/google/fonts/tree/main/ofl/pinyonscript)

二者均采用 SIL OFL 1.1 许可。

## 视觉规则

| 用途 | 颜色 |
|---|---|
| 纸面 | `#F2F4F6` |
| 墨色 | `#132446` |
| 次要文字 | `#46536E` |
| 分隔线 | `rgba(19, 36, 70, 0.22)` |

- 标题用宋体，正文用系统无衬线字体，英文花体只用于姓名和栏目英文。
- 首屏使用机刻花纹和椭圆肖像。
- 照片只用律师本人的，不加图库配图。

## 案例维护

- 案例使用 `details.case`，包含案情、难点、办理、结果。
- 隐去当事人身份和其他可识别信息，不写资料无法支持的法院、案号、日期或金额。
- 结果只描述个案，不得写成对同类案件的承诺。

## 公开信息边界

页面只公开姓名、专职律师身份、律所、办公地址、电话和业务方向。执业证号不进入页面、元数据或结构化数据。

发布前由律师本人或律所确认：

1. 姓名、律所、地址和电话准确。
2. 案例真实、脱敏充分，可以公开。
3. 文案符合律师业务推广规范和网站备案用途。
4. 照片可以公开使用。

## 分享封面

`og:image` 使用 PNG，因为微信等平台不解析 SVG。修改 `tools/og-cover.html` 后，以 1200×630 视口截图，覆盖 `assets/og-cover.png`。

## 测试

```powershell
py -3 -m unittest discover -s tests -v
```

发布前另需在 1440、820、390、320 宽度下检查横向溢出和控制台错误，并确认键盘操作、减少动态效果、禁用 JavaScript 时页面可用。

## 部署

网站托管在腾讯云 EdgeOne Makers，域名 DNS 在阿里云。正式域名是 `https://黄绘莉律师.com/`，代码中写作 `xn--etto7a200ej6d294b.com`。更换域名时，同步修改 `index.html` 的 canonical、Open Graph、结构化数据，以及 `sitemap.xml`、`robots.txt` 和 `CNAME`。

公开目录只需要 `index.html`、`styles.css`、`script.js`、`robots.txt`、`sitemap.xml`、`llms.txt`、`edgeone.json`、`3594217c0c0d37c13b8f2695b5511d86.txt`、`CNAME` 和 `assets/`。

## 搜索引擎收录

页面标题、描述、canonical、Open Graph 和结构化数据写在 `index.html`。`llms.txt` 提供姓名、律所、地址、电话、业务领域和常见问题的事实摘要。执业证号不进入页面、元数据、结构化数据或 `llms.txt`。

正式访问入口是 `https://xn--etto7a200ej6d294b.com/`。`edgeone.json` 把 `www` 请求 301 到主域名。HTTP 访问由 EdgeOne 强制 HTTPS 的 301 跳转处理。

页面更新后，可用 IndexNow 通知必应等支持该协议的搜索引擎：

```text
https://api.indexnow.org/indexnow?url=https://xn--etto7a200ej6d294b.com/&key=3594217c0c0d37c13b8f2695b5511d86
```

密钥文件位于站点根目录，内容与文件名一致。百度搜索资源平台仍可用于提交站点地图，但不是收录的唯一途径。
