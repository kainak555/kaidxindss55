# 前端恢复审计（基于现有两份 HAR）

## 当前已确认

- 两份 HAR 分别有 29、23 条请求记录；合并后 30 个唯一请求 URL。
- 记录到 1 个 HTML 入口、17 个 JavaScript 文件、5 个 CSS 文件、4 张 PNG 图片，以及 3 个后端 API 请求。
- 3 个 API 请求在 HAR 中均为 HTTP 502；这意味着动态数据接口当时不可用，HAR 没有返回有效业务数据。
- 主 JS `chunk.app.1794883056419.js` 中可识别出约 60 个路由路径；其中有 29 个懒加载路由组件映射，涉及 27 个页面 chunk。主 JS 还包含 67 个不同的动态 chunk 引用；runtime 清单声明了 98 个 chunk 名称（其中也包括非页面/公共依赖）。
- 现有 HAR 实际捕获到的页面业务 chunk 只有 `chunk-d3203d58`（邀请模块容器）、`chunk-71654f3a`（邀请好友）和 `chunk-7680ff16`（邀请攻略）。
- 其余页面 chunk 虽能从主 JS 路由表识别名称，但对应 JS/CSS 文件没有出现在这两份 HAR 的请求记录中，不能伪称已经取得原始组件代码。

## 已捕获页面代码

| 页面 | 路由名 | 页面 chunk | 状态 |
|---|---|---|---|
| 邀请模块容器 | invite | chunk-d3203d58 | 已捕获 |
| 邀请好友 | inviteHome | chunk-71654f3a | 已捕获 |
| 邀请攻略 | inviteIntro | chunk-7680ff16 | 已捕获 |

## 从主 JS 识别出的懒加载页面

| 路由 | 路由名 | 对应 chunk | 现有 HAR 是否捕获 |
| `/` | `whiteHall` | `chunk-5dd3771e` | 否 |
| `intro` | `inviteIntro` | `chunk-7680ff16` | 是 |
| `index` | `personalHome` | `chunk-5e0f72cd` | 否 |
| `order/white` | `OrderHome` | `chunk-521d0b43` | 否 |
| `order/home` | `OrderHomeWhite` | `chunk-521d0b43` | 否 |
| `search` | `orderSearch` | `chunk-78d2dc39` | 否 |
| `IqAlipayOrderSearch` | `vipAlipayOrderSearch` | `chunk-2083dfac` | 否 |
| `/test/:code` | `testMiddle` | `chunk-2d0e148a` | 否 |
| `/test-mbti` | `MbtiTest` | `chunk-ef88c822` | 否 |
| `/report2/record-:id` | `report2` | `chunk-2d0d65c1` | 否 |
| `/report/content-:id` | `reportContent` | `chunk-6f70a067` | 否 |
| `/report/sbti-types` | `SbtiTypes` | `chunk-c05bbada` | 否 |
| `wechatGuide` | `wechatGuide` | `chunk-6cbc2524` | 否 |
| `alipayGuide` | `alipayGuide` | `chunk-d9cc3a8c` | 否 |
| `phoneGuide` | `phoneGuide` | `chunk-c3ebdffa` | 否 |
| `messageHome` | `messageHome` | `chunk-59d52070` | 否 |
| `complaintsSuccess` | `complaintsSuccess` | `chunk-f2b687c6` | 否 |
| `orderInquiry` | `orderInquiry` | `chunk-7797fa54` | 否 |
| `/find` | `find` | `chunk-8db60ef8` | 否 |
| `/worker-qr` | `worker-qr` | `chunk-4adf7a66` | 否 |
| `index` | `counseling-main` | `chunk-60188c4c` | 否 |
| `qrcode` | `counselor-qrcode` | `chunk-40801d9a` | 否 |
| `question` | `question-submit` | `chunk-7ef170b6` | 否 |
| `/counseling/home` | `counseling-home` | `chunk-9586fe96` | 否 |
| `index` | `IC-query-main` | `chunk-75b984b2` | 否 |
| `/book/list` | `book-list` | `chunk-325bdae9` | 否 |
| `/book/detail/:id` | `book-detail` | `chunk-1f6689f9` | 否 |
| `/book/content-:orderNumber` | `book-content` | `chunk-1f6689f9` | 否 |
| `/fastpay` | `fast-pay` | `chunk-6f48a042` | 否 |

## 下一步恢复顺序

1. 先以现有 HAR 完成公共入口、邀请模块及其资源的校验，修复本地访问入口和相对路径。
2. 对主 JS 中尚未捕获的路由 chunk，按路由清单逐项补齐 JS/CSS/图片资源。
3. 每补齐一组资源，就核对其 chunk hash、模块 ID、样式文件和页面路由，避免空壳页面。
4. 动态接口单独列清单；静态页面能展示的内容与依赖登录、支付、用户数据的功能分开标注。

## 重要限制

这两份 HAR 是从邀请好友和邀请攻略两个页面访问时产生的网络记录。它们包含整个 SPA 的入口主包和公共依赖，但并不包含用户从未访问过的其他页面懒加载 chunk。因此，仅凭这两份 HAR 无法恢复全部页面的原始 Vue 组件源码。要补齐这些缺失文件，必须取得对应资源文件（例如后续访问其他路由时导出的 HAR，或服务器静态资源目录/构建产物）。