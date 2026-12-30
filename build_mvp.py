#!/usr/bin/env python3
"""Build PROWESS MVP split HTML + assets/*.js from extracted deck assets.

Output: dist/index.html + dist/assets/assets-N.js (copy dist/ contents
to the repo root). Do NOT revert to a single-file index.html: the
12 MB embedded file cannot be pushed through Cliff's GitHub route
(HTTP 413) and players get no PWA install prompt from it (v0.14).
"""
import base64, pathlib, re

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "dist" / "index.html"
OUT.parent.mkdir(parents=True, exist_ok=True)

def b64(p):
    p = ROOT / p
    mime = "image/png" if p.suffix == ".png" else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()

def b64audio(p):
    p = ROOT / p
    return "data:audio/mpeg;base64," + base64.b64encode(p.read_bytes()).decode()

IMG = {
    "exterior": b64("assets/backgrounds/brick-exterior.jpg"),
    "theme": b64audio("assets/audio/prowess-theme.mp3"),
    "dealer_host": b64("assets/dealer/host.jpg"),
    "dealer_dealing": b64("assets/dealer/dealing.jpg"),
    "dealer_shuffle": b64("assets/dealer/shuffle.jpg"),
    "cardback": b64("assets/dealer/cardback.jpg"),
    "seated": b64("assets/characters/date-seated.jpg"),
    "bar": b64("mockup-assets/bar.jpg"),
    "brick": b64("mockup-assets/brick.jpg"),
    "glass": b64("mockup-assets/glass.png"),
    "badge": b64("mockup-assets/badge.png"),
    "bartender": b64("mockup-assets/bartender.png"),
}
CARDS = {
    "sophia": b64("assets/cards/sophia-queen.png"),
    "emily": b64("assets/cards/emily-queen.png"),
    "jasmine": b64("assets/cards/jasmine-queen.png"),
    "mia": b64("assets/cards/mia-queen.png"),
    "aaliyah": b64("assets/cards/aaliyah-queen.png"),
    "liam": b64("assets/cards/liam-king.png"),
    "jaden": b64("assets/cards/jaden-king.png"),
    "ethan": b64("assets/cards/ethan-king.png"),
    "dante": b64("assets/cards/dante-king.png"),
    "noah": b64("assets/cards/noah-king.png"),
}
FACES = {
    "sophia": b64("mockup-assets/sophia.jpg"),
    "emily": b64("mockup-assets/emily.jpg"),
    "jasmine": b64("mockup-assets/jasmine.jpg"),
    "mia": b64("mockup-assets/mia.jpg"),
    "aaliyah": b64("mockup-assets/aaliyah.jpg"),
    "liam": b64("assets/characters/liam.png"),
    "jaden": b64("assets/characters/jaden.png"),
    "ethan": b64("assets/characters/ethan.jpg"),
    "dante": b64("assets/characters/dante.png"),
    "noah": b64("assets/characters/noah.png"),
}

html = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no">
<meta name="theme-color" content="#0b0605">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="PROWESS">
<link rel="manifest" href="manifest.webmanifest">
<script>
/* Capture the install prompt early so the game can offer its own
   INSTALL APP button instead of relying on the browser to ask. */
window.__installPrompt=null;
window.addEventListener('beforeinstallprompt',function(e){e.preventDefault();window.__installPrompt=e;if(window.__showInstall)window.__showInstall();});
</script>
<link rel="icon" href="icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<title>PROWESS — MVP</title>
<!--PROWESS_VERSION:0.15-->
<style>
*{box-sizing:border-box;margin:0;padding:0;-webkit-tap-highlight-color:transparent}
html,body{height:100%}
body{font-family:Georgia,'Times New Roman',serif;background:#0b0605;color:#f3e6cf;overflow:hidden}
#app{position:fixed;inset:0;background-size:cover;background-position:center}
#app::before{content:'';position:absolute;inset:0;background:radial-gradient(ellipse at 50% 35%,rgba(0,0,0,.15),rgba(0,0,0,.78) 90%)}
.screen{position:absolute;inset:0;display:none;flex-direction:column;align-items:center;justify-content:center;padding:18px 18px 112px;text-align:center;z-index:2;overflow-y:auto}
.screen.on{display:flex}
h1.logo{font-size:min(17vw,92px);letter-spacing:.12em;color:#ffd98a;text-shadow:0 0 18px #ff9d2e,0 0 55px #ff5e3a,0 4px 0 #571c07;font-style:italic}
.sub{color:#ffb46b;letter-spacing:.35em;font-size:12px;margin:6px 0 26px}
.btn{display:block;width:min(78vw,320px);margin:9px auto;padding:15px 18px;background:linear-gradient(180deg,#3a1408,#200a04);border:2px solid #ffb46b;border-radius:12px;color:#ffd98a;font-family:inherit;font-size:19px;letter-spacing:.14em;cursor:pointer;box-shadow:0 6px 22px rgba(0,0,0,.55)}
.btn:active{transform:scale(.97)}
.btn.small{width:auto;display:inline-block;font-size:15px;padding:10px 18px;margin:6px}
.card-q{font-size:min(7.4vw,30px);line-height:1.3;max-width:620px;margin-bottom:22px;text-shadow:0 2px 10px #000}
.badges{position:absolute;top:12px;left:0;right:0;display:flex;justify-content:space-between;padding:0 14px;font-size:11px;letter-spacing:.2em;color:#ffcf87}
.deck{display:flex;gap:10px;flex-wrap:wrap;justify-content:center;max-width:680px;perspective:900px}
.dcard{width:min(29vw,118px);aspect-ratio:2/3;border-radius:10px;position:relative;transform-style:preserve-3d;transition:transform .7s cubic-bezier(.2,.7,.3,1.2);cursor:pointer;animation:deal .55s backwards}
.dcard img{width:100%;height:100%;object-fit:cover;border-radius:10px;border:2px solid #e8c37a;box-shadow:0 10px 24px rgba(0,0,0,.6);display:block}
.cwrap{display:flex;flex-direction:column;align-items:center;gap:6px}
.cap{font-size:12.5px;color:#ffd98a;letter-spacing:.06em;white-space:nowrap;max-width:36vw;overflow:hidden;text-overflow:ellipsis;text-shadow:0 2px 6px #000}
.dcard.nc{aspect-ratio:293/502;width:min(25vw,102px)}
.dcard.out{transform:rotateY(180deg);pointer-events:none}
.dcard .back{position:absolute;inset:0;transform:rotateY(180deg);backface-visibility:hidden;background:#17100c;border:2px solid #8a6a35;border-radius:10px;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:8px;gap:6px}
.dcard .back img{width:44px;height:44px;object-fit:contain;border:none;box-shadow:none}
.dcard .back p{font-size:10.5px;font-style:italic;color:#e8cf9f;line-height:1.35}
.dcard .face{backface-visibility:hidden;position:absolute;inset:0}
@keyframes deal{from{transform:translateY(46px) rotate(-4deg);opacity:0}to{transform:none;opacity:1}}
.hud{position:absolute;top:10px;left:0;right:0;display:flex;justify-content:space-between;align-items:flex-start;padding:0 12px;z-index:5}
.meter{width:38vw;max-width:210px;background:rgba(0,0,0,.55);border:1px solid #ffb46b;border-radius:9px;padding:6px 9px;font-size:11px;letter-spacing:.12em;text-align:left}
.meter .bar{height:9px;background:#33150a;border-radius:5px;margin-top:4px;overflow:hidden}
.meter .fill{height:100%;width:0;background:linear-gradient(90deg,#ff9d2e,#ffd98a);transition:width .8s}
.glasses{display:flex;gap:4px}
.glasses img{width:26px;height:34px;object-fit:contain;transition:.4s}
.glasses img.lost{filter:grayscale(1);opacity:.22;transform:rotate(-14deg)}
#dateFace{display:none}
#seatedDate{height:33vh;max-width:62vw;object-fit:cover;object-position:top;border-radius:14px;border:2px solid #e8c37a;filter:drop-shadow(0 16px 22px rgba(0,0,0,.6));z-index:2;position:relative}
#spkName{color:#8f0f18;letter-spacing:.14em;font-size:11px}
#s-outside{background:url(__EXTERIOR__) center/cover}
#s-outside::before{content:'';position:absolute;inset:0;background:radial-gradient(ellipse at 50% 30%,rgba(0,0,0,.05),rgba(0,0,0,.72) 92%)}
#s-outside>*{position:relative;z-index:2}
.doorstep{color:#ffb46b;letter-spacing:.3em;font-size:11px;margin:18px 0 4px}
.neonSign{margin-top:6vh;display:inline-block;padding:22px 30px 16px;border:3px solid #ff5da2;border-radius:18px;box-shadow:0 0 18px #ff2e88,0 0 46px rgba(255,46,136,.55),inset 0 0 18px rgba(255,46,136,.5),inset 0 0 46px rgba(255,46,136,.22);background:rgba(10,0,8,.38)}
.neonMain{font-family:Georgia,'Times New Roman',serif;font-weight:700;font-size:min(14vw,68px);letter-spacing:.12em;color:#ffd7ec;text-shadow:0 0 4px #fff,0 0 10px #ff5da2,0 0 22px #ff2e88,0 0 44px #ff2e88,0 0 80px #d6006d,0 0 120px #d6006d}
.neonMain .fl{animation:neonFlicker 4.2s infinite}
@keyframes neonFlicker{0%,6.5%,8%,100%{opacity:1}7%{opacity:.25}54%{opacity:1}55%{opacity:.45}56%{opacity:1}}
.neonSub{margin-top:6px;font-size:min(5.4vw,22px);letter-spacing:.62em;text-indent:.62em;color:#d9fbff;text-shadow:0 0 4px #fff,0 0 10px #4de8ff,0 0 24px #00c8ff,0 0 48px #00a2ff,0 0 76px #0077ff}
#muteBtn{position:absolute;top:12px;right:12px;z-index:30;width:42px;height:42px;border-radius:50%;background:rgba(10,5,3,.8);border:1.5px solid #ffb46b;color:#ffd98a;font-size:19px;cursor:pointer;display:none;align-items:center;justify-content:center}
#muteBtn.on{display:flex}
#updBar{position:absolute;top:0;left:0;right:0;z-index:20;display:none;background:linear-gradient(180deg,#7a1020,#4d0a14);border-bottom:2px solid #ffd98a;color:#ffe9bd;text-align:center;padding:10px 12px;cursor:pointer;box-shadow:0 8px 24px rgba(0,0,0,.6)}
#updBar.on{display:block}
#updBar b{letter-spacing:.14em;font-size:15px}
#updBar .track{height:8px;background:rgba(0,0,0,.45);border-radius:5px;margin-top:7px;overflow:hidden;display:none}
#updBar .prog{height:100%;width:0;background:linear-gradient(90deg,#ff9d2e,#ffd98a);transition:width .25s}
#updBar.updating{cursor:default}
#updBar.on ~ #muteBtn{top:66px}
#tableArc{position:absolute;left:-25%;right:-25%;bottom:-16vh;height:42vh;background:radial-gradient(ellipse at 50% 0%,#c01622 0%,#8f0f18 55%,#5f0a10 100%);border-top:5px solid #c9a24d;border-radius:50% 50% 0 0;z-index:1}
#tableCard{position:absolute;right:6%;bottom:32vh;width:min(21vw,86px);aspect-ratio:2/3;object-fit:cover;border-radius:7px;border:2px solid #e8c37a;transform:rotate(5deg);box-shadow:0 12px 24px rgba(0,0,0,.6);z-index:3}
#pmShield{position:absolute;left:12px;bottom:84px;width:64px;z-index:3;filter:drop-shadow(0 6px 12px rgba(0,0,0,.5))}
#s-date .speech{background:#fdfdf8;color:#191007;border:none;border-radius:18px;font-style:normal;position:relative;z-index:4;box-shadow:0 12px 26px rgba(0,0,0,.5)}
#s-date .speech::after{content:'';position:absolute;left:-13px;top:32px;border:8px solid transparent;border-right:14px solid #fdfdf8}
#dateBody{z-index:4;position:relative}
.speech{background:rgba(12,6,4,.82);border:1px solid #ffb46b;border-radius:14px;padding:13px 16px;max-width:600px;font-style:italic;line-height:1.45;margin:13px 0;font-size:16.5px}
.ans{display:block;width:min(88vw,560px);margin:7px auto;padding:12px 14px;background:rgba(20,9,5,.88);border:1.5px solid #a4763a;border-radius:11px;color:#f3e6cf;font-family:inherit;font-size:15.5px;text-align:left;cursor:pointer;line-height:1.35}
.ans:active{transform:scale(.98);border-color:#ffd98a}
.qcards{display:flex;gap:12px;justify-content:center;margin:16px 0}
.qcard{width:74px;aspect-ratio:2/3;border-radius:9px;background:url(__CARDBACK__) center/cover;border:2px solid #e8c37a;cursor:pointer;box-shadow:0 10px 22px rgba(0,0,0,.55);transition:.25s}
.qcard:active{transform:translateY(-8px) scale(1.05)}
.profile{background:rgba(12,6,4,.9);border:1.5px solid #ffb46b;border-radius:14px;max-width:600px;padding:16px 18px;line-height:1.55;font-size:15.5px;max-height:38vh;overflow:auto;text-align:left}
#s-date{justify-content:flex-start;padding-top:74px}
.big{background:rgba(10,5,3,.55);padding:8px 20px;border-radius:12px}
.note{font-size:12.5px;color:#c9a06a;letter-spacing:.06em;margin-top:12px}
.patron{position:absolute;bottom:0;width:120px;height:200px;border-radius:60px 60px 0 0;background:rgba(0,0,0,.35);filter:blur(7px);z-index:1;animation:sway 5s ease-in-out infinite alternate}
@keyframes sway{from{transform:translateX(-7px)}to{transform:translateX(9px)}}
.big{font-size:min(9vw,40px);color:#ffd98a;text-shadow:0 0 16px #ff9d2e}
#dealer{position:absolute;left:10px;bottom:10px;z-index:6;display:none;align-items:center;gap:9px;background:rgba(10,5,3,.85);border:1.5px solid #ffb46b;border-radius:40px;padding:6px 16px 6px 7px;max-width:88vw}
#dealer.on{display:flex}
#dealer .av{width:38px;height:38px;border-radius:50%;border:2px solid #e8c37a;flex:none;overflow:hidden}
#dealer .av img{width:100%;height:100%;object-fit:cover;object-position:top}
.dealerPose{width:min(34vw,128px);aspect-ratio:3/4;object-fit:cover;object-position:top;border-radius:12px;border:2px solid #e8c37a;box-shadow:0 12px 26px rgba(0,0,0,.6);margin-bottom:12px}
#dealer p{font-size:13.5px;font-style:italic;color:#f3e6cf;text-align:left;line-height:1.3}
#dealer b{color:#ffb46b;font-style:normal;letter-spacing:.12em;font-size:11px;display:block}

.installBtn{display:none;border-color:#ff5da2;box-shadow:0 0 14px rgba(255,46,136,.45),0 6px 22px rgba(0,0,0,.55)}
.installBtn span{display:block;font-size:12px;letter-spacing:.05em;color:#ffb46b;margin-top:4px}
#iosHint{display:none;max-width:min(84vw,340px);margin:10px auto 0;padding:10px 14px;background:rgba(12,6,4,.88);border:1.5px solid #ff5da2;border-radius:12px;color:#f3e6cf;font-size:14px;line-height:1.4}
#iosHint button{background:none;border:none;color:#ffd98a;font-size:16px;cursor:pointer;margin-left:8px;padding:2px 6px}
</style></head>
<body>
<div id="app">
<div id="updBar" onclick="applyUpdate()"><b id="updTxt">NEW UPDATE — TAP TO UPDATE</b><div class="track" id="updTrack"><div class="prog" id="updProg"></div></div></div>
<audio id="bgm" loop preload="auto" src="__THEME__"></audio>
<button id="muteBtn" onclick="toggleMute()">♪</button>
<div id="dealer"><div class="av"><img src="__D_HOST__"></div><p><b>THE DEALER</b><span id="dealerLine"></span></p></div>
<div class="patron" style="left:4%"></div><div class="patron" style="right:5%;animation-delay:1.4s"></div><div class="patron" style="left:38%;animation-delay:2.2s;height:170px"></div>

<!-- OUTSIDE THE CLUB -->
<section class="screen on" id="s-outside">
  <div class="neonSign"><div class="neonMain">PROW<span class="fl">E</span>SS</div><div class="neonSub">THE CLUB</div></div>
  <p class="doorstep">ONE NIGHT · ONE DECK · ONE PICK</p>
  <button class="btn" onclick="enterClub()">ENTER</button>
  <button class="btn installBtn" onclick="installApp()">INSTALL APP<span>Download PROWESS to your home screen</span></button>
  <div id="iosHint">To download PROWESS: tap <b>Share</b>, then <b>Add to Home Screen</b>.<button onclick="dismissIosHint()" aria-label="Dismiss">✕</button></div>
  <p class="note">MVP v0.15 — the night starts outside, like the original</p>
</section>

<!-- TITLE -->
<section class="screen" id="s-title">
  <div class="badges"><span>♛ PLAY MINDFULLY</span><span>KLEARA STUDIOS</span></div>
  <div class="sub">A GAME OF CARDS &amp; CHEMISTRY</div>
  <img class="dealerPose" src="__D_HOST__" alt="The Dealer">
  <button class="btn" onclick="go('s-age')">PLAY</button>
  <button class="btn" onclick="go('s-how')">HOW TO PLAY</button>
  <button class="btn installBtn" onclick="installApp()">INSTALL APP<span>Download PROWESS to your home screen</span></button>
  <p class="note">MVP v0.15 — full deck: 20 cards, shuffled every run · the Dealer runs the table</p>
</section>

<!-- HOW TO PLAY -->
<section class="screen" id="s-how">
  <p class="card-q">How to Play</p>
  <div class="profile">
    <p>1. Confirm you're over 18, then choose who you're dating.</p>
    <p>2. Answer 4 lifestyle questions honestly. Every answer can cost you a date — their card flips and they're out.</p>
    <p>3. Five dates are dealt from the shuffled deck. Tap a card to read their profile. You get <b>one</b> pick. Choose wisely.</p>
    <p>4. On the date, draw question cards and answer well. Good answers raise the Attraction Meter. Bad ones cost you a champagne glass — you have 3.</p>
    <p>5. Lose all 3 and the bartender gives you one more shot. Once. Win your date over before they opt out.</p>
  </div>
  <button class="btn" onclick="go('s-title')">BACK</button>
</section>

<!-- AGE GATE -->
<section class="screen" id="s-age">
  <p class="card-q">OVER 18?</p>
  <button class="btn" onclick="go('s-gender')">YES</button>
  <button class="btn" onclick="go('s-exit')">NO</button>
</section>
<section class="screen" id="s-exit">
  <img src="__BADGE__" style="width:110px;margin-bottom:14px">
  <p class="card-q">Please Exit</p>
  <button class="btn" onclick="go('s-title')">BACK</button>
</section>

<!-- GENDER -->
<section class="screen" id="s-gender">
  <p class="card-q">CHOOSE<br>Your Gender</p>
  <button class="btn" onclick="setPool('F')">FEMALE</button>
  <button class="btn" onclick="setPool('M')">MALE</button>
</section>

<!-- LIFESTYLE QUESTIONS -->
<section class="screen" id="s-life">
  <img class="dealerPose" src="__D_SHUFFLE__" alt="The Dealer shuffles" style="width:min(26vw,96px)">
  <p class="card-q" id="lifeQ"></p>
  <div id="lifeBtns"></div>
  <p class="note" id="lifeNote"></p>
</section>

<!-- OPT-OUT REVEAL -->
<section class="screen" id="s-out">
  <p class="card-q" id="outTitle">Opted out</p>
  <div class="deck" id="outDeck"></div>
  <button class="btn" style="margin-top:20px" onclick="nextLife()">CONTINUE</button>
</section>

<!-- CHOOSE DATE -->
<section class="screen" id="s-pick">
  <img class="dealerPose" src="__D_DEALING__" alt="The Dealer deals" style="width:min(26vw,96px)">
  <p class="card-q">CHOOSE Your Date</p>
  <div class="deck" id="pickDeck"></div>
  <p class="note">Tap a card to read their profile. You only get one chance to choose. Choose wisely.</p>
  <div id="pickBox"></div>
</section>

<!-- DATE SCENE -->
<section class="screen" id="s-date">
  <div class="hud">
    <div class="meter">ATTRACTION<div class="bar"><div class="fill" id="mFill"></div></div></div>
    <div class="glasses" id="glasses"></div>
  </div>
  <img id="dateFace" src="">
  <img id="seatedDate" src="__D_DEALING__">
  <img id="tableCard" src="">
  <div id="tableArc"></div>
  <img id="pmShield" src="__BADGE__">
  <div class="speech"><b id="spkName">THE DEALER</b><br><span id="dateSpeech"></span></div>
  <div id="dateBody" style="width:100%"></div>
</section>

<!-- END -->
<section class="screen" id="s-end">
  <p class="big" id="endTitle"></p>
  <div class="speech" id="endText"></div>
  <div class="profile" id="endReport" style="text-align:center"></div>
  <button class="btn" onclick="location.reload()">SHUFFLE &amp; PLAY AGAIN</button>
</section>
</div>

<script>
const CARDS = __CARDS_JSON__;
CARDS.forEach(c=>{c.card=asset(c.card);c.face=asset(c.face);});
const QUESTIONS = [
 {q:"What would you say is your best quality when it comes to dating?",
  a:["I'm a great conversationalist and can keep the chat flowing effortlessly.","I'm very attentive and always make sure my partner feels valued and heard.","I love planning fun and adventurous dates that keep things exciting.","I prioritize honesty and loyalty in all my relationships."], good:1,
  goodTxt:"Looks like they liked your response. Keep up the good work.", greatTxt:"They are really starting to take you serious."},
 {q:"What's the first thing you notice about someone when you meet them?",
  a:["Their sense of style and how they present themselves.","Their energy and how comfortable they seem in the environment.","Their smile and how friendly they appear.","Their body language and how open they seem."], good:3,
  goodTxt:"That's a great quality to have! I love that you notice how people carry themselves. It really shows you value genuine connection and vibe. I appreciate that!", greatTxt:"They are really starting to take you serious."}
];
const LIFE = [
 {q:"Do you have kids?", btns:[["YES","kidsYes"],["NO",null]]},
 {q:"Do You Smoke?", btns:[["YES","smokeYes"],["NO",null]]},
 {q:"Do You Drink Alcohol?", btns:[["YES","drinkYes"],["NO",null]]},
 {q:"Are you more of a night owl or an early riser?", btns:[["NIGHT OWL","nightOwl"],["EARLY RISER","earlyRiser"],["DOES NOT MATTER",null]]}
];
const OUT_QUOTES = {
 kidsYes:{F:"I really don't want a ready made family. Thanks but no thanks", M:"I have enough already."},
 smokeYes:{F:"Health is a priority for me. Maybe you will find someone else who also smokes.", M:"A female smoker? Didn't know they still existed."},
 drinkYes:{F:"I don't really drink. I don't trust you if you do.", M:"Drink but don't get drunk. I think you probably do the latter"},
 nightOwl:{F:"I need my man up early.", M:"I need my woman up early cooking me breakfast."},
 earlyRiser:{F:"I don't go to bed till 3 a.m.", M:"I don't go to bed till 3 a.m."}
};
let pool=[], dealt=[], eliminated=new Set(), lifeIdx=0, pendingOut=[], myGender='F';
let date=null, attraction=0, glasses=3, bartenderUsed=false, qOrder=[], qIdx=0, correctCount=0;

const DEALER_LINES={
 's-outside':"Evening. Come in — I'll be running your table tonight.",
 's-title':"Welcome to my table. The deck decides who you meet tonight.",
 's-age':"House rules first. Over 18, or the night ends here.",
 's-gender':"Queens or Kings — tell me which deck to deal from.",
 's-life':"Answer honestly. Every answer can cost you a date.",
 's-out':"They flipped their own cards. Nothing personal — that's the game.",
 's-pick':"Shuffled and dealt. Five cards, one pick. Choose wisely.",
 's-date':"Your date is seated. Draw a card — mind your glasses.",
 's-end':"That's the hand. Shuffle up and play again whenever you're ready."};
function go(id){document.querySelectorAll('.screen').forEach(s=>s.classList.remove('on'));document.getElementById(id).classList.add('on');
 const d=document.getElementById('dealer');
 if(id==='s-pick' && typeof dealt!=='undefined' && dealt.length){document.getElementById('dealerLine').textContent="Shuffled and dealt. "+dealt.length+" card"+(dealt.length===1?"":"s")+" on the table, one pick. Choose wisely.";d.classList.add('on');}
 else if(DEALER_LINES[id]){document.getElementById('dealerLine').textContent=DEALER_LINES[id];d.classList.add('on');}
 else d.classList.remove('on');}
function shuffle(a){a=[...a];for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]];}return a;}
function setPool(g){ myGender=g; const want = g==='M' ? 'F' : 'M'; pool = CARDS.filter(c=>c.dates===want && c.art); lifeIdx=0; eliminated=new Set(); showLife(); }
function showLife(){
  if(lifeIdx>=LIFE.length){ dealPick(); return; }
  const L=LIFE[lifeIdx];
  document.getElementById('lifeQ').textContent=L.q;
  document.getElementById('lifeNote').textContent = eliminated.size? eliminated.size+" date(s) have opted out so far" : "";
  document.getElementById('lifeBtns').innerHTML = L.btns.map(b=>`<button class="btn" onclick="answerLife('${b[1]||''}')">${b[0]}</button>`).join('');
  go('s-life');
}
function answerLife(tag){
  pendingOut=[];
  if(tag){ pool.forEach(c=>{ if(c.out && c.out===tag && !eliminated.has(c.id)){ eliminated.add(c.id); pendingOut.push(c);} }); }
  if(pendingOut.length){
    document.getElementById('outTitle').textContent = pendingOut.length+" date(s) opted out!";
    document.getElementById('outDeck').innerHTML = pendingOut.map((c,i)=>`
      <div class="cwrap"><div class="dcard${c.new?' nc':''}" style="animation-delay:${i*0.12}s" onclick="this.classList.add('out')">
        <div class="face"><img src="${c.card}"></div>
        <div class="back"><img src="__BADGE__"><p>“${OUT_QUOTES[tag][c.dates]}”</p><p><b>${c.name}</b> opted out</p></div>
      </div><div class="cap">${c.name}</div></div>`).join('') + '<p class="note" style="width:100%">Tap each card to hear why</p>';
    go('s-out');
  } else nextLife();
}
function nextLife(){ lifeIdx++; showLife(); }
function dealPick(){
  const survivors = pool.filter(c=>!eliminated.has(c.id));
  dealt = shuffle(survivors).slice(0,5);
  const box=document.getElementById('pickBox'); box.innerHTML='';
  document.getElementById('pickDeck').innerHTML = dealt.map((c,i)=>`
    <div class="cwrap"><div class="dcard${c.new?' nc':''}" style="animation-delay:${i*0.13}s" onclick="showProfile('${c.id}')">
      <div class="face"><img src="${c.card}"></div>
    </div><div class="cap">${c.name} — ${c.nick}</div></div>`).join('') || '<p class="card-q">Everyone opted out. Tough crowd.</p>';
  go('s-pick');
}
function showProfile(id){
  const c=CARDS.find(x=>x.id===id);
  document.getElementById('pickBox').innerHTML = `
    <div class="profile" style="margin-top:14px"><b>${c.name} — “${c.nick}”</b><br>${c.profile}</div>
    <button class="btn" onclick="startDate('${c.id}')">CHOOSE ${c.name.toUpperCase()}</button>`;
}
function startDate(id){
  date=CARDS.find(x=>x.id===id); attraction=0; glasses=3; bartenderUsed=false; correctCount=0;
  qOrder=shuffle(QUESTIONS.map((_,i)=>i)); qIdx=0;
  document.getElementById('dateFace').src=date.face;
  const tc=document.getElementById('tableCard');
  tc.src=date.card; tc.style.aspectRatio = date.new? '293/502':'2/3';
  drawGlasses();
  document.getElementById('spkName').textContent='THE DEALER';
  document.getElementById('dateSpeech').textContent="Welcome. The first phase is communication. Choose a card, but beware; one could cost you a glass.";
  drawQCards(); updateMeter(); go('s-date');
}
function drawGlasses(){
  document.getElementById('glasses').innerHTML=[0,1,2].map(i=>`<img src="__GLASS__" class="${i<glasses?'':'lost'}">`).join('');
}
function updateMeter(){ document.getElementById('mFill').style.width=attraction+'%'; }
function drawQCards(){
  document.getElementById('dateBody').innerHTML='<p class="note">Draw a question card</p><div class="qcards">'+
    [0,1,2].map(i=>`<div class="qcard" onclick="ask()"></div>`).join('')+'</div>';
}
function ask(){
  if(qIdx>=qOrder.length){ finish(); return; }
  const Q=QUESTIONS[qOrder[qIdx]];
  document.getElementById('spkName').textContent=date.name.toUpperCase();
  document.getElementById('dateSpeech').textContent='“'+Q.q+'”';
  document.getElementById('dateBody').innerHTML = shuffle(Q.a.map((t,i)=>[t,i])).map(x=>
    `<button class="ans" onclick="answer(${x[1]})">${x[0]}</button>`).join('');
}
function answer(i){
  const Q=QUESTIONS[qOrder[qIdx]]; qIdx++;
  if(i===Q.good){
    correctCount++; attraction=Math.min(100, attraction+50); updateMeter();
    const useGreat = Q.greatTxt && correctCount>1;
    say(useGreat ? Q.greatTxt : Q.goodTxt, ()=> qIdx>=qOrder.length?finish():drawQCards(),
        (!useGreat && qOrder[qIdx-1]===1) ? date.name.toUpperCase() : 'THE DEALER');
  } else {
    glasses--; drawGlasses();
    if(glasses<=0 && !bartenderUsed){
      bartenderUsed=true; glasses=1; drawGlasses();
      say(myGender==='M'
        ? "Looks like you are having a tough time. You are down to your last glass. I'm going to help you out. You get one more shot. These ladies are looking for Mr. Right and I believe you are him!"
        : "Looks like you are having a tough time. You are down to your last glass. I'm going to help you out. You get one more shot. These gentlemen are looking for Ms. Right and I believe you are her!",
        ()=> qIdx>=qOrder.length?finish():drawQCards(), 'THE BARTENDER');
    } else if(glasses<=0){
      optOut();
    } else {
      say("Hmm… I don't know if that's really my vibe. Let's keep things light and fun, though!", ()=> qIdx>=qOrder.length?finish():drawQCards(), date.name.toUpperCase());
    }
  }
}
function say(txt, next, who){
  document.getElementById('spkName').textContent=who||'THE DEALER';
  document.getElementById('dateSpeech').textContent=txt;
  document.getElementById('dateBody').innerHTML=`<button class="btn small" onclick='(${next.toString()})()'>CONTINUE</button>`;
}
function optOut(){
  say(`“It's been nice talking to you, but I don't feel this is going anywhere.”`, ()=> end("OPTED OUT", `${date.name} has opted to no longer continue conversation.`), date.name.toUpperCase());
}
function finish(){
  if(attraction>=50) end("SECOND DATE!", `${date.name} is smiling as the night winds down. “I had a really good time. Call me.” You won your date.`);
  else optOut();
}
function end(title, txt){
  document.getElementById('endTitle').textContent=title;
  document.getElementById('endText').textContent=txt;
  document.getElementById('endReport').innerHTML=
    `<b>PROWESS REPORT</b><br>Attraction: ${attraction}% · Glasses left: ${Math.max(glasses,0)}/3<br>Right answers: ${correctCount}/${QUESTIONS.length} · Bartender save: ${bartenderUsed?'used':'unused'}`;
  go('s-end');
}
/* One-tap update: checks the live page for a newer version; the bar never
   interrupts play — one tap runs it with visible progress. */
const GAME_VERSION='0.15';
let updVersion=null, updBusy=false;
async function checkUpdate(){
  try{
    const r=await fetch(location.pathname+'?check='+Date.now(),{cache:'no-store'});
    if(!r.ok) return;
    const t=await r.text();
    const m=t.match(/PROWESS_VERSION:(\d+\.\d+)/);
    if(m && m[1]!==GAME_VERSION && !updBusy){
      updVersion=m[1];
      document.getElementById('updTxt').textContent='NEW UPDATE v'+updVersion+' — TAP TO UPDATE';
      document.getElementById('updBar').classList.add('on');
    }
  }catch(e){}
}
async function applyUpdate(){
  if(!updVersion || updBusy) return;
  updBusy=true;
  const bar=document.getElementById('updBar'), prog=document.getElementById('updProg'), txt=document.getElementById('updTxt');
  bar.classList.add('updating'); document.getElementById('updTrack').style.display='block';
  txt.textContent='UPDATING TO v'+updVersion+'…';
  let p=0;
  const iv=setInterval(()=>{ p=Math.min(p+Math.random()*16,88); prog.style.width=p+'%'; },220);
  try{ await fetch(location.pathname+'?fresh='+Date.now(),{cache:'no-store'}); }catch(e){}
  clearInterval(iv); prog.style.width='100%'; txt.textContent='DONE — RELOADING';
  stopMusic();
  setTimeout(()=>{ location.href=location.pathname+'?u='+updVersion; },450);
}
setInterval(checkUpdate, 60000);
document.addEventListener('visibilitychange', ()=>{ if(!document.hidden) checkUpdate(); });
setTimeout(checkUpdate, 4000);

/* Music starts the moment the game loads. Browsers block sound before the
   first touch, so if the load-time play is refused, the very first tap or
   keypress anywhere starts it instead. */
let musicStarted=false;
function startMusic(){
  if(musicStarted) return;
  musicStarted=true; /* set before play() so load + first tap can't race a second start */
  const bgm=document.getElementById('bgm');
  bgm.volume=0.9;
  document.getElementById('muteBtn').classList.add('on');
  bgm.play().catch(()=>{ musicStarted=false; });
}
function stopMusic(){
  const bgm=document.getElementById('bgm');
  try{ bgm.pause(); bgm.removeAttribute('src'); bgm.load(); }catch(e){}
  musicStarted=false;
}
window.addEventListener('load', startMusic);
document.addEventListener('pointerdown', startMusic);
document.addEventListener('keydown', startMusic);
/* Kill the track the moment the page goes away, so a refresh or the
   one-tap update reload never leaves the old copy playing under the new. */
window.addEventListener('pagehide', stopMusic);
window.addEventListener('beforeunload', ()=>{ const b=document.getElementById('bgm'); try{ b.pause(); }catch(e){} });

function enterClub(){
  startMusic();
  go('s-title');
}
function toggleMute(){
  const bgm=document.getElementById('bgm'); bgm.muted=!bgm.muted;
  document.getElementById('muteBtn').textContent=bgm.muted?'✕':'♪';
}
document.getElementById('app').style.backgroundImage="url(__BAR__)";
go('s-outside');
</script>
<script>
if ('serviceWorker' in navigator) {
  window.addEventListener('load', function () {
    navigator.serviceWorker.register('sw.js', { scope: './' }).catch(function () {});
  });
}
</script>
<script>
/* In-game install prompt. The button only shows when the browser says
   install is actually available; it never shows once installed, and
   dismissing it hides it for the session (no nagging). */
var installDismissed=false;
function isStandalone(){return (window.matchMedia&&matchMedia('(display-mode: standalone)').matches)||navigator.standalone===true;}
window.__showInstall=function(){
  var show=!!window.__installPrompt&&!isStandalone()&&!installDismissed;
  document.querySelectorAll('.installBtn').forEach(function(b){b.style.display=show?'block':'none';});
};
function installApp(){
  var p=window.__installPrompt;
  if(!p)return;
  window.__installPrompt=null;
  p.prompt();
  if(p.userChoice)p.userChoice.then(function(){installDismissed=true;window.__showInstall();}).catch(function(){installDismissed=true;window.__showInstall();});
}
function dismissIosHint(){var h=document.getElementById('iosHint');if(h)h.style.display='none';try{sessionStorage.setItem('prowessIosHint','1');}catch(e){}}
window.addEventListener('appinstalled',function(){window.__installPrompt=null;installDismissed=true;window.__showInstall();dismissIosHint();});
window.addEventListener('load',function(){
  window.__showInstall();
  var ua=navigator.userAgent||'';
  var iOS=/iPhone|iPad|iPod/.test(ua)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1);
  var hintSeen=false;try{hintSeen=sessionStorage.getItem('prowessIosHint')==='1';}catch(e){}
  if(iOS&&!isStandalone()&&!hintSeen){var h=document.getElementById('iosHint');if(h)h.style.display='block';}
});
</script>
</body></html>
"""

def split_assets(html):
    """Replace embedded data URIs with tokens; return (index_html, {path: text}).
    Asset JS files assign window.PROWESS_ASSETS.aN data strings, chunked so
    each file stays small enough for text-only push routes."""
    uris = []
    seen = {}
    def token(m):
        uri = m.group(0)
        if uri not in seen:
            seen[uri] = "a%d" % len(uris)
            uris.append(uri)
        return "@@%s@@" % seen[uri]
    html = re.sub(r"data:(?:image/(?:jpeg|png)|audio/mpeg);base64,[A-Za-z0-9+/=]+", token, html)
    # CSS backgrounds -> CSS variables set by the apply script
    html = re.sub(r"background:url\(@@(a\d+)@@\) center/cover",
                  r"background-image:var(--asset-\1);background-position:center;background-size:cover", html)
    # JS: backgroundImage="url(@@aN@@)"
    html = re.sub(r'backgroundImage="url\(@@(a\d+)@@\)"',
                  r'backgroundImage="url("+window.PROWESS_ASSETS.\1+")"', html)
    main = html.index("<script>\nconst CARDS")
    head_part, tail_part = html[:main], html[main:]
    # HTML img/audio src -> data-asset (apply script sets src before game code)
    head_part = re.sub(r' src="@@(a\d+)@@"', r' data-asset="\1"', head_part)
    # JS template literals src="@@aN@@" -> live asset lookup
    tail_part = re.sub(r'src="@@(a\d+)@@"', r'src="${window.PROWESS_ASSETS.\1}"', tail_part)
    html = head_part + tail_part
    # Pack asset chunks: pieces <=1.4MB, files <=1.7MB
    files, cur, cur_len = {}, [], 0
    def flush():
        nonlocal cur, cur_len
        if cur:
            files["assets/assets-%d.js" % (len(files) + 1)] = "".join(cur)
            cur, cur_len = [], 0
    for i, uri in enumerate(uris):
        key = "a%d" % i
        pieces = [uri[j:j+1400000] for j in range(0, len(uri), 1400000)]
        for piece in pieces:
            stmt = ('window.PROWESS_ASSETS=window.PROWESS_ASSETS||{};'
                    'window.PROWESS_ASSETS.%s=(window.PROWESS_ASSETS.%s||"")+"%s";\n' % (key, key, piece))
            if cur_len + len(stmt) > 1700000:
                flush()
            cur.append(stmt); cur_len += len(stmt)
    flush()
    tags = "".join('<script src="%s"></script>\n' % p for p in files)
    apply_js = """<script>
/* Resolve split assets (assets/assets-N.js) before the game code runs. */
window.PROWESS_ASSETS=window.PROWESS_ASSETS||{};
function asset(v){return (typeof v==='string'&&v.indexOf('@@')===0)?window.PROWESS_ASSETS[v.slice(2,-2)]:v;}
(function(){var A=window.PROWESS_ASSETS;
Object.keys(A).forEach(function(k){document.documentElement.style.setProperty('--asset-'+k,'url('+A[k]+')');});
document.querySelectorAll('[data-asset]').forEach(function(el){el.src=A[el.getAttribute('data-asset')];});})();
</script>
"""
    html = html.replace("<script>\nconst CARDS", tags + apply_js + "<script>\nconst CARDS", 1)
    return html, files

import json
cards_data = [
 # id, name, nick, dates: 'F' = dating women (Queens), 'M' = dating men (Kings), out-tag, profile
 ("sophia","Sophia","The Spark","F",None,"Sophia lights up a room the moment she walks in — infectious energy, bright smile, always up for a spontaneous adventure. A lover of good food, meaningful conversation and vibrant nightlife. Confident, and knows exactly what she wants."),
 ("emily","Emily","The Flame","F","nightOwl","Emily has a fiery spirit that's hard to miss. Passionate, driven, always up for something exciting. Beneath the bold exterior she's warm and deeply loyal to those close to her."),
 ("jasmine","Jasmine","Jazz","F","drinkYes","Jasmine, 'Jazz' to her friends, is the heartbeat of any party. Upbeat, loves music, first to suggest a night out. Her energy is infectious and everyone feels welcome around her."),
 ("mia","Mia","Maverick","F","smokeYes","Mia, 'Maverick', is thoughtful and introspective — cozy nights over wild parties, books, art, and the subtle intricacies of life. Quiet charm and sincerity draw people in."),
 ("aaliyah","Aaliyah","Ace","F","kidsYes","Aaliyah, 'Ace', is cool confidence — sharp wit, laid-back vibe, every conversation effortless. Loves fashion, music and a good laugh. Values authenticity above all."),
 ("liam","Liam","The Lion","M","kidsYes","Liam, 'The Lion', embodies confidence and charisma. Sharp intellect, business acumen, the finer things — luxury cars, upscale dining, exclusive events. Also values genuine connection and loyalty."),
 ("jaden","Jaden","Jet","M","drinkYes","Jaden, 'Jet', is grounded and calm. Structured routine, early morning reflections, dedicated to community service and family. A strong sense of purpose."),
 ("ethan","Ethan","Edge","M","earlyRiser","Ethan 'Edge' Novak — late 20s, sandy blonde, piercing blue eyes, denim jacket over a gray tee. Laid-back, adventurous, easygoing confidence."),
 ("dante","Dante","Daredevil","M","smokeYes","Dante 'Daredevil' Johnson — mid-30s, muscular, clean-shaven head, groomed beard, black tee and leather bracelet. Fearless, adventurous, powerful presence."),
 ("noah","Noah","Navigator","M","nightOwl","Noah 'Navigator' Kim — early 30s, neatly styled black hair, light gray button-up. Observant, thoughtful, quiet confidence and intelligence."),
]
data = []
for cid, name, nick, dates, out, profile in cards_data:
    data.append({"id": cid, "name": name, "nick": nick, "dates": dates, "out": out,
                 "profile": profile, "card": CARDS[cid], "face": FACES[cid], "art": True, "new": False})
# Expansion cards — generator art uploaded 30 Dec 2026, sliced from the Lounge sheet
NEW_PROFILES = {
 "valentina": ("Vixen","drinkYes","Valentina, 'Vixen', is a salsa dancer with long dark waves and a playful smirk — champagne in hand, first on the dance floor, and the night is always young."),
 "grace": ("Gigi","nightOwl","Grace, 'Gigi', is a lounge singer — short natural curls, gold hoops, a laugh that fills the room. Warm, soulful, and an early riser who protects her mornings."),
 "chloe": ("Lucky","earlyRiser","Chloe, 'Lucky', is bright casino-host sparkle — blonde ponytail, big smile, up for anything spontaneous. A night owl who comes alive after dark."),
 "priya": ("Pearl","nightOwl","Priya, 'Pearl', is calm elegance in deep blue — thoughtful eyes, meaningful conversation, early mornings and quiet confidence."),
 "raven": ("Royale","smokeYes","Raven, 'Royale', is a poet with long braids and a mysterious half-smile — purple velvet, silver jewelry, and conversations that run deep into the night."),
 "marcus": ("Midas","kidsYes","Marcus, 'Midas', is smooth business confidence — burgundy suit, gold watch, a man who has his life built and is looking for someone to share it with."),
 "diego": ("Diablo","smokeYes","Diego, 'Diablo', is the charming troublemaker — slicked hair, open collar, tattoo at the neck and a grin that says the night could go anywhere."),
 "andre": ("Ace of Hearts","kidsYes","Andre, 'Ace of Hearts', is the old-soul romantic — gray three-piece suit, calm gentleman smile, family-minded and steady."),
 "tyler": ("Tex","nightOwl","Tyler, 'Tex', is easy country warmth in a denim jacket — direct, funny, early-to-rise and happier outdoors than in a club."),
 "kenji": ("Kingpin","earlyRiser","Kenji, 'Kingpin', is quiet, sharp confidence — charcoal suit, observant eyes, a night owl who says little and misses nothing."),
}
for cid, name, dates in [
    ("valentina","Valentina","F"),("grace","Grace","F"),("chloe","Chloe","F"),
    ("priya","Priya","F"),("raven","Raven","F"),
    ("marcus","Marcus","M"),("diego","Diego","M"),("andre","Andre","M"),
    ("tyler","Tyler","M"),("kenji","Kenji","M")]:
    nick, out, profile = NEW_PROFILES[cid]
    img = b64(f"assets/cards/new/{cid}.jpg")
    data.append({"id": cid, "name": name, "nick": nick, "dates": dates, "out": out,
                 "profile": profile, "card": img, "face": img, "art": True, "new": True})

html = (html.replace("__CARDS_JSON__", json.dumps(data))
            .replace("__BAR__", IMG["bar"]).replace("__BADGE__", IMG["badge"])
            .replace("__D_HOST__", IMG["dealer_host"]).replace("__D_DEALING__", IMG["dealer_dealing"])
            .replace("__D_SHUFFLE__", IMG["dealer_shuffle"])
            .replace("__CARDBACK__", IMG["cardback"]).replace("__SEATED__", IMG["seated"])
            .replace("__EXTERIOR__", IMG["exterior"]).replace("__THEME__", IMG["theme"])
            .replace("__GLASS__", IMG["glass"]))
index_html, asset_files = split_assets(html)
OUT.write_text(index_html)
for _path, _text in asset_files.items():
    _f = OUT.parent / _path
    _f.parent.mkdir(parents=True, exist_ok=True)
    _f.write_text(_text)
print("wrote", OUT, len(index_html)//1024, "KB +", len(asset_files), "asset files")
