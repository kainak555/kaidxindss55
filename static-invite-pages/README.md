# 邀请好友 / 邀请攻略静态还原

## 页面入口
- 邀请好友：`index.html#/inviteHome/index`
- 邀请攻略：`index.html#/inviteHome/intro`

## 本地预览
在仓库根目录运行 `python -m http.server 8080`，然后打开：
- `http://localhost:8080/static-invite-pages/#/inviteHome/index`
- `http://localhost:8080/static-invite-pages/#/inviteHome/intro`

## 说明
本包从 HAR 提取 HTML、CSS、JS 和图片，并调整资源路径以支持子目录部署。邀请记录、奖励计算/发放/领取、登录注册、微信分享/授权、客服等功能依赖原网站服务端或微信环境，静态包无法独立提供这些真实业务能力。
