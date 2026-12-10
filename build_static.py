#!/usr/bin/env python3
import json, base64, re, zipfile, shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT/"dist"
SITE=OUT/"invite-static"
if SITE.exists(): shutil.rmtree(SITE)
(SITE/"assets"/"original").mkdir(parents=True)
(SITE/"assets"/"images").mkdir(parents=True)

def load(name): return json.loads((ROOT/name).read_text(encoding="utf-8"))
def clean(url):
    n=url.split("?",1)[0].rstrip("/").rsplit("/",1)[-1] or "index.html"
    return re.sub(r"[^A-Za-z0-9._-]+","_",n)
def extract(h):
    saved=[]
    for e in h.get("log",{}).get("entries",[]):
        c=e.get("response",{}).get("content",{}); t=c.get("text")
        if not t: continue
        mime=c.get("mimeType",""); url=e.get("request",{}).get("url","")
        if mime in ("image/png","image/jpeg","image/gif","image/webp") and c.get("encoding")=="base64":
            ext={"image/png":".png","image/jpeg":".jpg","image/gif":".gif","image/webp":".webp"}[mime]
            n=clean(url); n=n if n.lower().endswith(ext) else n+ext
            p=SITE/"assets"/"images"/n; p.write_bytes(base64.b64decode(t)); saved.append(str(p.relative_to(SITE)))
        elif mime in ("text/css","application/javascript","text/javascript"):
            folder="css" if "css" in mime else "js"
            p=SITE/"assets"/"original"/folder/clean(url); p.parent.mkdir(parents=True,exist_ok=True)
            p.write_text(t,encoding="utf-8"); saved.append(str(p.relative_to(SITE)))
    return saved
a=load("邀请好友.har"); b=load("邀请攻略.har")
assets=extract(a)+extract(b)
imgs=[p.name for p in (SITE/"assets"/"images").glob("*")]
def find(prefix):
    for n in imgs:
        if n.startswith(prefix): return "assets/images/"+n
    return ""
# The HAR assets are preserved exactly. Pages are self-contained static previews because API calls in the capture failed.
home="""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no"><title>邀请好友</title><link rel="stylesheet" href="style.css"></head><body><main class="page home">
<header class="hero"><div class="ticker"><span>邀请好友参与测评，好友完成注册、答题并成功支付后，即视为邀请成功</span></div><a class="guide-link" href="invite-intro.html">攻略</a><div class="hero-copy"><div class="eyebrow">好友邀请活动</div><h1>邀请好友<br>一起赚现金</h1><p class="sub">多邀多赚 · 微信及时转账到账</p><div class="reward"><small>每成功邀请一位好友奖励</small><strong>¥5<span>.00</span></strong></div></div><div class="hero-note">邀请好友完成测评，即可获得现金奖励</div><button class="primary-btn" id="inviteBtn">立即邀请好友</button></header>
<section class="panel"><h2>邀请奖励</h2><p class="muted">邀请人数越多，累计奖励越高</p><div class="progress"><div class="progress-track"><i></i></div><div class="steps"><span><b></b>2人 · ¥10</span><span><b></b>3人 · ¥15</span><span><b></b>4人 · ¥20</span></div></div><div class="reward-grid"><div><strong>¥5</strong><small>成功邀请 1 人</small></div><div><strong>¥10</strong><small>成功邀请 2 人</small></div><div><strong>¥20</strong><small>成功邀请 4 人</small></div></div></section>
<section class="panel"><h2>活动时间</h2><div class="time-row"><span>本轮活动限时</span><b>以活动实际公告为准</b></div><div class="time-row"><span>活动说明</span><b>奖励规则请查看邀请攻略</b></div></section>
<section class="panel"><h2>邀请记录</h2><div class="table-head"><span>好友</span><span>邀请时间</span><span>奖励金额</span><span>状态</span></div><div class="empty"><div class="empty-icon">＋</div><b>暂无邀请记录</b><small>成功邀请好友后，记录将在此显示</small></div></section>
<section class="panel service"><h2>活动咨询</h2><p>微信客服号：<b id="kf">以实际活动页面显示为准</b></p><button class="copy-btn" id="copyBtn">复制客服微信</button></section><footer>活动页面离线预览版 · 真实邀请数据及奖励状态需连接原网站服务</footer></main>
<div class="modal" id="modal"><div class="shade"></div><div class="modal-card"><button class="close" id="close">×</button><div class="share-mark">↗</div><h3>邀请好友</h3><p>原活动通过微信分享邀请链接或二维码。本地静态版不具备微信登录及分享能力。</p><button class="primary-btn" id="modalOk">我知道了</button></div></div>
<script>const m=document.getElementById('modal');document.getElementById('inviteBtn').onclick=()=>m.classList.add('show');document.getElementById('close').onclick=()=>m.classList.remove('show');document.getElementById('modalOk').onclick=()=>m.classList.remove('show');document.querySelector('.shade').onclick=()=>m.classList.remove('show');document.getElementById('copyBtn').onclick=()=>alert('当前为演示客服信息，无法复制真实账号');</script></body></html>"""
intro="""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no"><title>邀请攻略</title><link rel="stylesheet" href="style.css"></head><body><main class="page intro-page"><a class="back" href="index.html">‹ 返回邀请页</a><section class="intro-banner"><div class="eyebrow">INVITATION GUIDE</div><h1>邀请攻略</h1><p>邀请好友参与测评，奖励轻松到账</p></section>
<section class="guide-card"><div class="section-title"><span>01</span><h2>活动规则</h2></div><p>1、活动期间，好友通过您分享的链接接受邀请，未在平台注册过的新用户在受邀后（点击邀请链接或扫描邀请二维码）完成用户注册、答题且成功支付的，即视为邀请成功。</p><p>2、活动期间每成功邀请 1 名好友，您将获得 <b>5 元现金奖励</b>；在对应叠加限时活动期间，您的邀请成功好友数量达到指定数额时，除原有奖励外，还有额外商品奖励（以活动页面为准）。</p><p>3、现金奖励会以微信现金的形式转账到您的微信账户，请您主动添加客服微信并及时查看微信收款记录。</p></section>
<section class="guide-card"><div class="section-title"><span>02</span><h2>注意事项</h2></div><p>1、通过不正当手段（包括但不限于侵犯第三方合法权益、作弊、扰乱系统、批量注册、用机器注册账户、用机器模拟客户端）获得新手礼包或其他活动奖励，我方有权撤销新手礼包、活动奖励及相关交易订单，同时将限制参加该活动。</p><p>2、同一登录账号、同一手机号码、同一终端设备号、同一支付账号或其他合理显示为同一用户的情形，均被视为同一用户。</p><p>3、本活动仅限 18 周岁以上具备完全民事行为能力者参加。</p><p>4、其他注意事项详见《用户协议》。</p><p>5、如有任何关于本活动的资讯和帮助，请咨询在线客服。</p></section><div class="notice">说明：本页面为根据 HAR 页面资源整理的离线静态预览。活动具体时间、客服微信、奖励发放和用户资格以原网站实时公告及服务端数据为准。</div><a class="bottom-btn" href="index.html">返回邀请好友</a></main></body></html>"""
css="""*{box-sizing:border-box}html,body{margin:0;background:#fff7ed;color:#29231f;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif}.page{width:100%;max-width:750px;min-height:100vh;margin:0 auto;overflow:hidden;background:#fff7ed}.hero{position:relative;min-height:510px;padding:26px 24px 28px;text-align:center;color:#9e1e17;background:radial-gradient(ellipse at 50% 20%,#fff5c9 0,#ffd99c 47%,#ffbd7e 100%);overflow:hidden}.hero:before,.hero:after{content:"";position:absolute;border:1px solid rgba(231,75,37,.22);border-radius:50%;width:330px;height:330px;left:50%;top:88px;transform:translateX(-50%)}.hero:after{width:270px;height:270px;top:118px}.ticker{position:relative;z-index:1;margin:-3px auto 0 -24px;padding:8px 12px;width:78%;border-radius:0 20px 20px 0;background:#a93a24;color:white;font-size:11px;white-space:nowrap;overflow:hidden}.ticker span{display:block;animation:marquee 16s linear infinite}.guide-link{position:absolute;z-index:2;right:0;top:23px;padding:7px 19px;background:#fff;border-radius:18px 0 0 18px;color:#7b271d;text-decoration:none;font-size:13px}.hero-copy{position:relative;z-index:1;margin-top:48px}.eyebrow{font-size:11px;letter-spacing:3px;font-weight:700;color:#b34b30}.hero h1{margin:12px 0 7px;font-size:43px;line-height:1.13;letter-spacing:2px;color:#b32220}.sub{font-size:14px;letter-spacing:1px;margin:10px 0;color:#a63a28}.reward{display:flex;flex-direction:column;align-items:center;margin-top:22px}.reward small{font-size:13px;color:#a63a28}.reward strong{font-size:64px;line-height:1.1;color:#f02e32}.reward strong span{font-size:26px}.hero-note{position:relative;z-index:1;margin:8px 0 18px;font-size:12px;color:#a34a2f}.primary-btn,.bottom-btn{display:block;border:0;border-radius:28px;background:linear-gradient(180deg,#ff5b42,#e92327);color:white;font-weight:700;font-size:17px;letter-spacing:1px;text-align:center;text-decoration:none;padding:15px 20px;width:min(100%,340px);margin:0 auto;box-shadow:0 7px 15px rgba(218,42,35,.23);cursor:pointer}.panel{position:relative;margin:16px 16px 0;padding:23px 19px;background:#fff;border-radius:13px;box-shadow:0 4px 18px rgba(126,74,28,.07)}.panel h2{font-size:17px;margin:0 0 8px;text-align:center}.muted{font-size:12px;color:#999;text-align:center;margin:0 0 24px}.progress{padding:0 5px 8px}.progress-track{height:7px;background:#f3e8e4;border-radius:8px;overflow:hidden}.progress-track i{display:block;width:0;height:100%;background:#1bb76a}.steps{display:flex;justify-content:space-between;margin-top:12px;color:#888;font-size:11px}.steps b{display:inline-block;width:10px;height:10px;border-radius:50%;background:#fff;border:3px solid #e9ded8}.reward-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:19px}.reward-grid div{padding:12px 4px;background:#fff8f3;border-radius:9px;text-align:center}.reward-grid strong{display:block;color:#ed4b35;font-size:20px}.reward-grid small{font-size:10px;color:#999}.time-row{display:flex;justify-content:space-between;padding:12px 2px;border-top:1px solid #f4efeb;font-size:13px}.time-row span{color:#888}.time-row b{font-size:12px;color:#b34430}.table-head{display:grid;grid-template-columns:1.1fr 1.5fr .9fr .7fr;gap:4px;margin-top:20px;padding:12px 6px;background:#fff7f1;border-radius:7px;color:#8f8178;font-size:11px;text-align:center}.empty{display:flex;flex-direction:column;align-items:center;padding:32px 0 20px;color:#999}.empty-icon{width:42px;height:42px;border-radius:50%;background:#fff1e9;color:#e8a18c;font-size:27px;text-align:center;line-height:42px;margin-bottom:10px}.empty b{font-size:13px;font-weight:500}.empty small{font-size:11px;margin-top:6px}.service{text-align:center}.service p{font-size:13px;color:#777}.service p b{color:#b34430}.copy-btn{border:1px solid #ef8b6b;border-radius:22px;background:#fff8f3;color:#bd4d31;padding:10px 26px;font-size:13px}footer{text-align:center;padding:22px 18px 30px;color:#b5a69c;font-size:10px;line-height:1.7}.modal{display:none;position:fixed;inset:0;z-index:10;align-items:center;justify-content:center;padding:25px}.modal.show{display:flex}.shade{position:absolute;inset:0;background:rgba(25,16,12,.58)}.modal-card{position:relative;width:100%;max-width:340px;padding:28px 23px 24px;text-align:center;background:#fff;border-radius:16px}.close{position:absolute;right:12px;top:8px;border:0;background:none;font-size:28px;color:#aaa}.share-mark{margin:5px auto 12px;width:50px;height:50px;border-radius:50%;background:#fff0e8;color:#e94d35;font-size:30px;line-height:50px}.modal-card h3{margin:0 0 10px}.modal-card p{font-size:13px;line-height:1.8;color:#777;margin-bottom:22px}.intro-page{padding:18px 16px 38px}.back{display:inline-flex;align-items:center;color:#8f3c2b;text-decoration:none;font-size:15px}.intro-banner{margin:18px 0 16px;padding:30px 20px;border-radius:14px;text-align:center;background:linear-gradient(135deg,#ffe9cb,#ffc58f);color:#a52e24}.intro-banner h1{font-size:30px;margin:10px 0 5px}.intro-banner p{font-size:13px;margin:0;color:#9f5039}.guide-card{padding:22px 19px;margin:14px 0;background:#fff;border-radius:13px;box-shadow:0 4px 18px rgba(126,74,28,.06)}.section-title{display:flex;align-items:center;gap:10px;margin-bottom:17px}.section-title span{font-size:12px;font-weight:700;color:#e9573d;background:#fff0e8;border-radius:8px;padding:7px 9px}.section-title h2{margin:0;font-size:18px}.guide-card p{margin:0 0 13px;font-size:14px;line-height:1.9;color:#5d514b;text-align:justify}.guide-card p:last-child{margin-bottom:0}.guide-card b{color:#e64d35}.notice{margin:16px 3px 22px;padding:13px 15px;border-radius:8px;background:#fff0e5;color:#9d604a;font-size:11px;line-height:1.8}.bottom-btn{width:100%;max-width:none;font-size:15px;padding:13px}@keyframes marquee{0%{transform:translateX(100%)}100%{transform:translateX(-100%)}}@media(min-width:600px){.hero{min-height:560px}.hero-copy{margin-top:58px}.hero h1{font-size:48px}.panel{margin-left:24px;margin-right:24px}.intro-page{padding-left:24px;padding-right:24px}}"""
(SITE/"index.html").write_text(home,encoding="utf-8")
(SITE/"invite-intro.html").write_text(intro,encoding="utf-8")
(SITE/"style.css").write_text(css,encoding="utf-8")
readme="""邀请好友 / 邀请攻略静态预览

打开方式：
1. 解压 ZIP。
2. Windows 下双击 index.html 打开邀请好友页。
3. 点击页面右上角“攻略”或直接打开 invite-intro.html。

离线功能边界：
本包根据两份 HAR 整理。HAR 中活动 API 请求返回 502 或无响应，因此真实邀请记录、客服微信、活动时间、用户身份、奖励领取和微信分享无法离线执行。静态页不伪造真实数据，使用明确的空状态/说明。
assets/original/ 保存 HAR 中捕获到的原始 CSS/JS 资源；assets/images/ 保存 HAR 中实际捕获到的图片资源。
"""
(SITE/"README.txt").write_text(readme,encoding="utf-8")
shutil.copy2(ROOT/"邀请好友.har",SITE/"source-邀请好友.har")
shutil.copy2(ROOT/"邀请攻略.har",SITE/"source-邀请攻略.har")
OUT.mkdir(exist_ok=True)
zpath=OUT/"邀请好友-邀请攻略-静态版.zip"
if zpath.exists(): zpath.unlink()
with zipfile.ZipFile(zpath,"w",zipfile.ZIP_DEFLATED) as z:
    for p in SITE.rglob("*"):
        if p.is_file(): z.write(p,p.relative_to(OUT))
print("BUILT",zpath.stat().st_size,"bytes",sum(1 for p in SITE.rglob("*") if p.is_file()),"files",len(assets),"original assets")
