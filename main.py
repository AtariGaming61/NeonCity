from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
import mimetypes
import os
from pathlib import Path
import secrets
from tempfile import NamedTemporaryFile
from threading import Lock
from urllib.parse import urlsplit
import webbrowser

PAGE = r"""<!doctype html>
<html lang="tr">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Neon City | NPC ve Performans Düzeltmesi</title>
<style>
#neonCompanionLossOverlay[hidden]{display:none!important}
*{box-sizing:border-box}body{margin:0;overflow:hidden;background:#a2bac9;color:#fff;font:15px system-ui}
#world{display:block;width:100vw;height:100vh;background:linear-gradient(#659bc1,#dae2e5);filter:saturate(1.08) contrast(1.035);image-rendering:auto}
#hud,#map,#help{position:fixed;background:#17242cf2;border:1px solid #778c9d;border-radius:7px}
#hud{left:14px;top:14px;padding:11px 14px;max-width:calc(100vw - 186px)}
#stars{color:#ffd365;font-size:22px;letter-spacing:2px}
#goal{color:#ffe3a5;margin-top:5px}
#clock{color:#a9d9f3;margin-bottom:4px}
#weatherStatus{color:#c7e7f2;font-size:13px;margin-top:2px}
#weatherLayer{position:fixed;inset:0;pointer-events:none;opacity:0;transition:opacity .8s;background-image:repeating-linear-gradient(105deg,transparent 0 17px,rgba(199,224,244,.48) 18px,transparent 19px 34px);background-size:72px 90px}
#weatherLayer.rain{opacity:.24;animation:weatherFall .48s linear infinite}
#weatherLayer.storm{opacity:.34;animation:weatherFall .34s linear infinite}
#weatherLayer.fog{opacity:.27;background:radial-gradient(ellipse at 50% 55%,rgba(211,224,229,.32),rgba(194,211,219,.08) 66%,transparent 100%)}
#weatherLayer.snow{opacity:.48;background-image:radial-gradient(circle,rgba(255,255,255,.9) 0 1.4px,transparent 1.7px),radial-gradient(circle,rgba(255,255,255,.72) 0 1px,transparent 1.4px);background-size:48px 55px,73px 81px;background-position:0 0,23px 11px;animation:weatherFall 2.4s linear infinite}
@keyframes weatherFall{to{background-position:-22px 90px}}
#map{right:14px;top:14px}#help{bottom:14px;left:50%;transform:translateX(-50%);width:max-content;max-width:97%;padding:8px 12px;text-align:center}
#aim{position:fixed;left:50%;top:50%;width:6px;height:6px;border-radius:100%;background:white;border:1px solid #20262b;transform:translate(-50%,-50%);pointer-events:none}
#notice{position:fixed;top:24%;width:100%;text-align:center;text-shadow:0 2px 5px black;pointer-events:none}
#scope{position:fixed;inset:0;pointer-events:none;background:radial-gradient(circle closest-side,transparent 78%,#121921 79%,#090e15 83%);display:none}
#scope::before,#scope::after{content:"";position:absolute;background:#162029;opacity:.85;left:50%;top:50%;transform:translate(-50%,-50%)}
#scope::before{width:43vh;height:1px}#scope::after{width:1px;height:43vh}
#subtitle{position:fixed;left:50%;bottom:13%;transform:translateX(-50%);padding:9px 16px;background:#111827dc;color:#fff;display:none;text-align:center}
#hint{position:fixed;bottom:62px;text-align:center;width:100%;pointer-events:none;text-shadow:0 2px 5px #000}
#menu{position:fixed;inset:0;display:grid;place-items:center;background:#12212b81}
#menu[hidden]{display:none}article{width:min(460px,92vw);padding:27px;background:#182832;border:1px solid #7f9ba7;border-radius:10px}
h1{margin:0;font-size:37px}p{color:#d8e5ea;line-height:1.45}
button{padding:10px 19px;font:700 16px system-ui;border:0;border-radius:5px;background:#cce8db;color:#162f29;cursor:pointer}
#saveStatus{font-size:13px;color:#aad8bf;margin:.7rem 0 0}
@media(max-width:600px){#map{width:104px;height:104px;right:9px;top:9px}#hud{left:9px;top:9px;max-width:calc(100vw - 132px);padding:8px 10px;font-size:13px}#stars{font-size:16px}#notice{top:155px;font-size:13px;padding:0 12px}#help,#hint{font-size:12px}}
#missionPicker{margin-top:12px;border:1px solid #708794;border-radius:6px;padding:9px}#missionPicker select{width:min(100%,340px);margin:4px 0;font:inherit}#missionPicker small{display:block;color:#bed6e2;margin-top:6px}#menu article{max-height:96vh;overflow:auto}
#cityPanel{position:fixed;inset:0;display:grid;place-items:center;background:#091623a8;z-index:12}#cityPanel[hidden]{display:none}#cityPanel article{max-height:88vh;overflow:auto;min-width:min(400px,94vw)}#cityPanel li{padding:6px 4px;list-style:none}#cityPanel li span{font-size:13px;color:#c3d2e1}#cityContent{margin-bottom:14px}#cityPanel button{margin:3px}#routeInfo{color:#8ce3ef;font-size:13px}
#sportHUD{position:fixed;left:50%;top:14px;transform:translateX(-50%);z-index:9;max-width:min(760px,94vw);padding:10px 16px;border:1px solid #a8d7df;border-radius:10px;background:#102431ed;color:#f4fbff;text-align:center;box-shadow:0 8px 30px #0006;pointer-events:none}
#sportHUD[hidden]{display:none}#sportHUD strong{display:block;color:#ffe0a0;font-size:16px;margin-bottom:3px}#sportHUD span{display:block;font-size:13px;line-height:1.4}
#sportsMiniGame{position:fixed;inset:0;z-index:25;display:grid;place-items:center;background:#06111deF;padding:14px}
#sportsMiniGame[hidden]{display:none}#sportsMiniGame article{width:min(820px,98vw);max-height:96vh;overflow:auto;padding:18px;background:#172a35;border:1px solid #82a8ae}
#sportsMiniHead{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap}#sportsMiniHead h2{margin:0}
#sportsMiniCanvas{display:block;width:100%;height:auto;aspect-ratio:16/9;background:#244b42;border-radius:8px;border:1px solid #78949d;touch-action:none}
#sportsMiniStatus{min-height:1.6em;color:#ffe6a5;font-weight:700;margin:8px 0}
#sportsMiniControls{display:flex;gap:8px;flex-wrap:wrap;align-items:center}#sportsMiniControls button{padding:9px 14px}#sportsMiniHint{color:#c3d8df;font-size:13px}
#atlasPanel{position:fixed;inset:0;background:#0b1322e8;z-index:20;padding:12px;display:grid;place-items:center}#atlasPanel[hidden]{display:none}#atlasPanel article{width:min(1050px,98vw);max-height:96dvh;padding:14px;overflow:auto}#atlasHeader{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap}#atlasHeader h2{margin:.2em 0}#atlasDrawing{width:100%;max-height:55dvh;display:block;border-radius:7px}#atlasLegend{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:7px}#atlasLegend h3{margin:7px 0 3px;font-size:13px}#atlasLegend button{font-size:12px;padding:4px 6px;margin:2px}#atlasStatus{font-size:13px;color:#aee8de;min-height:1.3em}

#intro{position:fixed;inset:0;z-index:30;display:grid;align-items:end;padding:clamp(22px,7vw,95px);background:linear-gradient(90deg,#061521f5 4%,#0d2331b8 51%,#19283516),linear-gradient(0deg,#061521f8,#06152100 70%)}
#intro[hidden]{display:none}#intro>div{max-width:680px}
#characterSelect,#careerSelect{position:fixed;inset:0;z-index:40;display:grid;place-items:center;background:linear-gradient(135deg,#091a2beF,#152d3df2);padding:14px}#characterSelect[hidden],#careerSelect[hidden]{display:none}#characterSelect article,#careerSelect article{width:min(820px,94vw);padding:clamp(20px,4vw,38px);text-align:center;background:#172b39;border:1px solid #87a9b8;border-radius:16px;box-shadow:0 24px 70px #0009}#characterSelect h2,#careerSelect h2{font-size:clamp(27px,5vw,42px);margin:0 0 8px}#characterSelect p,#careerSelect p{margin:0 auto 20px;max-width:600px;color:#c9dce7}#characterSelect .choices,#careerSelect .choices{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}#careerSelect .choices{grid-template-columns:repeat(2,minmax(0,1fr))}#characterSelect button,#careerSelect button{width:100%;padding:18px 12px;border-radius:12px;font-size:18px;background:#d9efe6}#characterSelect button span,#careerSelect button span{display:block;font-size:42px;margin-bottom:8px}#characterSelect button small,#careerSelect button small{display:block;font-size:12px;font-weight:500;color:#31534b;margin-top:5px}#careerSelect button{min-height:122px;background:#d4e8f4}#storyCinematic{position:fixed;inset:0;z-index:70;display:grid;place-items:center;padding:clamp(10px,3vw,30px);background:radial-gradient(ellipse at center,#142c3a 0%,#03080f 82%)}
#storyCinematic[hidden]{display:none}#storyCinemaFrame{width:min(1100px,96vw);position:relative;border:1px solid #8bb9c5;border-radius:14px;overflow:hidden;box-shadow:0 25px 90px #000c;background:#07131e}
#storyCanvas{display:block;width:100%;height:auto;aspect-ratio:16/9;background:#0b1e2c}
#storyCinemaCaption{position:absolute;left:0;right:0;bottom:0;padding:clamp(14px,3vw,28px);background:linear-gradient(transparent,#06111af5 24%);text-align:left}
#storyCinemaCaption strong{display:block;color:#ffe0a0;font-size:clamp(13px,2vw,18px);letter-spacing:.16em;text-transform:uppercase;margin-bottom:6px}
#storyCinemaCaption p{font-size:clamp(15px,2.2vw,23px);line-height:1.35;margin:0 0 12px;color:#f2f7f5;max-width:850px}
#storyCinemaActions{display:flex;gap:8px;justify-content:flex-end;flex-wrap:wrap}#storyCinemaActions button{padding:9px 16px}
#matchStatus{position:fixed;top:18%;left:50%;transform:translateX(-50%);z-index:7;display:none;min-width:240px;padding:9px 15px;text-align:center;background:#102235e8;border:1px solid #b8dfc8;border-radius:8px;color:#fff;font-weight:700;pointer-events:none;text-shadow:0 1px 3px #000}@media(max-width:520px){#characterSelect .choices,#careerSelect .choices{grid-template-columns:1fr}#matchStatus{top:22%;font-size:12px}}
#intro h1{font-size:clamp(48px,11vw,138px);letter-spacing:-.079em;line-height:.86;color:#ffefd8}
#intro h1 span{display:block;font-size:.39em;font-weight:600;letter-spacing:-.035em;color:#d1f5e5;margin-top:.45em}
#intro p{max-width:440px;margin:1.55em 0}
#introStatus{color:#ffd5b2;font-weight:650;max-width:650px}
#introStatus[hidden]{display:none}
#intro button{font-size:17px;padding:13px 23px;background:#ffd08d;color:#211912}
#intro button:disabled{opacity:.55;cursor:not-allowed}
#gymProgress{position:fixed;bottom:108px;left:50%;transform:translateX(-50%);background:#0c2924;padding:10px 14px;border-radius:6px;max-width:94vw}#gymProgress[hidden]{display:none}
#trainingProgress{width:152px;vertical-align:middle;accent-color:#8fe0b7}

#missionToggle{position:fixed;right:14px;top:180px;z-index:11;padding:9px 13px;background:#ffe0a0;color:#17232b;border:1px solid #9fbdc6;box-shadow:0 5px 18px #0006;font-size:14px}
#missionToggle[hidden]{display:none}
#missionPanel,#settingsPanel{position:fixed;inset:0;display:grid;place-items:center;padding:12px;background:#071522df;z-index:28}
#missionPanel[hidden],#settingsPanel[hidden]{display:none}
#missionPanel article,#settingsPanel article{width:min(820px,96vw);max-height:94vh;overflow:auto;padding:17px;background:#172a36;border:1px solid #83a5b3;border-radius:12px;box-shadow:0 18px 70px #0009}
#missionHeader,#settingsHeader{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
#missionHeader h2,#settingsHeader h2{margin:0;color:#ffe0a0}
#missionTabs{display:flex;gap:8px;flex-wrap:wrap;margin:14px 0 10px}
#missionTabs button{font-size:14px;padding:8px 13px}
#missionTabs button.active{background:#ffe0a0;outline:2px solid #fff4d1}
#missionContent{max-height:66vh;overflow:auto;padding-right:3px}
.missionSummary{padding:12px;margin:8px 0 12px;background:#203b49;border:1px solid #638494;border-radius:8px}
.missionSummary strong{color:#ffe0a0}
.missionRows{display:grid;gap:7px}
.missionRow{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:9px;align-items:center;padding:9px 11px;background:#20303b;border:1px solid #435e6b;border-radius:7px}
.missionRow.done{border-color:#4b9576;background:#1d3b35}
.missionRow.current{border-color:#d7b36d;background:#3d3526}
.missionRow b{display:block;color:#f1f6f8;font-size:14px}
.missionRow small{display:block;color:#bfd0d9;margin-top:3px;font-size:12px;line-height:1.35}
.missionStatus{font-size:12px;font-weight:800;white-space:nowrap;color:#b9d5e4}
.missionRow.done .missionStatus{color:#8ee0b4}
.missionRow.current .missionStatus{color:#ffdfa0}
#settingsContent{max-height:76vh;overflow:auto;margin-top:12px}
.controlIntro{padding:10px 12px;background:#203b49;border-radius:7px;color:#d8e6ec;line-height:1.45}
.controlGroup{margin:14px 0}
.controlGroup h3{margin:0 0 7px;color:#ffe0a0;font-size:16px}
.controlRow{display:grid;grid-template-columns:minmax(105px,150px) minmax(0,1fr);gap:9px;align-items:center;padding:8px 10px;border-bottom:1px solid #3c5664}
.controlRow kbd{display:inline-block;width:max-content;max-width:100%;padding:4px 8px;border:1px solid #7d9eaa;border-bottom-width:3px;border-radius:5px;background:#0d1c27;color:#fff;font:700 12px ui-monospace,monospace;white-space:normal}
.controlRow span{color:#eef4f6;font-size:13px;line-height:1.35}
.controlRow small{grid-column:2;color:#a9bfca;font-size:11px;margin-top:-5px}
@media(max-width:600px){#missionToggle{top:126px;right:9px;padding:7px 10px;font-size:12px}#missionPanel article,#settingsPanel article{padding:12px}#missionContent{max-height:70vh}.missionRow{grid-template-columns:1fr;gap:4px}.missionStatus{white-space:normal}.controlRow{grid-template-columns:1fr;gap:5px}.controlRow small{grid-column:1;margin-top:0}}


#lifeToggle{position:fixed;right:14px;top:230px;z-index:12;padding:9px 13px;background:#b8f0df;color:#142b2b;border:1px solid #6f9f99;box-shadow:0 5px 18px #0006;font-size:14px}
#lifeToggle[hidden]{display:none}
#lifePanel{position:fixed;inset:0;z-index:31;display:grid;place-items:center;padding:12px;background:#071522e8}
#lifePanel[hidden]{display:none}
#lifePanel article{width:min(920px,97vw);max-height:94vh;overflow:auto;padding:16px;background:#172a36;border:1px solid #83a5b3;border-radius:12px;box-shadow:0 18px 70px #0009}
#lifeHeader{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}
#lifeHeader h2{margin:0;color:#b8f0df}
#lifeTabs{display:flex;gap:7px;flex-wrap:wrap;margin:13px 0}
#lifeTabs button{font-size:13px;padding:8px 11px}
#lifeTabs button.active{background:#b8f0df;color:#142b2b;outline:2px solid #e5fff7}
#lifeContent{max-height:70vh;overflow:auto;padding:2px}
.lifeGrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:9px}
.lifeCard{background:#203b49;border:1px solid #526f7c;border-radius:8px;padding:11px;min-width:0}
.lifeCard h3{margin:0 0 6px;color:#ffe0a0;font-size:15px}
.lifeCard p{margin:5px 0;color:#dce8ed;font-size:13px;line-height:1.45}
.lifeCard button{margin:4px 4px 2px 0;font-size:13px}
.lifePill{display:inline-block;padding:3px 7px;border-radius:99px;background:#315c63;color:#dbfff4;font-size:11px;margin:2px}
.lifeSlot{display:grid;grid-template-columns:1fr auto auto;gap:8px;align-items:center;padding:10px;margin:7px 0;background:#203b49;border:1px solid #526f7c;border-radius:8px}
.lifeSlot small{display:block;color:#bed2dc;margin-top:3px}
#lifePanel button{cursor:pointer}
body.neon-photo #hud,body.neon-photo #map,body.neon-photo #help,body.neon-photo #hint,body.neon-photo #notice,body.neon-photo #aim,body.neon-photo #gymProgress,body.neon-photo #subtitle,body.neon-photo #sportHUD,body.neon-photo #missionToggle,body.neon-photo #lifeToggle,body.neon-photo .tag,body.neon-photo #matchStatus{opacity:0!important;pointer-events:none!important}
@media(max-width:600px){#lifeToggle{top:175px;right:9px;padding:7px 10px;font-size:12px}#lifePanel article{padding:10px}.lifeSlot{grid-template-columns:1fr 1fr}.lifeSlot>div:first-child{grid-column:1/-1}}


.worldStats{padding:10px 12px;margin:8px 0;background:#203b49;border:1px solid #62808d;border-radius:8px;color:#e8f3f6;line-height:1.55}
#cityPanel h3{color:#ffe0a0}
#lifeTabs{overflow-x:auto;max-width:100%;padding-bottom:4px}
#neonGuideToggle{position:fixed;right:14px;top:280px;z-index:18;padding:7px 12px;font-size:13px;background:#d8eee8;color:#15312c;border:1px solid #9bc4c2;box-shadow:0 3px 12px #0005}
#neonGuidePanel{position:fixed;right:14px;top:322px;z-index:19;width:min(340px,calc(100vw - 28px));padding:13px 15px;background:#10232ff2;border:1px solid #87aebd;border-radius:10px;box-shadow:0 12px 34px #0009;color:#f0f7fa;font-size:13px;line-height:1.45}
#neonGuidePanel[hidden]{display:none!important}
#neonGuidePanel p{margin:8px 0;color:#d5e7ed}
.neonGuideHead{display:flex;justify-content:space-between;align-items:center;gap:10px;color:#ffe0a0}
.neonGuideHead button{padding:3px 10px;font-size:18px}
@media(max-width:600px){#neonGuideToggle{top:224px;right:9px}#neonGuidePanel{top:266px;right:9px}}
</style>
<body>
<canvas id="world"></canvas>
<div id="weatherLayer" aria-hidden="true"></div>
<div id="hud"><div id="stars"></div><div id="routeInfo"></div><div id="clock"></div><div id="weatherStatus"></div><b id="stats"></b><div id="goal"></div></div>
<canvas id="map" width="154" height="154" aria-label="Mini harita"></canvas>
<div id="scope"></div><div id="aim"></div><div id="notice"></div><div id="hint"></div><div id="gymProgress" hidden><span id="gymActivity"></span> <progress id="trainingProgress" max="4" value="0" aria-label="Antrenman ilerlemesi"></progress></div><div id="subtitle"></div><div id="sportHUD" hidden><strong id="sportHudTitle">Sahada oyun</strong><span id="sportHudScore"></span><span id="sportHudHelp">WASD ile hareket · Ok tuşlarıyla yönel · Boşluk basılı tutup bırak: şut/servis · Esc: sahadan çık</span></div>
<div id="help">WASD hareket · E bin/in · J etkileşim (4,5 m) · Sağ tık nişan · Q yumruk · C siper · Boşluk zıpla/el freni · Y Bahadır · O Ömer · Yaman'a yaklaşınca J · L araç kapıları/kaput/bagaj · F5 kamera · V ses · N radyo · H korna · Tab / I telefon · M harita/GPS · Görevler: sağ üst · F6: Şehir Yaşamı · F8: Fotoğraf modu · F9: Fotoğraf çek · Esc: duraklat / ayarlar · Marina: J ile balık tut · Deniz aracı: WASD ile sür, E ile bin/in (iskelede) · Spor: J ile sahaya gir · WASD hareket · P pas / geri pas · Ok yön · Boşluk şut/servis · Esc çık</div>
<section id="intro" aria-label="Oyun giriş ekranı"><div>
<h1>Neon City<span>Boğaz Mahalleleri</span></h1>
<p>Boğaz’ın kayıp ışık ağını yeniden kur. Şehrin mahallelerini keşfet, kendi kariyerini oluştur, takımını bul ve Neon City’nin geleceğini değiştir.</p>
<p id="introStatus" hidden role="status" aria-live="polite"></p>
<button id="introEnter" type="button">Şehre gir</button>
</div></section>
<section id="characterSelect" hidden aria-label="Karakter seçimi"><article><h2>Karakterini seç</h2><p>Neon City macerana hangi karakterle başlamak istersin? Seçimin kayıt dosyana kaydedilir; daha sonra yeni oyunda değiştirebilirsin.</p><div class="choices"><button id="chooseMale" type="button"><span>🧑</span>Erkek karakter<small>Erkek avatar</small></button><button id="chooseFemale" type="button"><span>👩</span>Kız karakter<small>Kız avatar</small></button></div></article></section>
<section id="careerSelect" hidden aria-label="Kariyer seçimi"><article><h2>Kariyerini seç</h2><p>Neon City'de nasıl bir yol çizmek istersin? Bu seçim başlangıç kariyerini belirler. Diğer spor alanlarında da antrenman yapabilirsin.</p><div class="choices"><button id="careerFootball" type="button"><span>⚽</span>Futbol kariyeri<small>Takım seçmeleri ve lig maçları</small></button><button id="careerVolleyball" type="button"><span>🏐</span>Voleybol kariyeri<small>Servis, takım oyunu ve turnuva</small></button><button id="careerBasketball" type="button"><span>🏀</span>Basketbol kariyeri<small>Şut, pas ve şehir ligi</small></button><button id="careerExplorer" type="button"><span>🌆</span>Şehir kâşifi<small>Sporları sonradan deneyebilirsin</small></button></div></article></section>
<section id="storyCinematic" hidden aria-label="Neon City hikâye animasyonu"><div id="storyCinemaFrame"><canvas id="storyCanvas" width="1100" height="620"></canvas><div id="storyCinemaCaption"><strong id="storyChapter">Kayıp Işıklar · Giriş</strong><p id="storyCaption">Boğaz'ın ışıkları birer birer sönüyor...</p><div id="storyCinemaActions"><button id="storySkip" type="button">Animasyonu atla</button><button id="storyContinue" type="button" hidden>Şehre yolculuğa başla</button></div></div></div></section>
<div id="matchStatus" role="status" aria-live="polite"></div>
<div id="menu" hidden><article><h1>Neon City Boğaz Mahalleleri</h1>
<p id="info">Kayıp Işıklar hikâyesi, spor kariyerleri ve yaşayan mahalleler seni bekliyor.</p>
<button id="start">Oyuna başla</button> <button id="restart" hidden>Görevi tekrar başlat</button> <button id="newGame" type="button">Yeni oyun</button> <button id="storyButton" type="button">Neon City hikâyesi</button> <button id="achievements" type="button">Başarımlar</button> <button id="menuMission" type="button">Görevler</button> <button id="settingsButton" type="button">Ayarlar</button> <button id="openAtlas" type="button">Şehir haritası</button><fieldset id="missionPicker"><legend>Görev seç</legend><label for="missionNumber">Görev numarası</label> <select id="missionNumber"></select> <button id="practiceStart" type="button">Göreve git</button><small>Ana kayıt korunur.</small></fieldset><p id="saveStatus" role="status"></p></article></div>
<div id="cityPanel" hidden><article><h2 id="cityTitle"></h2><div id="cityContent"></div><button id="cityClose" type="button">Kapat</button></article></div>
<button id="missionToggle" type="button" hidden>📋 Görevler</button>
<section id="missionPanel" hidden aria-label="Ana ve yan görevler"><article>
  <div id="missionHeader"><h2>Görev Takip Defteri</h2><button id="missionClose" type="button">Kapat</button></div>
  <div id="missionTabs"><button id="missionTabMain" class="active" type="button">Ana görevler</button><button id="missionTabSide" type="button">Yan görevler</button></div>
  <div id="missionContent" aria-live="polite"></div>
</article></section>
<section id="settingsPanel" hidden aria-label="Ayarlar ve kontroller"><article>
  <div id="settingsHeader"><h2>Ayarlar · Kontroller</h2><button id="settingsClose" type="button">Kapat</button></div>
  <div id="settingsContent"></div>
</article></section>
<div id="sportsMiniGame" hidden aria-label="Spor mini oyunu"><article>
  <div id="sportsMiniHead"><h2 id="sportsMiniTitle">Spor mini oyunu</h2><button id="sportsMiniBack" type="button">Kariyer menüsüne dön</button></div>
  <canvas id="sportsMiniCanvas" width="960" height="540"></canvas>
  <div id="sportsMiniStatus" aria-live="polite">Ok tuşlarıyla hedef al, Boşluk tuşunu basılı tutup bırak.</div>
  <div id="sportsMiniControls"><button id="sportsAimLeft" type="button">← Hedef</button><button id="sportsMiniShoot" type="button">Şut / Servis</button><button id="sportsAimRight" type="button">Hedef →</button><button id="sportsMiniReplay" type="button">Yeniden oyna</button></div>
  <p id="sportsMiniHint">5 deneme hakkın var. ← / → ile hedef al; Boşluk veya ŞUT / SERVİS düğmesini basılı tutup bırakınca topu gönder. ESC ile kariyer menüsüne dön.</p>
</article></div>
<div id="atlasPanel" hidden><article><div id="atlasHeader"><h2>Şehir haritası</h2><div><button id="atlasClear" type="button">Rotayı sıfırla</button> <button id="atlasClose" type="button">Kapat</button></div></div><div id="atlasStatus" aria-live="polite">Bir yer seçerek rota oluştur.</div><svg id="atlasDrawing" viewBox="0 0 820 530" aria-label="Yer işaretleri ve şehir yolları"></svg><div id="atlasLegend"></div></article></div>
<button id="neonGuideToggle" type="button" aria-expanded="false" aria-controls="neonGuidePanel">? Kontroller</button><aside id="neonGuidePanel" hidden aria-label="Neon City başlangıç rehberi"><div class="neonGuideHead"><b>Neon City · Hızlı Rehber</b><button id="neonGuideClose" type="button" aria-label="Rehberi kapat">×</button></div><p><b>Hareket:</b> Ayarlardaki tuş atamalarını kullan. Varsayılan: W A S D.</p><p><b>E:</b> Araca bin/in · <b>J:</b> Yakındaki kişi veya nesneyle etkileşim (4,5 m).</p><p><b>Tab:</b> Telefon · <b>M:</b> Harita ve GPS · <b>F6:</b> Şehir Yaşamı.</p><p><b>Space:</b> Yaya iken zıpla, araçta el freni · <b>F5:</b> Kamera.</p><p><b>G:</b> Merdivenli binalarda kat değiştir · <b>Esc:</b> Duraklat ve ayarları aç.</p><p><b>İpucu:</b> Sarı görev yazısını takip et. Haritadaki simgelere tıklayarak hedefe rota çiz.</p></aside>
<script id="vert" type="x-shader/x-vertex">
precision highp float;
attribute vec3 pos,normal,color;
attribute float material;
uniform vec3 eye,right,up,forward;
uniform vec2 lens;
varying vec3 p,n,c;
varying float m,depth;
void main(){
 vec3 d=pos-eye;
 float z=dot(d,forward);
 gl_Position=vec4(dot(d,right)*lens.x,dot(d,up)*lens.y,z*1.0004-.16,z);
 p=pos;n=normal;c=color;m=material;depth=z;
}
</script>
<script id="frag" type="x-shader/x-fragment">
precision highp float;
uniform vec3 eye;
uniform vec3 sunDirection,sunColor,skyAmbient,groundAmbient;
uniform float sunStrength,nightAmount,waterTime,detailLevel,weatherFog,rainAmount;
varying vec3 p,n,c;
varying float m,depth;
const float PI=3.14159265359;
float grain(vec2 q){
 vec3 a=fract(vec3(q.xyx)*.1031);
 a+=dot(a,a.yzx+33.33);
 return fract((a.x+a.y)*a.z);
}
vec3 toLinear(vec3 s){
 return mix(s/12.92,pow((s+.055)/1.055,vec3(2.4)),step(vec3(.04045),s));
}
vec3 toSRGB(vec3 l){
 l=max(l,vec3(0.0));
 return mix(l*12.92,1.055*pow(l,vec3(1.0/2.4))-.055,step(vec3(.0031308),l));
}
float distributionGGX(vec3 N,vec3 H,float roughness){
 float a=roughness*roughness;
 float a2=a*a;
 float NdotH=max(dot(N,H),0.0);
 float NdotH2=NdotH*NdotH;
 float denom=NdotH2*(a2-1.0)+1.0;
 return a2/max(PI*denom*denom,.0001);
}
float geometrySchlickGGX(float NdotV,float roughness){
 float r=roughness+1.0;
 float k=(r*r)/8.0;
 return NdotV/max(NdotV*(1.0-k)+k,.0001);
}
float geometrySmith(vec3 N,vec3 V,vec3 L,float roughness){
 return geometrySchlickGGX(max(dot(N,V),0.0),roughness)*
        geometrySchlickGGX(max(dot(N,L),0.0),roughness);
}
vec3 fresnelSchlick(float cosTheta,vec3 F0){
 return F0+(1.0-F0)*pow(1.0-clamp(cosTheta,0.0,1.0),5.0);
}
vec3 acesToneMap(vec3 x){
 return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.0,1.0);
}

uniform vec3 shadeCenter,shadeSide,shadeUp,shadeForward;
uniform float shadeEnabled,shadePixel;
uniform sampler2D shadeTexture;
float shadeTap(vec2 uv,float compareDepth){
 vec2 pair=texture2D(shadeTexture,uv).rg;
 float stored=dot(pair,vec2(65280.0,255.0))/65534.0;
 return step(compareDepth,stored);
}
float daylightShade(vec3 world,vec3 surfaceNormal){
 if(shadeEnabled<.5||nightAmount>.93) return 1.0;
 vec3 r=world-shadeCenter;
 vec2 uv=vec2(dot(r,shadeSide),dot(r,shadeUp))/160.0+.5;
 if(min(uv.x,uv.y)<.013||max(uv.x,uv.y)>.987) return 1.0;
 float bias=mix(.0024,.00060,abs(dot(surfaceNormal,shadeForward)));
 float current=dot(r,shadeForward)/220.0+.5-bias;
 vec2 k=vec2(shadePixel,0.0);
 float light=shadeTap(uv,current);
 if(depth<54.0&&detailLevel>1.08){
   vec2 d=vec2(shadePixel,shadePixel);
   light=(light+shadeTap(uv+k,current)+shadeTap(uv-k,current)+
          shadeTap(uv+k.yx,current)+shadeTap(uv-k.yx,current)+
          shadeTap(uv+d,current)+shadeTap(uv-d,current)+
          shadeTap(uv+vec2(d.x,-d.y),current)+shadeTap(uv+vec2(-d.x,d.y),current))*.111111;
 }else if(depth<64.0&&detailLevel>.72){
   light=(light+shadeTap(uv+k,current)+shadeTap(uv-k,current)+
          shadeTap(uv+k.yx,current)+shadeTap(uv-k.yx,current))*.2;
 }else{
   light=(light+shadeTap(uv+k,current)+shadeTap(uv-k,current))*.33333;
 }
 float edge=smoothstep(.39,.485,max(abs(uv.x-.5),abs(uv.y-.5)));
 return mix(light,1.0,max(nightAmount,edge));
}

void main(){
 // Soft world-space overlay materials: radial contact shadows and forward headlight pools.
 if(m>9.70){
   vec2 uv=clamp(c.rg,vec2(0.0),vec2(1.0));
   float alpha=0.0;
   vec3 effectColor=vec3(.018,.024,.032);
   if(m<9.80){
     float radial=length((uv-.5)*2.0);
     alpha=(1.0-smoothstep(.48,1.0,radial))*c.b;
   }else{
     float across=abs((uv.x-.5)*2.0);
     float sideFade=1.0-smoothstep(.70,1.0,across);
     float nearFade=smoothstep(0.0,.055,uv.y);
     float farFade=1.0-smoothstep(.42,1.0,uv.y);
     alpha=sideFade*nearFade*farFade*c.b;
     effectColor=vec3(1.0,.79,.48);
   }
   gl_FragColor=vec4(effectColor,alpha);
   return;
 }
 vec3 nrm=normalize(n);
 vec3 base=c;

 // Yüzeye göre hafif prosedürel kaplama: asfalt, beton ve taşta mikro doku.
 if(m>.5&&m<1.5){
   float fineDetail=.5;
   if(depth<78.0&&detailLevel>.62) fineDetail=mix(grain(floor(p.xz*38.0)),.5,smoothstep(26.0,78.0,depth));
   float patches=grain(floor(p.xz*.47));
   base*=.77+.29*fineDetail+.12*patches;
   if(nrm.y>.82){
     vec2 square=fract(p.xz*.21);
     float joint=step(.013,min(square.x,square.y));
     base*=mix(.90,1.0,joint);
   }
 }
 if(m>1.5&&m<2.5){
   vec2 uv=(abs(nrm.x)>.5?p.zy:p.xy)/vec2(.75,.31);
   uv.x+=mod(floor(uv.y),2.0)*.5;
   vec2 f=fract(uv);
   float joint=smoothstep(.014,.054,min(min(f.x,1.0-f.x),min(f.y,1.0-f.y)));
   float stoneNoise=.94+.12*grain(floor(uv*2.0));
   base=mix(base*.53+vec3(.10),base*stoneNoise,joint);
   // Repeated façade windows: dark reflective glass by day, selectively warm at night.
   if(abs(nrm.y)<.34&&p.y>3.0){
     vec2 facade=abs(nrm.x)>.5?vec2(p.z,p.y):vec2(p.x,p.y);
     vec2 cell=floor(facade*vec2(.235,.30));
     vec2 local=fract(facade*vec2(.235,.30));
     float pane=step(.13,local.x)*step(local.x,.87)*step(.10,local.y)*step(local.y,.90);
     float litWindow=step(.48,grain(cell+vec2(37.1,11.8)));
     vec3 dayGlass=vec3(.035,.075,.115);
     vec3 warmGlass=vec3(1.0,.59,.28)*(.82+.18*sin(waterTime*1.1+cell.x+cell.y));
     vec3 windowColor=mix(dayGlass,warmGlass,nightAmount*litWindow);
     base=mix(base,windowColor,pane*.84);
   }
 }
 if(m>2.5&&m<3.5){
   float shine=pow(1.0-abs(dot(normalize(eye-p),nrm)),2.0);
   base=mix(base,vec3(.62,.76,.85),.14+.48*shine);
 }
 // Deniz yüzeyinde dalga normali ve Fresnel yansıması.
 bool waterSurface=(m>2.5&&m<3.5&&p.y<-.3);
 if(waterSurface){
   float rolling=sin(p.x*.41+p.z*.28+waterTime*.93);
   float shortWave=sin(p.x*1.65+p.z*.85+waterTime*2.7)*sin(p.z*2.3-p.x*.5-waterTime*1.8);
   float ripples=rolling*.33+shortWave*.67;
   nrm=normalize(nrm+vec3(ripples*.14,0.0,shortWave*.16));
   base=mix(base*.56,vec3(.50,.69,.79),.24+ripples*.12);
 }

 vec3 albedo=toLinear(clamp(base,0.0,1.0));
 if(m>4.5&&m<7.5){
   // Lamba ve neon parçaları: çevre aydınlatması etkisi veren emisyon.
   float pulse=.96+.04*sin(waterTime*2.1+p.x*.17+p.z*.13);
   vec3 emission=albedo*(1.52*pulse);
   float hazeGlow=pow(max(albedo.r,max(albedo.g,albedo.b)),2.0)*.16;
   vec3 glow=emission+vec3(1.0,.66,.34)*hazeGlow;
   float haze=1.0-exp(-max(0.0,depth-35.0)*(.0028+weatherFog*.015));
   vec3 air=mix(mix(vec3(.68,.77,.84),vec3(.10,.15,.27),nightAmount),vec3(.54,.63,.70),weatherFog*.78);
   gl_FragColor=vec4(toSRGB(mix(glow,air,haze)),1.0);
   return;
 }

 // Prosedürel PBR parametreleri: kaplama türüne göre pürüzlülük ve metalik oran.
 float roughness=.68;
 float metallic=.04;
 if(m<.5){roughness=.58;metallic=.025;}
 else if(m<1.5){roughness=mix(.88,.43,rainAmount);metallic=.025;}
 else if(m<2.5){roughness=.79;metallic=.035;}
 else if(m<3.5){roughness=waterSurface?.075:.19;metallic=waterSurface?.20:.12;}
 else {roughness=.57;metallic=.08;}
 roughness=clamp(roughness+(grain(floor(p.xz*17.0))-.5)*.035,.045,.96);

 float shadow=daylightShade(p,nrm);
 vec3 N=normalize(nrm);
 vec3 V=normalize(eye-p);
 vec3 L=normalize(sunDirection);
 vec3 H=normalize(V+L);
 float NdotL=max(dot(N,L),0.0);
 float NdotV=max(dot(N,V),.001);
 float NdotH=max(dot(N,H),0.0);
 float VdotH=max(dot(V,H),0.0);
 vec3 F0=mix(vec3(.04),albedo,metallic);
 vec3 F=fresnelSchlick(VdotH,F0);
 float D=distributionGGX(N,H,roughness);
 float G=geometrySmith(N,V,L,roughness);
 vec3 specular=(D*G*F)/max(4.0*NdotV*max(NdotL,.001),.001);
 vec3 kD=(vec3(1.0)-F)*(1.0-metallic);
 vec3 radiance=sunColor*sunStrength;
 vec3 direct=(kD*albedo/PI+specular)*radiance*NdotL*mix(.58,1.0,shadow);

 // Gökyüzü/zemin yarımküre ışığı ve yumuşak temas kararması.
 float hemi=clamp(N.y*.5+.5,0.0,1.0);
 vec3 ambientColor=mix(groundAmbient,skyAmbient,hemi);
 float contactAO=1.0;
 if(N.y>.78) contactAO=mix(.91,1.0,smoothstep(.04,3.2,p.y));
 else contactAO=mix(.94,1.0,smoothstep(.0,2.4,p.y));
 float materialAO=1.0-(1.0-grain(floor(p.xz*2.3)))*.035;
 vec3 ambient=albedo*(1.0-metallic)*ambientColor*contactAO*materialAO;
 vec3 lit=ambient+direct+albedo*vec3(.012,.015,.021);

 // Repeated warm light pools suggest street lamps without adding per-lamp geometry.
 if(m>.5&&m<1.5&&nightAmount>.18&&N.y>.72){
   vec2 streetCell=mod(p.xz+13.5,27.0)-13.5;
   float streetPool=exp(-dot(streetCell,streetCell)*.060);
   lit+=vec3(1.0,.53,.27)*streetPool*nightAmount*.205;
 }
 // Yağmur asfaltı ıslatır; düşük pürüzlülük yansımayı güçlendirir.
 if(rainAmount>.05&&m>.5&&m<1.5&&N.y>.72){
   float wet=rainAmount*(.14+.16*grain(floor(p.xz*4.0)));
   float wetFresnel=pow(1.0-max(0.0,dot(N,V)),3.0);
   float puddle=step(.56,grain(floor(p.xz*1.35+vec2(7.0,19.0))));
   vec3 reflectedRoad=mix(vec3(.23,.31,.39),vec3(.10,.17,.27),nightAmount);
   lit+=vec3(.075,.098,.125)*wet*(.42+wetFresnel);
   lit=mix(lit,reflectedRoad,clamp(wet*puddle*.34,0.0,.20));
 }

 // Cam ve su yüzeylerinde çevre yansıması.
 if(m>2.5&&m<3.5){
   float facing=1.0-abs(dot(V,N));
   float fresnel=pow(clamp(facing,0.0,1.0),5.0);
   vec3 reflectedSky=mix(vec3(.43,.62,.75),vec3(.19,.29,.46),nightAmount);
   float reflectAmount=waterSurface?(.18+fresnel*.58):(.08+fresnel*.52);
   lit=mix(lit,reflectedSky,clamp(reflectAmount,0.0,.78));
   if(waterSurface){
     float sparkle=pow(max(0.0,dot(N,normalize(V+L))),42.0);
     lit+=sparkle*sunStrength*vec3(.13,.17,.20);
     float streak=pow(max(0.0,sin(p.x*1.5+sin(p.z*.9+waterTime*1.7))),14.0);
     vec3 hue=mod(floor(p.x/27.0),2.0)<1.0?vec3(1.0,.2,.7):vec3(.2,.95,.9);
     lit+=hue*streak*nightAmount*.4*(.6+.4*sin(p.z*3.0+waterTime*2.5));
     float shore=smoothstep(2.4,.0,9.0-abs(p.z));
     float foam=shore*smoothstep(.25,.8,sin(p.x*2.3+waterTime*1.4)*sin(abs(p.z)*5.0-waterTime*3.0)+shore*.45);
     lit=mix(lit,vec3(.92,.95,.96)*(1.0-.55*nightAmount),foam*.85);
   }
 }

 // Deterministic, sparse warm windows on vertical glass facades at night.
 if(!waterSurface&&m>2.5&&m<3.5&&nightAmount>.18&&abs(nrm.y)<.34&&p.y>2.0){
   vec2 facade=abs(nrm.x)>.5?vec2(p.z,p.y):vec2(p.x,p.y);
   vec2 windowCell=floor(facade*vec2(.52,.72));
   vec2 windowLocal=fract(facade*vec2(.52,.72));
   float pane=step(.12,windowLocal.x)*step(windowLocal.x,.86)*step(.10,windowLocal.y)*step(windowLocal.y,.88);
   float windowOn=step(.61,grain(windowCell+vec2(19.7,43.1)));
   lit+=vec3(1.0,.62,.31)*pane*windowOn*nightAmount*.27;
 }

 // İç mekân malzemelerinin mevcut sıcak ışık görünümü korunur.
 if(m>7.5){
   float pool=.71+.22*max(0.0,N.y)+.10*max(0.0,-N.y);
   lit=albedo*pool*vec3(1.02,1.0,.94)+vec3(.012,.016,.018);
   if(m>8.5&&N.y>.8){
     vec2 tile=fract(p.xz*1.36);
     float joint=min(min(tile.x,1.0-tile.x),min(tile.y,1.0-tile.y));
     lit*=mix(.71,1.0,smoothstep(.011,.026,joint));
   }
 }

 float haze=1.0-exp(-max(0.0,depth-28.0)*(.0029+.0015*nightAmount+weatherFog*.020));
 vec3 air=mix(mix(vec3(.70,.79,.86),vec3(.10,.15,.28),nightAmount),vec3(.55,.65,.72),weatherFog*.80);
 air=mix(air,vec3(.93,.55,.36),nightAmount*(1.0-nightAmount)*2.4);
 vec3 graded=mix(lit,air,haze);
 vec3 mapped=acesToneMap(graded*1.22);
 mapped=toSRGB(mapped);
 float film=(grain(gl_FragCoord.xy+waterTime*60.0)-.5)*.004;
 mapped=clamp(mapped+film,0.0,1.0);
 gl_FragColor=vec4(mapped,1.0);
}
</script>

<script id="sunVert" type="x-shader/x-vertex">
precision highp float;
attribute vec3 pos;
uniform vec3 shadeCenter,shadeSide,shadeUp,shadeForward;
void main(){
 vec3 q=pos-shadeCenter;
 gl_Position=vec4(dot(q,shadeSide)/80.0,dot(q,shadeUp)/80.0,dot(q,shadeForward)/110.0,1.0);
}
</script>
<script id="sunFrag" type="x-shader/x-fragment">
precision highp float;
void main(){
 float value=floor(clamp(gl_FragCoord.z,0.0,1.0)*65534.0);
 gl_FragColor=vec4(floor(value/256.0)/255.0,mod(value,256.0)/255.0,0.0,1.0);
}
</script>
<script>
"use strict";
const $=id=>document.getElementById(id);
const neonGuideToggle=$("neonGuideToggle"),neonGuidePanel=$("neonGuidePanel");
if(neonGuideToggle&&neonGuidePanel){
  const setGuideOpen=open=>{neonGuidePanel.hidden=!open;neonGuideToggle.setAttribute("aria-expanded",String(open));};
  neonGuideToggle.addEventListener("click",()=>setGuideOpen(neonGuidePanel.hidden));
  $("neonGuideClose").addEventListener("click",()=>setGuideOpen(false));
  // Rehber açıkken Escape oyunu duraklatmasın, J de arkadaki NPC/nesneyle etkileşmesin.
  document.addEventListener("keydown",event=>{
    if(neonGuidePanel.hidden)return;
    if(event.code==="Escape"){
      event.preventDefault();event.stopImmediatePropagation();setGuideOpen(false);return;
    }
    if(event.code==="KeyJ"){
      event.preventDefault();event.stopImmediatePropagation();
    }
  },true);
}
let introClickPending=false, startupErrorText="";
window.__neonEnterCity=null;
$("introEnter").addEventListener("click",()=>{
  if(typeof window.__neonEnterCity==="function") window.__neonEnterCity();
  else{introClickPending=true;$("introStatus").hidden=false;$("introStatus").textContent=startupErrorText||"Şehir hazırlanıyor…";}
});
document.addEventListener("keydown",event=>{
  if(event.code==="Enter"&&!$("intro").hidden){
    event.preventDefault();
    if(typeof window.__neonEnterCity==="function") window.__neonEnterCity();
    else introClickPending=true;
  }
});
window.addEventListener("error",event=>{
  if(!startupErrorText) startupErrorText="Oyun başlatılırken hata oluştu: "+(event.message||"Bilinmeyen JavaScript hatası")+" · Sayfayı yenileyip tekrar dene.";
  const status=$("introStatus");
  if(status){status.hidden=false;status.textContent=startupErrorText;}
});
window.addEventListener("unhandledrejection",event=>{
  startupErrorText="Başlangıç işlemi tamamlanamadı: "+String(event.reason||"Beklenmeyen hata")+" · Sayfayı yenileyip tekrar dene.";
  const status=$("introStatus");
  if(status){status.hidden=false;status.textContent=startupErrorText;}
});
const canvas=$("world"),gl=canvas.getContext("webgl",{antialias:false,powerPreference:"high-performance"});
if(!gl){
  const message="WebGL açılamadı. Chrome veya Edge'de donanım hızlandırmayı açıp tarayıcıyı yeniden başlat.";
  $("info").textContent=message;
  $("introStatus").hidden=false;$("introStatus").textContent=message;
  $("introEnter").disabled=true;$("start").disabled=true;
  throw Error("WebGL unavailable");
}
function shader(type,id){
  const s=gl.createShader(type);
  gl.shaderSource(s,$(id).textContent);gl.compileShader(s);
  if(!gl.getShaderParameter(s,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s));
  return s;
}
const program=gl.createProgram();
gl.attachShader(program,shader(gl.VERTEX_SHADER,"vert"));
gl.attachShader(program,shader(gl.FRAGMENT_SHADER,"frag"));
gl.linkProgram(program);
if(!gl.getProgramParameter(program,gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program));
gl.useProgram(program);gl.enable(gl.DEPTH_TEST);gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);
const attrs=["pos","normal","color","material"].map(k=>gl.getAttribLocation(program,k));
const uni=Object.fromEntries(["eye","right","up","forward","lens","sunDirection","sunColor","skyAmbient","groundAmbient","sunStrength","nightAmount","detailLevel","shadeCenter","shadeSide","shadeUp","shadeForward","shadeTexture","shadePixel","shadeEnabled","waterTime","weatherFog","rainAmount"].map(k=>[k,gl.getUniformLocation(program,k)]));
const fixed=gl.createBuffer(),dynamicBuffer=gl.createBuffer(),city=[],walls=[];
const rgb=(r,g,b)=>[r/255,g/255,b/255];
const asphalt=rgb(69,75,81),concrete=rgb(165,160,148),steel=rgb(50,59,64),glass=rgb(66,104,125);
const paint=rgb(237,227,204),white=rgb(232,235,219),green=rgb(82,122,68),gold=rgb(245,184,63);
const teal=rgb(61,137,143); // Iskeleler ve ortak şehir öğeleri için genel renk
const parkingAccent=rgb(53,214,120); // Otopark tabelası için açıkça tanımlı vurgu rengi
const red=rgb(249,55,50),go=rgb(53,214,120),blue=rgb(62,111,232);
const clamp=(v,a,b)=>Math.max(a,Math.min(v,b));
const dist=(a,b)=>Math.hypot(a.x-b.x,a.z-b.z);
let seed=975432;
function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;}
const sides=[[0,1,2,3],[4,7,6,5],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]];
const normals=[[0,-1,0],[0,1,0],[0,0,-1],[1,0,0],[0,0,1],[-1,0,0]];

const citySectors=new Map(),citySectorSize=36;
let sectorView=null,cityGlobalCount=0,cityVertexCount=0;
function citySector(a,b,c,d){
  const x0=Math.min(a[0],b[0],c[0],d[0]),x1=Math.max(a[0],b[0],c[0],d[0]);
  const z0=Math.min(a[2],b[2],c[2],d[2]),z1=Math.max(a[2],b[2],c[2],d[2]);
  if(x1-x0>citySectorSize||z1-z0>citySectorSize) return null;
  const ix=Math.floor((x0+x1)/(2*citySectorSize));
  const iz=Math.floor((z0+z1)/(2*citySectorSize)),key=ix+","+iz;
  if(!citySectors.has(key)){
    citySectors.set(key,{vertices:[],lo:[Infinity,Infinity,Infinity],hi:[-Infinity,-Infinity,-Infinity]});
  }
  const sector=citySectors.get(key);
  const y0=Math.min(a[1],b[1],c[1],d[1]),y1=Math.max(a[1],b[1],c[1],d[1]);
  sector.lo[0]=Math.min(sector.lo[0],x0);sector.hi[0]=Math.max(sector.hi[0],x1);
  sector.lo[1]=Math.min(sector.lo[1],y0);sector.hi[1]=Math.max(sector.hi[1],y1);
  sector.lo[2]=Math.min(sector.lo[2],z0);sector.hi[2]=Math.max(sector.hi[2],z1);
  return sector;
}
function uploadCitySectors(){
  let size=city.length;
  for(const region of citySectors.values()) size+=region.vertices.length;
  const data=new Float32Array(size);
  data.set(city,0);
  let offset=city.length;
  cityGlobalCount=offset/10;cityVertexCount=size/10;
  city.length=0;
  for(const region of citySectors.values()){
    const [x,y,z]=region.lo.map((v,i)=>(v+region.hi[i])/2);
    region.x=x;region.y=y;region.z=z;
    region.radius=.5*Math.hypot(region.hi[0]-region.lo[0],region.hi[1]-region.lo[1],region.hi[2]-region.lo[2]);
    region.start=offset/10;region.count=region.vertices.length/10;
    data.set(region.vertices,offset);
    offset+=region.vertices.length;
    region.vertices=null;
  }
  gl.bindBuffer(gl.ARRAY_BUFFER,fixed);
  gl.bufferData(gl.ARRAY_BUFFER,data,gl.STATIC_DRAW);
}
function recordSectorView(x,y,z,yaw,pitch,zoom){
  const sy=Math.sin(yaw),cy=Math.cos(yaw),sp=Math.sin(pitch),cp=Math.cos(pitch);
  const lensX=zoom*canvas.height/Math.max(1,canvas.width);
  sectorView={x,y,z,sy,cy,sp,cp,horizontal:1/lensX,vertical:1/zoom,
    hMargin:Math.hypot(1,1/lensX),vMargin:Math.hypot(1,1/zoom)};
}
function sectorVisible(region){
  if(!sectorView) return true;
  const c=sectorView,r=region.radius;
  const dx=region.x-c.x,dz=region.z-c.z,dy=region.y-c.y;
  const reach=player.plane||ending?355:285;
  if(dx*dx+dy*dy+dz*dz>(reach+r)*(reach+r)) return false;
  const groundDepth=dx*c.sy+dz*c.cy;
  const depth=groundDepth*c.cp+dy*c.sp;
  if(depth<-r) return false;
  const across=dx*c.cy-dz*c.sy,height=dy*c.cp-groundDepth*c.sp;
  return Math.abs(across)<=depth*c.horizontal+r*c.hMargin&&
         Math.abs(height)<=depth*c.vertical+r*c.vMargin;
}
function drawStaticCity(){
  gl.bindBuffer(gl.ARRAY_BUFFER,fixed);
  attrs.forEach((id,i)=>{
    gl.enableVertexAttribArray(id);gl.vertexAttribPointer(id,i===3?1:3,gl.FLOAT,false,40,i*12);
  });
  gl.drawArrays(gl.TRIANGLES,0,cityGlobalCount);
  for(const region of citySectors.values()){
    if(sectorVisible(region)) gl.drawArrays(gl.TRIANGLES,region.start,region.count);
  }
}
function drawStaticShadows(center,side,up,forward){
  gl.drawArrays(gl.TRIANGLES,0,cityGlobalCount);
  for(const region of citySectors.values()){
    const dx=region.x-center[0],dy=region.y-center[1],dz=region.z-center[2],r=region.radius;
    const h=dx*side[0]+dy*side[1]+dz*side[2];
    const v=dx*up[0]+dy*up[1]+dz*up[2];
    const depth=dx*forward[0]+dy*forward[1]+dz*forward[2];
    if(Math.abs(h)<=80+r&&Math.abs(v)<=80+r&&Math.abs(depth)<=110+r)
      gl.drawArrays(gl.TRIANGLES,region.start,region.count);
  }
}

function quad(dst,a,b,c,d,n,color,m){
  if(dst===city){const region=citySector(a,b,c,d);if(region) dst=region.vertices;}
  for(const p of [a,b,c,a,c,d]) dst.push(...p,...n,...color,m);
}
const staticSolids=[],solidCells=new Map(),solidCellSize=18,solidPadding=2.0;
function solidKey(x,z){return x+","+z;}
function registerStaticSolid(x,y,z,w,h,d,a){
  // Floors/paint are not blockers. Raised, ground-level scene objects are.
  if(y>.72||h<.40||w<.075||d<.075||Math.max(w,d)>58) return;
  const s=Math.sin(a),c=Math.cos(a),ex=(Math.abs(c)*w+Math.abs(s)*d)/2,
    ez=(Math.abs(s)*w+Math.abs(c)*d)/2;
  const item={x,y,z,w,d,h,s,c};staticSolids.push(item);
  const ax=Math.floor((x-ex-solidPadding)/solidCellSize),bx=Math.floor((x+ex+solidPadding)/solidCellSize);
  const az=Math.floor((z-ez-solidPadding)/solidCellSize),bz=Math.floor((z+ez+solidPadding)/solidCellSize);
  for(let ix=ax;ix<=bx;ix++) for(let iz=az;iz<=bz;iz++){
    const key=solidKey(ix,iz);if(!solidCells.has(key))solidCells.set(key,[]);solidCells.get(key).push(item);
  }
}
function nearbySolids(x,z){
  const ix=Math.floor(x/solidCellSize),iz=Math.floor(z/solidCellSize),out=[];
  for(let dx=-1;dx<=1;dx++) for(let dz=-1;dz<=1;dz++){
    const list=solidCells.get(solidKey(ix+dx,iz+dz));if(list) out.push(...list);
  }
  return out;
}
function solidOverlaps(x,z,r,b){
  const dx=x-b.x,dz=z-b.z,lx=dx*b.c-dz*b.s,lz=dx*b.s+dz*b.c;
  const cx=clamp(lx,-b.w/2,b.w/2),cz=clamp(lz,-b.d/2,b.d/2);
  return Math.hypot(lx-cx,lz-cz)<r;
}
function box(dst,x,y,z,w,h,d,color,m=0,a=0){
  if(dst===city) registerStaticSolid(x,y,z,w,h,d,a);
  const s=Math.sin(a),c=Math.cos(a),v=[];
  for(const level of [0,h]) for(const [u,q] of [[-w/2,-d/2],[w/2,-d/2],[w/2,d/2],[-w/2,d/2]])
    v.push([x+u*c+q*s,y+level,z-u*s+q*c]);
  sides.forEach((f,i)=>{
    const [nx,ny,nz]=normals[i];
    quad(dst,v[f[0]],v[f[1]],v[f[2]],v[f[3]],[nx*c+nz*s,ny,nz*c-nx*s],color,m);
  });
}
function plane(dst,x,z,w,d,y,c,m=0){
  quad(dst,[x-w/2,y,z-d/2],[x-w/2,y,z+d/2],[x+w/2,y,z+d/2],[x+w/2,y,z-d/2],[0,1,0],c,m);
}
// UV-coded translucent overlays use dedicated fragment materials (9.75/9.85).
// They stay in the existing WebGL 1 renderer; no external engine or model fetch is needed.
function softEffectQuad(dst,points,material,strength){
  const uv=[[0,0],[0,1],[1,1],[1,0]],order=[0,1,2,0,2,3];
  for(const i of order){
    const p=points[i],t=uv[i];
    dst.push(p[0],p[1],p[2],0,1,0,t[0],t[1],strength,material);
  }
}
function contactShadow(dst,x,z,w,d,y=.022,strength=.34){
  softEffectQuad(dst,[[x-w/2,y,z-d/2],[x-w/2,y,z+d/2],[x+w/2,y,z+d/2],[x+w/2,y,z-d/2]],9.75,strength);
}
function headlightBeam(dst,car,y){
  const sn=Math.sin(car.a||0),cs=Math.cos(car.a||0),sideX=cs,sideZ=-sn;
  const nearX=car.x+sn*1.75,nearZ=car.z+cs*1.75;
  const farX=car.x+sn*13.5,farZ=car.z+cs*13.5;
  const nearW=.52,farW=3.15;
  softEffectQuad(dst,[
    [nearX-sideX*nearW,y,nearZ-sideZ*nearW],
    [farX-sideX*farW,y,farZ-sideZ*farW],
    [farX+sideX*farW,y,farZ+sideZ*farW],
    [nearX+sideX*nearW,y,nearZ+sideZ*nearW]
  ],9.85,.24);
}

const wallCells=new Map(),wallCellSize=18,wallCellMargin=3.25,emptyWallCell=[];
function wallKey(x,z){return x+","+z;}
function wall(x,z,w,d,h,color){
  const entry={x,z,w,d};
  walls.push(entry);
  const ax=Math.floor((x-w/2-wallCellMargin)/wallCellSize);
  const bx=Math.floor((x+w/2+wallCellMargin)/wallCellSize);
  const az=Math.floor((z-d/2-wallCellMargin)/wallCellSize);
  const bz=Math.floor((z+d/2+wallCellMargin)/wallCellSize);
  for(let i=ax;i<=bx;i++) for(let j=az;j<=bz;j++){
    const key=wallKey(i,j);
    if(!wallCells.has(key)) wallCells.set(key,[]);
    wallCells.get(key).push(entry);
  }
  box(city,x,0,z,w,h,d,color,2);
}
function nearbyWalls(x,z,r){
  if(r>wallCellMargin) return walls;
  const key=wallKey(Math.floor(x/wallCellSize),Math.floor(z/wallCellSize));
  return wallCells.get(key)||emptyWallCell;
}
const xs=[-414,-387,-360,-333,-306,-279,-252,-225,-198,-171,-144,-115,-81,-54,-27,0,27,54,81,108,135,162,189,216,243],zs=[-324,-297,-270,-243,-216,-189,-162,-135,-108,-81,-54,-27,-13,13,27,54,81,108,135,162,189,216,243,270,297,324];
const widthsX=[14,12,13,15,11,13,14,10,13,10,13,11,12,13,8,16,14,8,12,13,12,14,13,12,14].map(v=>v+5),widthsZ=[13,12,14,13,11,13,11,12,13,10,15,9,9,9,10,15,10,13,12,11,13,11,14,12,13,14].map(v=>v+5);
const bridges=[...xs],signals=[],interiors=[];
const home={x:3,z:-27},depot={x:0,z:-81};
const park={x:15,z:39}, airport={x:283,z:27}, hangar={x:293,z:55.5};
const runway={x:311,z:61}, airportControl={x:319,z:48};
const extraction=[{x:311,z:64,y:6},{x:311,z:89,y:11},{x:311,z:114,y:16}];
const gym={x:-293,z:220.9,label:"Kuzey Spor Merkezi"};
const gymStations=[
  {x:-298.3,z:229.6,name:"Koşu bandı"},
  {x:-288.1,z:229.5,name:"Ağırlık istasyonu"},
  {x:-288.1,z:234.3,name:"Kum torbası"}
];
const electionSquare={x:-293,z:202,label:"Kuzey Meydanı"};
const missionDepotSpecs=[
  {id:"charger",label:"Mor Girişli Depo",lotX:-98,lotZ:-94.5},
  {id:"guarded",label:"İkinci Depo",lotX:-98,lotZ:-148.5}
];
const openSites=[[-40.5,-40.5],[40.5,40.5],[-67.5,67.5],...missionDepotSpecs.map(p=>[p.lotX,p.lotZ])];
// Araç trafiğine kapalı, taş döşeli yaya/sanat sokakları.
const pedestrianZones=[
  {x:-54,z:-54,w:18,d:13,label:"Sanat Sokağı"},
  {x:27,z:108,w:18,d:13,label:"Kafe Sokağı"},
  {x:-144,z:27,w:16,d:12,label:"Çarşı Yaya Yolu"}
];
function inPedestrianZone(x,z,pad=0){return pedestrianZones.some(q=>Math.abs(x-q.x)<q.w/2+pad&&Math.abs(z-q.z)<q.d/2+pad);}

function junction(x,z,wx,wz){
  if(wx<10||wz<10) return;
  const light={x,z,wx,wz,offset:Math.floor(rand()*14)};
  signals.push(light);
  for(const sign of [-1,1]){
    const px=x+sign*(wx/2+.9),pz=z+sign*(wz/2+.7);
    box(city,px,0,pz,.17,3.9,.17,steel);
    box(city,px,3.26,pz,.62,1.22,.52,rgb(28,34,39),2);
    box(city,px,3.95,pz,.82,.12,.72,steel,2);
    box(city,px,2.58,pz,.76,.10,.70,steel,2);
  }
}
const buildingFloors=[];
let skyTower=null;


function furnish(room){
  const x=Number(room.x),z=Number(room.z),w=Number(room.w),d=Number(room.d);
  const floorHeight=Number.isFinite(room.floorHeight)?room.floorHeight:3.1;
  const levels=Number.isFinite(room.levels)?Math.max(1,room.levels):1;
  if(![x,z,w,d].every(Number.isFinite)||w<4.2||d<4.2) return;
  const wood=rgb(121,88,66),cloth=room.tower?rgb(52,98,118):rgb(77,113,94);
  for(let floor=0;floor<levels;floor++){
    const y=floor*floorHeight+(floor===0?.185:0);
    const left=x-w/2+.68,right=x+w/2-.65,back=z+d/2-.66;
    const nearZ=z+d*.09;
    const bench=Math.min(2.4,d*.28);
    box(city,left,y+.30,nearZ,.69,.19,bench,cloth);
    box(city,left-.28,y+.42,nearZ,.18,.58,bench,cloth);
    box(city,left+.48,y+.11,nearZ+.15,.43,.28,.75,wood);
    box(city,right,y,back,.54,1.48,.82,steel);
    box(city,right-.07,y+.72,back-.013,.64,.045,.83,paint);
    box(city,left+.26,y,back,.87,.77,.57,wood);
    box(city,left+.26,y+.74,back,.97,.09,.68,wood);
    box(city,left+.29,y+.84,back,.55,.31,.11,glass,3);
    plane(city,left+.60,nearZ,1.25,Math.min(2.4,d*.34),y+.008,rgb(141,113,82),1);
    // Additional perimeter furniture: bookcase, indoor plant, wall art and ceiling light.
    box(city,left+.22,y+.72,z-d*.20,.34,1.30,1.10,wood,2);
    for(let shelf=0;shelf<3;shelf++) box(city,left+.22,y+.34+shelf*.35,z-d*.20,.38,.045,1.02,paint,2);
    box(city,right-.78,y+.20,z+d*.22,.42,.40,.42,rgb(91,112,76),1);
    box(city,right-.78,y+.48,z+d*.22,.28,.52,.28,green,1);
    box(city,x,y+floorHeight-.28,z,.52,.10,.52,steel,2);
    box(city,x,y+floorHeight-.19,z,.26,.12,.26,gold,5);
    box(city,x,y+1.68,z-d/2+.28,1.35,.82,.08,room.tower?glass:rgb(141,111,81),3);
    if(room.tower){
      box(city,left,y+.06,z-d*.28,.39,1.02,.40,rgb(83,130,83),1);
      box(city,right,y+.73,z-d*.28,.49,.08,.85,wood);
    }
  }
}
function buildMaintenanceHangar(){
  const x=hangar.x,z=59,w=16,d=13,door=6.6,h=6.4,panels=(w-door)/2;
  const shell=rgb(131,148,156),beams=rgb(64,84,95),stripe=rgb(228,175,55);
  const south=z-d/2,north=z+d/2;
  wall(x-w/2,z,.36,d,h,shell);
  wall(x+w/2,z,.36,d,h,shell);
  wall(x,north,w,.36,h,shell);
  for(const sign of [-1,1]){
    wall(x+sign*(door+panels)/2,south,panels,.36,h,shell);
    box(city,x+sign*(door/2+.14),.11,south-.22,.25,4.25,.19,stripe,5);
  }
  box(city,x,4.24,south,door,h-4.24,.39,shell,2);
  box(city,x,h,z,w+.58,.36,d+.44,beams);
  box(city,x,0,z,w-.29,.16,d-.27,rgb(145,151,153),1);
  plane(city,x,south+2.35,3.25,4.65,.169,rgb(106,117,119),1);
  for(const side of [-1,1]){
    for(let z0=south+.65;z0<north-.8;z0+=.76){
      plane(city,x+side*2.06,z0,.28,.52,.171,stripe);
    }
    box(city,x+side*6.51,.17,z+4.4,1.12,1.86,1.42,beams);
    box(city,x+side*5.73,.17,z+2.57,2.58,.85,.83,rgb(148,81,59));
    box(city,x+side*5.73,1.04,z+2.57,2.75,.095,.97,paint);
    box(city,x+side*5.92,.16,z-3.1,.68,.79,.68,rgb(155,101,62),1);
    box(city,x+side*5.13,.16,z-2.83,.67,.47,.67,rgb(145,152,105),1);
  }
  for(const row of [-4.7,-1.5,1.8,4.5]){
    box(city,x,5.50,z+row,w-.27,.22,.24,beams);
    box(city,x-3.57,5.36,z+row,1.4,.092,.23,paint,5);
    box(city,x+3.57,5.36,z+row,1.4,.092,.23,paint,5);
  }
  box(city,x,.30,z+1.79,.57,.30,2.80,shell);
  box(city,x,1.00,z+1.79,1.06,.52,3.95,paint);
  box(city,x,1.47,z+2.12,.93,.32,1.21,glass,3);
  box(city,x,1.22,z+1.86,6.50,.12,1.24,shell);
  box(city,x,1.32,z+3.53,.15,.89,.72,rgb(63,117,159));
  box(city,x-3.96,.17,z+1.98,.67,.64,1.27,stripe);
  box(city,x-3.95,.79,z+1.98,.91,.11,1.39,beams);
  buildingFloors.push({x,z,w,d,door:south,levels:1,floorHeight:3.1,topY:0,hangar:true,stairs:[]});
}
function fillInteriors(){
  for(const room of buildingFloors){
    if(room.tower||interiors.includes(room)||room.w<4.2||room.d<4.2) continue;
    const count=room.hangar?3:room.levels>2?2:1;
    for(let i=0;i<count;i++){
      const a=npc(room.x-room.w*.26+i*.91,room.z+(i%2?-.22:.23)*room.d,"civilian",i);
      a.floorY=room.hangar?0:Math.min(i,room.levels-1)*room.floorHeight;
      a.stationary=true;a.room=room;
      people.push(a);
    }
  }
}

function building(x,z,w,d,h,color,isOpen){
  const tower=x===42&&z===68.75;
  const floorHeight=3.1;
  const levels=tower?9:isOpen?1:Math.max(1,Math.min(6,Math.floor(h/floorHeight)));
  const height=levels*floorHeight;
  const doorW=Math.min(3.35,w-.85);
  const part=(w-doorW)/2;
  const facade=tower?rgb(79,105,126):color;
  const rail=tower?gold:rgb(191,144,252);
  const floorColor=rgb(130,126,115);
  const xLeft=x-w/2+.24,xRight=x+w/2-.24;
  const zFront=z-d/2+.21,zBack=z+d/2-.21;
  const stairWidth=Math.min(1.74,w*.26);
  const leftLane=x+w*.06;
  const rightLane=leftLane+stairWidth+.15;
  const stairLength=Math.min(5.7,d-2.75);
  const zLow=z-stairLength/2,zHigh=z+stairLength/2;
  const shaftLeft=leftLane-stairWidth/2,shaftRight=rightLane+stairWidth/2;
  const room={
    x,z,w,d,door:z-d/2,levels,floorHeight,tower,label:tower?"Gökdelen Ofisi":(w>8&&d>8?"Mahalle İşletmesi":"Mahalle Dairesi"),topY:(levels-1)*floorHeight,
    topPoint:{x:x-w*.26,z,y:(levels-1)*floorHeight},stairs:[],
    shaftLeft,shaftRight,zLow,zHigh
  };

  wall(x-w/2,z,.36,d,height,facade);
  wall(x+w/2,z,.36,d,height,facade);
  wall(x,z+d/2,w,.36,height,facade);
  wall(x-(doorW+part)/2,z-d/2,part,.36,height,facade);
  wall(x+(doorW+part)/2,z-d/2,part,.36,height,facade);
  box(city,x,2.48,room.door,doorW,height-2.48,.37,facade,2);
  box(city,x,height,z,w+.38,.35,d+.38,tower?rail:concrete,1);
  box(city,x,2.46,room.door-.29,doorW,.11,.37,rail,5);
  for(const side of [-1,1]){
    box(city,x+side*doorW/2,.14,room.door-.24,.13,2.32,.16,rail,5);
  }

  function floorPart(left,right,front,back,y){
    if(right-left<.06||back-front<.06) return;
    box(city,(left+right)/2,y-.13,(front+back)/2,right-left,.13,back-front,floorColor,1);
  }
  floorPart(xLeft,xRight,zFront,zBack,.182);
  for(let level=1;level<levels;level++){
    const y=level*floorHeight;
    floorPart(xLeft,shaftLeft,zFront,zBack,y);
    floorPart(shaftRight,xRight,zFront,zBack,y);
    floorPart(shaftLeft,shaftRight,zFront,zLow,y);
    floorPart(shaftLeft,shaftRight,zHigh,zBack,y);
    box(city,(shaftLeft+shaftRight)/2,y+.014,zLow-.105,shaftRight-shaftLeft,.035,.20,rail,5);
    box(city,(shaftLeft+shaftRight)/2,y+.014,zHigh+.105,shaftRight-shaftLeft,.035,.20,rail,5);
  }
  for(let level=0;level<levels-1;level++){
    const lane=level%2?rightLane:leftLane,direction=level%2?-1:1;
    const start=direction>0?zLow:zHigh,end=direction>0?zHigh:zLow;
    room.stairs.push({lane,width:stairWidth,start,end,index:level});
    const steps=13;
    for(let s=0;s<steps;s++){
      const stride=stairLength/steps;
      const stepZ=start+direction*(s+.5)*stride;
      const stepY=level*floorHeight+(s+.5)*floorHeight/steps;
      box(city,lane,stepY-.11,stepZ,stairWidth,.11,stride+.016,floorColor,1);
      if(s===0||s===steps-1){
        box(city,lane,stepY+.006,stepZ,stairWidth,.019,.11,rail,5);
      }
    }
  }
  for(let level=0;level<levels;level++){
    const y=level*floorHeight+1.12;
    const tint=tower?rgb(105,170,200):glass;
    for(let i=-w/2+1.2;i<w/2-.7;i+=2.75){
      const window=Math.min(1.28,w/4);
      if(level>0||Math.abs(i)>doorW/2+.55){
        box(city,x+i,y,room.door-.185,window,1.28,.06,tint,3);
      }
      box(city,x+i,y,z+d/2+.185,window,1.28,.06,tint,3);
    }
    for(let i=-d/2+1.05;i<d/2-.7;i+=2.95){
      box(city,x-w/2-.185,y,z+i,.06,1.28,1.21,tint,3);
      box(city,x+w/2+.185,y,z+i,.06,1.28,1.21,tint,3);
    }
    box(city,x,level*floorHeight+2.88,z,.63,.06,.41,tower?rail:paint,5);
  }
  furnish(room);
  if(tower){
    box(city,x,height+.35,z,1.2,.75,1.2,steel);
    box(city,x,height+1.1,z,.16,4.3,.16,steel);
    box(city,x,height+5.4,z,.35,.22,.35,red,5);
    skyTower=room;
  }
  buildingFloors.push(room);
  if(isOpen===true) interiors.push(room);
  return room;
}
function makePark(x,z,w,d){
  box(city,x,.17,z,w-.5,.05,d-.5,green,1);
  plane(city,x,z,w-.7,1.6,.23,concrete,1);
  plane(city,x,z,1.45,d-.5,.232,concrete,1);
  for(const side of [-1,1]){
    for(const end of [-1,1]){
      const px=x+side*w*.34,pz=z+end*d*.33;
      box(city,px,.21,pz,.25,2.1,.25,rgb(100,76,49));
      box(city,px,2.14,pz,2.1,1.48,2.06,green,1,.51);
      box(city,px,3.32,pz,1.38,.83,1.43,rgb(95,140,64),1,.32);
    }
    box(city,x+side*w*.27,.57,z+1.8,1.6,.17,.65,rgb(135,87,55));
    box(city,x+side*w*.27,.68,z+2.08,1.6,.40,.11,rgb(135,87,55));
  }
  box(city,x,.22,z-3.05,3.6,.23,2.35,concrete);
  plane(city,x,z-3.05,3.25,2.05,.46,rgb(83,155,184),3);
  box(city,x,.45,z-3.05,.29,.39,.29,concrete);
}
function makeAirport(){
  // Havalimanı doğu ucunda; terminal, hangar ve pist aynı koordinat ofsetini kullanır.
  const dx=165;
  plane(city,133+dx,54,69,89,-.02,rgb(105,127,87),1);
  plane(city,122+dx,27,47,9,.015,asphalt,1);
  plane(city,135+dx,45,23,23,.018,concrete,1);
  plane(city,runway.x,runway.z,13,72,.029,asphalt,1);
  for(let z=29;z<93;z+=5){
    plane(city,runway.x,z,.21,2.6,.042,paint);
    for(const side of [-1,1]){
      box(city,runway.x+side*6.1,.037,z,.18,.13,.23,go,5);
    }
  }
  for(let i=-5;i<=5;i+=1.2) plane(city,runway.x+i,27,.47,2.5,.044,paint);
  building(118+dx,47,7,8,4.1,rgb(173,159,139),false);
  box(city,118+dx,4.1,47,7.6,.36,8.6,steel);
  buildMaintenanceHangar();
  building(116+dx,36,3,4,4.2,rgb(166,156,142),false);
  box(city,116+dx,4.18,36,4.6,2.2,4.8,glass,3);
  box(city,116+dx,6.39,36,4.92,.24,5.1,steel);
  // Terminal apronunda park hâlinde yolcu uçağı.
  const aircraftX=128+dx,aircraftZ=34;
  box(city,aircraftX,.96,aircraftZ,1.38,1.08,12.4,white,3);
  box(city,aircraftX,.57,aircraftZ,15.2,.24,2.72,white,3);
  box(city,aircraftX,1.43,aircraftZ-5.2,4.2,.18,1.72,white,3);
  box(city,aircraftX,.83,aircraftZ+5.1,5.0,.22,1.35,white,3);
  for(const side of [-1,1]){
    box(city,aircraftX+side*3.05,.54,aircraftZ+.35,1.12,.60,1.72,steel,2);
    for(let i=0;i<4;i++) box(city,aircraftX+side*.49,.99,aircraftZ-3.4+i*1.55,.055,.22,.36,glass,3);
  }
  // Havalimanı hava trafik kontrol kulesi
  const tx=airportControl.x,tz=airportControl.z;
  box(city,tx,.20,tz,5.2,.35,5.2,concrete,2);
  box(city,tx,4.35,tz,2.45,8.1,2.45,concrete,2);
  box(city,tx,8.75,tz,5.25,1.25,5.25,glass,3);
  box(city,tx,9.46,tz,5.65,.22,5.65,steel,2);
  box(city,tx,10.18,tz,3.5,.18,3.5,concrete,2);
  for(const side of [-1,1]) box(city,tx+side*2.52,8.76,tz,.08,1.22,5.0,paint,5);
}


const yard={x:-238.5,z:-175.5,west:-247.3,east:-229.7,south:-184.2,north:-166.8};
function venue(kind,label,column,row){
  const i=xs.indexOf(column),j=zs.indexOf(row);
  const left=column+widthsX[i]/2,right=xs[i+1]-widthsX[i+1]/2;
  const front=row+widthsZ[j]/2+1,back=zs[j+1]-widthsZ[j+1]/2-1;
  const x=(left+right)/2;
  return {kind,label,x,z:front-1.1,front,back,w:right-left-1.8,column,row};
}
const garage={kind:"garage",x:14,z:-74.1,front:-73,back:-63,w:12,label:"Boğaz Garajı"};
const workshop=venue("workshop","Boğaz Oto Servisi",27,-81);
const armory=venue("shop","Mühimmat Dükkânı",54,27);
const stoneTower={x:-40,z:88,label:"Tarihi Seyir Kulesi"};
const quayTower={x:-128,z:15,label:"Kıyı Fener Kulesi"};
const market=venue("market","Mahalle Marketi",27,-54);
const mall={kind:"mall",label:"Neon Mega AVM",x:-319.5,z:-148.5,front:-161.0,back:-136.0,w:24.5,column:-333,row:-162};
const ferryDocks=[{x:-239,z:12,label:"Kuzey Vapur İskelesi"},{x:-239,z:-12,label:"Güney Vapur İskelesi"}];
const workBoard={x:22,z:30,label:"Yan görev panosu"};

const transitStops=[],railLines=[];
const districts=["Batı Surları","Batı","Parklar","Merkez","Kanal","Doğu"];
function spreadIndices(values,count){
  return Array.from({length:count},(_,i)=>Math.round(i*(values.length-1)/(count-1)));
}
function clearStop(x,z,wx,wz){
  const lane=Math.abs(wz)/2,corner=wx/2+2.5;
  for(const side of (wz<0?[-1,1]:[1,-1])){
    for(const dir of [1,-1]) for(const past of [0,.8,1.9,3.1]){
      const a=x+dir*(corner+past),b=z+side*(lane+.71);
      if(clear(a,b,.33)&&clear(a-.9,b,.20)&&clear(a+.9,b,.20))
        return [a,b,side];
    }
  }
  return null;
}
function buildTransitNetwork(){
  const lineRows=zs.map((z,i)=>({z,i}))
    .filter(({z,i})=>Math.abs(z)>=26&&widthsZ[i]>=10);
  const trainColumns=spreadIndices(xs,6);
  for(const [line,rowIndex] of spreadIndices(lineRows,6).entries()){
    const {z,i}=lineRows[rowIndex];
    const trackZ=z-widthsZ[i]*.32;
    const start=xs[0]-12,end=xs.at(-1)+12;
    railLines.push({start,end,z:trackZ,line});
    for(const side of [-1,1]){
      box(city,(start+end)/2,.026,trackZ+side*.57,end-start,.033,.065,steel);
    }
    for(let at=start;at<end;at+=3.2){
      plane(city,at,trackZ,.16,1.50,.028,rgb(122,121,111));
    }
    for(const [column,xi] of trainColumns.entries()){
      const x=xs[xi],wx=widthsX[xi];
      const spot=clearStop(x,z,wx,widthsZ[i]);
      if(!spot) continue;
      const latitude=z<0?"Güney ":"Kuzey ";
      transitStops.push({x:spot[0],z:spot[1],kind:"train",line:line+1,curb:spot[2],
        label:latitude+districts[column]+" · T"+(line+1)});
    }
  }
  const railSouth=railLines[0].z,railNorth=railLines.at(-1).z;
  for(const street of [bridges[0],bridges.at(-1)]){
    const trackX=street-widthsX[xs.indexOf(street)]*.28;
    for(const side of [-1,1]){
      box(city,trackX+side*.57,.028,(railSouth+railNorth)/2,.065,.035,railNorth-railSouth,steel);
    }
    for(let at=railSouth;at<railNorth;at+=3.2){
      plane(city,trackX,at,1.50,.16,.036,rgb(122,121,111));
    }
  }
  const busRows=spreadIndices(zs,8),busColumns=spreadIndices(xs,7);
  for(const [row,zi] of busRows.entries()){
    for(const [column,xi] of busColumns.entries()){
      if((row+column)%2!==0&&column!==0&&column!==busColumns.length-1) continue;
      const x=xs[xi],z=zs[zi],wx=widthsX[xi],wz=widthsZ[zi];
      const spot=clearStop(x,z,wx,-wz);
      if(!spot) continue;
      transitStops.push({x:spot[0],z:spot[1],kind:"bus",line:row+1,curb:spot[2],
        label:"Otobüs "+(row+1)+"-"+(column+1)+" · "+(z<0?"Güney ":"Kuzey ")+
              districts[Math.round(column*(districts.length-1)/(busColumns.length-1))]});
    }
  }
  for(const s of transitStops) buildTransitStop(s);
}
function buildTransitStop(s){
  const train=s.kind==="train";
  const tint=train?rgb(63,155,196):rgb(83,156,105);
  const w=train?2.05:1.78,d=.62,z=s.z+(s.curb||1)*.33;
  plane(city,s.x,s.z,w+.75,1.15,.048,tint,5);
  box(city,s.x,.025,z,w,.12,d,concrete,1);
  for(const side of [-1,1]){
    box(city,s.x+side*(w/2-.18),.14,z+.27,.124,2.12,.13,steel);
  }
  box(city,s.x,2.20,z,w+.2,.14,d+.30,tint);
  box(city,s.x,2.18,z-d/2-.16,w*.67,.16,.08,tint,5);
  box(city,s.x,.52,z+.20,w*.62,.14,.38,woodColor());
}
function buildArsenalWayfinding(){
  const amber=rgb(238,148,73),dark=rgb(69,51,44);
  for(const side of [-1,1]){
    const x=yard.x+side*4.15,z=yard.south-.35;
    box(city,x,0,z,.34,4.35,.37,dark);
    box(city,x,4.2,z,.55,.22,.54,amber,5);
  }
  box(city,yard.x,3.45,yard.south-.28,5.4,.73,.22,dark,2);
  box(city,yard.x,3.43,yard.south-.407,4.8,.11,.095,amber,5);
  for(let i=0;i<4;i++){
    plane(city,yard.x,yard.south-.75-i*.57,4.25,.21,.067,amber,5);
  }
}

const bossSites=[
  {x:-252,z:-108,title:"Kobalt",style:"fast",hp:360},
  {x:-171,z:108,title:"Ardıç",style:"shield",hp:430},
  {x:81,z:162,title:"Fener",style:"pulse",hp:395},
  {x:-81,z:-189,title:"Mıknatıs",style:"heavy",hp:520}
];
const depotGate={x:yard.x,z:yard.south-1.5,label:"Askeri Üs Girişi"};
function buildFrontier(){
  const fence=rgb(109,123,110),sand=rgb(184,163,105),roof=rgb(59,75,69);
  const w=yard.east-yard.west,d=yard.north-yard.south;
  plane(city,yard.x,yard.z,w,d,.061,sand,1);
  for(const x of [yard.west,yard.east]) wall(x,yard.z,.34,d,1.65,fence);
  wall(yard.x,yard.north,w,.34,1.65,fence);
  for(const side of [-1,1]){
    const part=(w-6.4)/2;
    wall(yard.x+side*(3.2+part/2),yard.south,part,.34,1.65,fence);
    box(city,yard.x+side*3.24,0,yard.south,.43,2.65,.47,roof);
    box(city,yard.x+side*3.24,2.55,yard.south,.41,.14,.23,red,5);
  }
  box(city,yard.x,2.55,yard.south,6.4,.26,.45,roof);
  box(city,yard.x+5.6,0,yard.z-1.1,3.3,2.6,4.7,fence,2);
  box(city,yard.x+5.6,2.62,yard.z-1.1,3.75,.22,5.2,roof);
  for(let z=yard.south+2;z<yard.north-2;z+=1.1){
    plane(city,yard.x-2.25,z,.21,.54,.069,paint);
    plane(city,yard.x+2.25,z,.21,.54,.069,paint);
  }
  buildTransitNetwork();
  buildArsenalWayfinding();
  for(const [spot,color] of [[garage,go],[market,gold],[workBoard,blue]]){
    plane(city,spot.x,spot.z,2.7,2.7,.053,color,5);
    box(city,spot.x+.9,.04,spot.z+1.0,.12,2.05,.12,steel);
    box(city,spot.x+.9,1.88,spot.z+1.0,.82,.34,.18,color,5);
  }
}
function woodColor(){return rgb(99,76,54);}

function buildCityWalls(){
  const brick=rgb(142,138,129),cap=rgb(171,167,156);
  const {west,east,south,north}=cityBounds;
  const runs=[
    [west,south,east,south],[west,south,west,north],
    [west,north,east,north],
    // Sahile çıkan doğu kapısı açık kalır; duvar kıyı koridorunun altında ve üstünde sürer.
    [east,south,east,coastAccess.south-1],
    [east,coastAccess.north+1,east,north]
  ];
  for(const [ax,az,bx,bz] of runs){
    const horizontal=az===bz;
    const length=Math.hypot(bx-ax,bz-az),x=(ax+bx)/2,z=(az+bz)/2;
    wall(x,z,horizontal?length+1:.92,horizontal?.92:length+1,5.15,brick);
    box(city,x,5.15,z,horizontal?length+1.1:1.24,.19,
        horizontal?1.24:length+1.1,cap);
    for(let s=2.1;s<length;s+=3.4){
      const px=ax+(bx-ax)*s/length,pz=az+(bz-az)*s/length;
      box(city,px,5.31,pz,horizontal?1.48:1.00,.67,horizontal?1.00:1.48,brick,2);
    }
    for(let s=16;s<length-8;s+=30){
      const px=ax+(bx-ax)*s/length,pz=az+(bz-az)*s/length;
      wall(px,pz,2.5,2.5,6.15,brick);
      box(city,px,6.15,pz,2.83,.29,2.83,cap);
    }
  }
}




const cityBounds={west:-436,east:390,south:-343,north:343};
// Doğu sınırındaki yeni sahil koridoru: şehir duvarında kontrollü bir kıyı açıklığı bırakılır.
const coastAccess={beachStart:244,south:145,north:337,shore:cityBounds.east-1.0};
const stops=[
  {x:-193,z:-108,side:1},
  {x:-139,z:54,side:1},
  {x:-49,z:108,side:1},
  {x:34.5,z:-81,side:-1},
  {x:56,z:33,side:1}
];

const streetProps=[];
const streetPropBuckets=new Map();
const streetPropCellSize=48;
function streetPropBucketKey(x,z){return Math.floor(x/streetPropCellSize)+","+Math.floor(z/streetPropCellSize);}
function rebuildStreetPropBuckets(){
  streetPropBuckets.clear();
  for(const prop of streetProps){
    const key=streetPropBucketKey(prop.x,prop.z);
    if(!streetPropBuckets.has(key)) streetPropBuckets.set(key,[]);
    streetPropBuckets.get(key).push(prop);
  }
}
function nearbyStreetProps(x,z,range=92){
  if(!streetPropBuckets.size) return streetProps;
  const out=[],minX=Math.floor((x-range)/streetPropCellSize),maxX=Math.floor((x+range)/streetPropCellSize);
  const minZ=Math.floor((z-range)/streetPropCellSize),maxZ=Math.floor((z+range)/streetPropCellSize);
  for(let ix=minX;ix<=maxX;ix++)for(let iz=minZ;iz<=maxZ;iz++){
    const bucket=streetPropBuckets.get(ix+","+iz);if(!bucket)continue;
    for(const prop of bucket)out.push(prop);
  }
  return out;
}
function sidewalkSegments(start,end,centers,widths){
  const cuts=centers.map((value,i)=>[value-widths[i]/2-.16,value+widths[i]/2+.16])
    .sort((a,b)=>a[0]-b[0]);
  const result=[];let cursor=start;
  for(const [a,b] of cuts){
    const left=Math.max(start,a),right=Math.min(end,b);
    if(left-cursor>3.0) result.push([cursor,left]);
    cursor=Math.max(cursor,right);
  }
  if(end-cursor>3.0) result.push([cursor,end]);
  return result;
}
function buildStreetLife(){
  const pole=rgb(103,114,115),warm=rgb(255,220,153),sidewalk=rgb(157,159,151),curb=rgb(112,119,119),benchWood=rgb(133,91,57);
  const depth=cityBounds.north-cityBounds.south-8,width=cityBounds.east-cityBounds.west-8;
  streetProps.length=0;
  // North-south sidewalks: each segment stops before a crossing road, never runs through the junction.
  for(let i=0;i<xs.length;i++){
    const roadX=xs[i],edge=widthsX[i]/2;
    for(const side of [-1,1]){
      const walkX=roadX+side*(edge+1.08);
      const segments=sidewalkSegments(cityBounds.south+3,cityBounds.north-3,zs,widthsZ);
      for(const [a,b] of segments){
        plane(city,walkX,(a+b)/2,1.92,b-a,.026,sidewalk,1);
        box(city,roadX+side*(edge+.055),.075,(a+b)/2,.13,.15,b-a,curb,2);
        let lampIndex=0;
        for(let z=a+9;z<b-7;z+=43){
          if(Math.abs(z)<18||bridges.some(k=>Math.abs(z-k)<6)) continue;
          streetProps.push({kind:"lamp",x:walkX,z,radius:.82,broken:false,axis:"z"});
          if((i+lampIndex)%3===0&&z+8<b-2){
            streetProps.push({kind:"bench",x:walkX,z:z+8,radius:1.18,broken:false,axis:"z"});
          }
          lampIndex++;
        }
      }
    }
  }
  // East-west sidewalks are also segmented at every north-south street.
  for(let j=0;j<zs.length;j++){
    const roadZ=zs[j],edge=widthsZ[j]/2;
    for(const side of [-1,1]){
      const walkZ=roadZ+side*(edge+1.08);
      const segments=sidewalkSegments(cityBounds.west+3,cityBounds.east-3,xs,widthsX);
      for(const [a,b] of segments){
        plane(city,(a+b)/2,walkZ,b-a,1.92,.027,sidewalk,1);
        box(city,(a+b)/2,.075,roadZ+side*(edge+.055),b-a,.15,.13,curb,2);
        let lampIndex=0;
        for(let x=a+9;x<b-7;x+=45){
          if(Math.abs(x)<18||bridges.some(k=>Math.abs(x-k)<7)) continue;
          streetProps.push({kind:"lamp",x,z:walkZ,radius:.82,broken:false,axis:"x"});
          if((j+lampIndex)%4===0&&x+8<b-2){
            streetProps.push({kind:"bench",x:x+8,z:walkZ,radius:1.18,broken:false,axis:"x"});
          }
          lampIndex++;
        }
      }
    }
  }
  // Transit shelters are positioned on the outside sidewalk of the nearest road.
  for(const stop of stops){
    const index=xs.reduce((best,value,i)=>Math.abs(value-stop.x)<Math.abs(xs[best]-stop.x)?i:best,0);
    const roadX=xs[index],side=stop.side<0?-1:1;
    const bx=roadX+side*(widthsX[index]/2+1.14),z=stop.z;
    box(city,bx,.04,z,.82,.28,2.35,benchWood,2);
    box(city,bx+side*.37,.75,z,.12,1.55,2.28,glass,3);
    box(city,bx,.04,z-1.14,.12,1.65,.12,pole,2);
    box(city,bx,.04,z+1.14,.12,1.65,.12,pole,2);
    box(city,bx,1.62,z,.95,.14,2.52,steel,2);
    box(city,bx,1.05,z-1.18,.07,.42,.55,rgb(70,145,190),5);
  }
  // Kaldırım mobilyaları: çöp kutusu, pano, yangın musluğu ve saksılar.
  for(let i=0;i<streetProps.length;i++){
    const p=streetProps[i]; if(p.kind!=="bench") continue;
    const side=p.axis==="z"?Math.sign(p.x-xs.reduce((b,v)=>Math.abs(v-p.x)<Math.abs(xs[b]-p.x)?xs.indexOf(v):b,0)):1;
    // Saksılar bankların yakınında kalır; çöp kutuları ayrı bir dağıtım adımında rastgele yerleştirilir.
    if(i%5===0) streetProps.push({kind:"planter",x:p.x+(p.axis==="z"?-side*.8:0),z:p.z+(p.axis==="x"?-1.2:0),radius:.7,broken:false,axis:p.axis});
  }
  for(const q of pedestrianZones){
    plane(city,q.x,q.z,q.w,q.d,.045,rgb(166,145,119),1);
    for(let x=q.x-q.w/2+1;x<q.x+q.w/2;x+=2) for(let z=q.z-q.d/2+1;z<q.z+q.d/2;z+=2)
      box(city,x,.075,z,1.88,.035,1.88,rgb(145+(Math.floor(x+z)%3)*5,132,110),1);
    for(const side of [-1,1]) for(let x=q.x-q.w/2+1;x<=q.x+q.w/2-1;x+=2.4){
      box(city,x,.48,q.z+side*(q.d/2-.5),.38,.92,.38,steel,2);
      oval(city,x,.96,q.z+side*(q.d/2-.5),.25,.09,.25,gold,5);
    }
    for(let i=0;i<4;i++){
      const x=q.x-5.2+(i%2)*10.4,z=q.z-3.4+Math.floor(i/2)*6.8;
      box(city,x,.28,z,1.7,.22,1.7,woodColor(),1);box(city,x,.52,z,1.48,.34,1.48,rgb(68,112,73),1);
      oval(city,x,.93,z,.65,.48,.65,rgb(53,119,69),1);
    }
    streetProps.push({kind:"cafe",x:q.x,z:q.z,radius:2,broken:false,axis:"z"});
  }
}
function drawStaticStreetFurniture(dst){
  // Lamps and benches do not move: bake them into the static city mesh once at startup.
  for(const prop of streetProps){
    if(prop.kind!=="lamp"&&prop.kind!=="bench") continue;
    if(prop.kind==="lamp"){
      box(dst,prop.x,.02,prop.z,.17,3.55,.17,rgb(103,114,115),2);
      if(prop.axis==="z"){
        box(dst,prop.x,3.47,prop.z,.70,.16,.34,steel,2);
        oval(dst,prop.x,3.40,prop.z,.22,.055,.12,rgb(255,220,153),0);
      }else{
        box(dst,prop.x,3.47,prop.z,.34,.16,.70,steel,2);
        oval(dst,prop.x,3.40,prop.z,.12,.055,.22,rgb(255,220,153),0);
      }
    }else if(prop.axis==="z"){
      box(dst,prop.x,.34,prop.z,.43,.17,1.55,rgb(133,91,57),2);
      box(dst,prop.x,.65,prop.z+.58,.43,.48,.15,rgb(133,91,57),2);
      for(const dz of [-.55,.55]) box(dst,prop.x,.12,prop.z+dz,.10,.40,.10,steel,2);
    }else{
      box(dst,prop.x,.34,prop.z,1.55,.17,.43,rgb(133,91,57),2);
      box(dst,prop.x+.58,.65,prop.z,.15,.48,.43,rgb(133,91,57),2);
      for(const dx of [-.55,.55]) box(dst,prop.x+dx,.12,prop.z,.10,.40,.10,steel,2);
    }
    prop.staticDrawn=true;
  }
}
function drawStreetProps(dst){
  for(const prop of nearbyStreetProps(player.x,player.z,62)){
    if(prop.staticDrawn||prop.broken||dist(prop,player)>62) continue;
    if(prop.kind==="bin"){
      box(dst,prop.x,.55,prop.z,.58,1.05,.58,rgb(53,91,88),2);box(dst,prop.x,1.10,prop.z,.64,.12,.64,steel,2);
      box(dst,prop.x+.42,.08,prop.z+.25,.42,.22,.32,rgb(91,103,94),1);
    }else if(prop.kind==="planter"){
      box(dst,prop.x,.28,prop.z,1.0,.5,1.0,rgb(129,91,66),1);oval(dst,prop.x,.78,prop.z,.42,.62,.42,rgb(53,119,69),1);
    }else if(prop.kind==="cafe"){
      for(let i=0;i<3;i++){const x=prop.x-3+i*3;oval(dst,x,.65,prop.z+1.8,.75,.10,.75,woodColor(),1);box(dst,x,.34,prop.z+1.8,.12,.65,.12,steel,2);}
    }else if(prop.kind==="lamp"){
      box(dst,prop.x,.02,prop.z,.17,3.55,.17,rgb(103,114,115),2);
      if(prop.axis==="z"){
        box(dst,prop.x,3.47,prop.z,.70,.16,.34,steel,2);
        oval(dst,prop.x,3.40,prop.z,.22,.055,.12,rgb(255,220,153),0);
      }else{
        box(dst,prop.x,3.47,prop.z,.34,.16,.70,steel,2);
        oval(dst,prop.x,3.40,prop.z,.12,.055,.22,rgb(255,220,153),0);
      }
    }else{
      if(prop.axis==="z"){
        box(dst,prop.x,.34,prop.z,.43,.17,1.55,rgb(133,91,57),2);
        box(dst,prop.x,.65,prop.z+.58,.43,.48,.15,rgb(133,91,57),2);
        for(const dz of [-.55,.55]) box(dst,prop.x,.12,prop.z+dz,.10,.40,.10,steel,2);
      }else{
        box(dst,prop.x,.34,prop.z,1.55,.17,.43,rgb(133,91,57),2);
        box(dst,prop.x+.58,.65,prop.z,.15,.48,.43,rgb(133,91,57),2);
        for(const dx of [-.55,.55]) box(dst,prop.x+dx,.12,prop.z,.10,.40,.10,steel,2);
      }
    }
  }
}
function addStreetResidents(){
  const parkLoops=[
    [[14,35],[17,35],[17,42],[14,42]],
    [[13,37],[16,37],[16,43],[13,43]],
    [[12,36],[15,36],[15,41],[12,41]]
  ];
  parkLoops.forEach((walk,i)=>{
    const [x,z]=walk[i%walk.length];
    if(!clear(x,z,.4)) return;
    const p=npc(x,z,"civilian",i);
    p.parkWalk=walk;
    p.walkIndex=(i+1)%walk.length;
    people.push(p);
  });
  for(const stop of stops) for(const offset of [-.9,.3,1.3]){
    const x=stop.x+stop.side*.46,z=stop.z+offset;
    if(clear(x,z,.4)){
      const p=npc(x,z,"civilian",rand()*6);
      p.stationary=false;p.home={x,z};p.socialAt=simTime+rand()*7;
      p.parkWalk=[[x,z],[x+1.3,z+1.6],[x-1.1,z+2.0],[x-.8,z-.9]];p.walkIndex=0;
      people.push(p);
    }
  }
}

function walkPark(p,dt){
  // Eski/kısmi kayıttan yanlış türde park rotası gelse bile NPC döngüsü çökmesin.
  if(!Array.isArray(p.parkWalk)||!p.parkWalk.length){p.parkWalk=null;p.walkIndex=0;return;}
  if(!Number.isInteger(p.walkIndex)||p.walkIndex<0||p.walkIndex>=p.parkWalk.length)p.walkIndex=0;
  const point=p.parkWalk[p.walkIndex];
  if(!Array.isArray(point)||point.length<2||!Number.isFinite(point[0])||!Number.isFinite(point[1])){
    p.walkIndex=(p.walkIndex+1)%p.parkWalk.length;return;
  }
  const [x,z]=point;
  if(Math.hypot(p.x-x,p.z-z)<.34||!clear(x,z,.4)){
    p.walkIndex=(p.walkIndex+1)%p.parkWalk.length;
    return;
  }
  steer(p,{x,z},1.25,dt);
}


const cityDistricts=[
  {name:"Batı Limanı",x:-315,z:42,mark:"#82bdcc",zone:p=>p.x<-252},
  {name:"Kuzey Bahçeleri",x:-139,z:229,mark:"#9dcf9b",zone:p=>p.z>189},
  {name:"Güney Mahallesi",x:-128,z:-229,mark:"#e4b28d",zone:p=>p.z<-189}
];

function useExpansionLot(x,z,w,d){
  const district=cityDistricts.find(entry=>entry.zone({x,z}));
  if(!district) return false;
  const style=cityDistricts.indexOf(district);
  const column=Math.floor((x+350)/27),row=Math.floor((z+260)/27);
  const key=((column*23+row*39)%71+71)%71; // Pozitif indeks: batı/güney koordinatlarında negatif palet erişimini önler.
  const plaza=(key%6===2)||(style===1&&key%4===1);
  if(plaza){
    const tile=style===0?rgb(116,133,135):rgb(113,157,94);
    plane(city,x,z,w-1.2,d-1.2,.179,tile,1);
    plane(city,x,z,2.5,d-1,.186,rgb(192,184,162),1);
    plane(city,x,z,w-1,2.1,.188,rgb(192,184,162),1);
    for(const sx of [-1,1]) for(const sz of [-1,1]){
      const px=x+sx*w*.28,pz=z+sz*d*.28;
      box(city,px,.18,pz,2.55,.31,2.55,rgb(113,114,102),2);
      box(city,px,.49,pz,.35,1.66,.35,rgb(110,81,58));
      box(city,px,2.0,pz,2.28,2.45,2.26,rgb(87,143,75),1,sx*.4);
      box(city,px,3.49,pz,1.36,1.30,1.41,rgb(101,157,89),1,sz*.53);
    }
    const showcase=x+w*.26;
    if(style===0){
      box(city,showcase,.23,z,2.05,.14,5.2,rgb(98,107,115),2);
      for(const dz of [-1.95,1.95]){
        box(city,showcase,.37,z+dz,.19,3.1,.19,steel);
        box(city,showcase,.72,z+dz,.38,.20,3.1,rgb(101,137,150));
      }
      box(city,showcase,3.33,z,2.78,.14,5.75,rgb(95,130,144));
    }else{
      box(city,showcase,.22,z,2.8,.29,3.2,rgb(145,144,124),2);
      box(city,showcase,.50,z,2.45,.12,2.85,rgb(67,137,152),3);
      box(city,showcase,.60,z,.38,.62,.38,rgb(114,126,124));
    }
  }else{
    const palettes=[
      [rgb(144,170,173),rgb(147,133,117),rgb(137,110,93)],
      [rgb(173,174,140),rgb(194,177,140),rgb(151,171,146)],
      [rgb(180,127,103),rgb(184,159,121),rgb(152,126,124)]
    ];
    const h=style===0?8+(key%7):style===1?6.7+(key%4):9.4+(key%5);
    if(w>8.7&&d>8.7) building(x,z,w-4.5,d-4.5,h,palettes[style][key%3],false);
    if(style!==1&&key%3===0){
      const w0=w-2.7,z0=z-(d-2.7)/2-.44;
      const color=style===0?rgb(79,151,177):rgb(172,125,86);
      box(city,x,2.58,z0,Math.min(5,w0*.52),.21,.76,color);
      box(city,x,2.86,z0+.27,Math.min(4.6,w0*.49),.28,.10,color,5);
    }
  }
  return true;
}


const raisedStreets=[
  {name:"Merkez Üst Caddesi",x:0,start:-126,end:126,width:8.8,height:7.25,ramp:36},
  {name:"Batı Viyadüğü",x:-252,start:-153,end:153,width:8.2,height:7.80,ramp:38}
];
function streetSurface(road,z){
  return road.height*Math.max(0,Math.min(1,(z-road.start)/road.ramp,(road.end-z)/road.ramp));
}
function roadAt(entity){
  return entity.roadId===undefined?null:raisedStreets[entity.roadId]||null;
}
function streetHeight(entity){
  const road=roadAt(entity);
  return road?streetSurface(road,entity.z):(entity.floorY||0);
}
function setStreet(entity,index){
  if(index===undefined) delete entity.roadId;
  else entity.roadId=index;
}
function roadPiece(dst,road,left,right,a,b,top,height,color,material){
  const first=streetSurface(road,a)+top,last=streetSurface(road,b)+top;
  const sign=(last-first)/(b-a),l=Math.hypot(sign,1),n=[0,1/l,-sign/l];
  const v=[[left,first,a],[left,last,b],[right,last,b],[right,first,a]];
  const lower=v.map(([x,y,z])=>[x,y-height,z]);
  quad(dst,...v,n,color,material);
  if(!height) return;
  quad(dst,lower[3],lower[2],lower[1],lower[0],n.map(value=>-value),color,material);
  quad(dst,lower[0],lower[1],v[1],v[0],[-1,0,0],color,material);
  quad(dst,lower[2],lower[3],v[3],v[2],[1,0,0],color,material);
  quad(dst,lower[3],lower[0],v[0],v[3],[0,0,-1],color,material);
  quad(dst,lower[1],lower[2],v[2],v[1],[0,0,1],color,material);
}
function buildRaisedStreets(){
  const surface=rgb(62,72,80),guard=rgb(86,108,120),post=rgb(130,143,147);
  const skyblue=rgb(68,177,231),marker=rgb(220,190,84);
  for(const road of raisedStreets){
    const left=road.x-road.width/2,right=road.x+road.width/2;
    const seams=[road.start,road.start+road.ramp,road.end-road.ramp,road.end];
    for(let i=0;i+1<seams.length;i++){
      const [a,b]=[seams[i],seams[i+1]];
      roadPiece(city,road,left,right,a,b,.042,.36,surface,1);
      for(const edge of [left,right]){
        const x=edge===left?edge+.18:edge-.18;
        roadPiece(city,road,x-.16,x+.16,a+.012,b-.012,.94,.88,guard,2);
        roadPiece(city,road,x-.18,x+.18,a+.014,b-.014,1.012,.064,post,2);
      }
      for(let z=a+.76;z+1.7<b;z+=5.1){
        roadPiece(city,road,road.x-.07,road.x+.07,z,z+1.7,.052,0,paint,0);
      }
    }
    for(let z=road.start+road.ramp+8;z<road.end-road.ramp-3;z+=17){
      if(Math.abs(z)<13||zs.some(at=>Math.abs(at-z)<3)) continue;
      for(const direction of [-1,1]){
        box(city,road.x+direction*(road.width/2-.41),0,z,.87,road.height-.31,1.14,concrete,2);
      }
      box(city,road.x,road.height-.80,z,road.width-.45,.47,1.32,concrete,2);
    }
    for(const [z,sign] of [[road.start,-1],[road.end,1]]){
      const stand=road.x+road.width/2-.46,board=z+sign*2;
      box(city,stand,0,board,.14,3.55,.14,steel);
      box(city,stand-.49,2.88,board,1.53,.59,.16,skyblue,5);
      plane(city,road.x,z+sign*1.65,road.width*.59,.27,.049,marker);
      for(const offset of [-1.4,1.4]){
        box(city,road.x+offset,.044,z-sign*.37,.22,.11,.23,skyblue,5);
      }
    }
  }
}


const hospital=venue("hospital","Şehir Hastanesi",-27,54);
const precinct=venue("precinct","Merkez Karakolu",54,-81);
const starterHome=venue("house","Başlangıç Evi",-27,-54);
const barber=venue("barber","Mahalle Berberi",-171,-54);
const clothing=venue("clothing","Kıyafet Dükkânı",-144,81);
const grocer=venue("grocery","Esnaf Bakkalı",-225,-162);
const fireStation=venue("fire","İtfaiye Merkezi",0,135);
const mosque=venue("mosque","Merkez Camii",-54,189);
const parking=venue("parking","Merkez Otoparkı",54,-54);
const caveSpot={x:86,z:230,label:"Gizemli Mağara"};
// Keşif/Kariyer güncellemesinin yeni mekânları.
const bowlingSpot={x:294,z:286,label:"Neon Bowling Salonu"};
const arcadeSpot={x:354,z:286,label:"Neon Oyun Salonu"};
const islandSpot={x:472,z:268,label:"Saklı Fener Adası"};
const coralSpot={x:548,z:210,label:"Mercan Adacığı"};
const constructionSpot={x:344,z:174,label:"Doğu Sahil Gelişim Alanı"};
// Yeni şehir bölgeleri: sahil, üniversite, stadyum, akvaryum, botanik bahçesi ve büyük orman.
const marinaSpot={x:-319.5,z:67.5,label:"Boğaz Yat Limanı"};
const gasStationSpot={x:67.5,z:-121.5,label:"Neon Akaryakıt İstasyonu"};
const universitySpot={x:-157.5,z:202.5,label:"Neon Şehir Üniversitesi"};
const stadiumSpot={x:40.5,z:-202.5,label:"Boğaz Şehir Stadyumu"};
const aquariumSpot={x:67.5,z:-148.5,label:"Mavi Dünya Akvaryumu"};
const botanicalSpot={x:-67.5,z:-202.5,label:"Camlı Botanik Bahçesi"};
const forestSpot={x:-299,z:-210,label:"Büyük Şehir Ormanı"};
const bankSpot={x:-157.5,z:-148.5,label:"Neon Bankası"};
const appleStoreSpot={x:229.5,z:-148.5,label:"Apple Store"};
const picnicSpot={x:-400.5,z:148.5,label:"Çamlık Piknik Alanı"};
const metroEntrance={x:229.5,z:148.5,label:"Neon Metro · Doğu İstasyonu"};
const metroUnderground={x:metroEntrance.x,z:metroEntrance.z,floor:-12,exit:{x:metroEntrance.x,z:metroEntrance.z}};
let metroLevel=false,metroLiftRide=null;
let bankRoom=null;
const volleyballSpot={x:-279,z:148.5,label:"Neon Kapalı Voleybol Salonu"};
const basketballSpot={x:-225,z:148.5,label:"Neon Basketbol Kapalı Arena"};
const sportSpots=[
  {kind:"football",...stadiumSpot},
  {kind:"volleyball",...volleyballSpot},
  {kind:"basketball",...basketballSpot}
];
const sportAISim={
  football:{kind:"football",spot:stadiumSpot,actors:[],score:[0,0],ball:{x:stadiumSpot.x,y:.36,z:stadiumSpot.z,vx:0,vy:0,vz:0},owner:0,phase:0,nextAt:0,flight:null,celebrateUntil:0},
  volleyball:{kind:"volleyball",spot:volleyballSpot,actors:[],score:[0,0],ball:{x:volleyballSpot.x,y:2.1,z:volleyballSpot.z-3,vx:0,vy:0,vz:0},owner:0,phase:0,nextAt:0,flight:null,hits:0,celebrateUntil:0},
  basketball:{kind:"basketball",spot:basketballSpot,actors:[],score:[0,0],ball:{x:basketballSpot.x,y:1.25,z:basketballSpot.z-3,vx:0,vy:0,vz:0},owner:0,phase:0,nextAt:0,flight:null,celebrateUntil:0}
};
// Spor salonları araç trafiğine kapalı alanlardır. Yaya ve oyuncu girişleri açık kalır.
// Otobüs/tır gibi büyük araçlar salon kapılarından içeri süzülmesin diye tampon alan kullanılır.
function vehicleSportZoneWouldBlock(p,x,z,radius=1.6){
  if(!p||p.car!==true) return false;
  for(const spot of sportSpots){
    const hx=20.2+radius,hz=18.8+radius;
    const before=Math.min(hx-Math.abs(p.x-spot.x),hz-Math.abs(p.z-spot.z));
    const after=Math.min(hx-Math.abs(x-spot.x),hz-Math.abs(z-spot.z));
    // Alanın dışından içeri girişi engelle; içeride kalan bir araca çıkış izni ver.
    if(after>0&&(before<=0||after>=before-.001)) return true;
  }
  return false;
}
const landmarkFootprints=[
  {spot:marinaSpot,w:25,d:27},{spot:universitySpot,w:25,d:25},
  {spot:stadiumSpot,w:58,d:68},{spot:bankSpot,w:18,d:20},{spot:aquariumSpot,w:25,d:24},
  {spot:botanicalSpot,w:25,d:25},{spot:forestSpot,w:112,d:100},
  {spot:volleyballSpot,w:34,d:32},{spot:basketballSpot,w:34,d:32},{spot:mall,w:26,d:26},
  {spot:gasStationSpot,w:11,d:12},
  {spot:{x:139,z:58},w:86,d:118},
  {spot:appleStoreSpot,w:27,d:23},
  {spot:picnicSpot,w:28,d:27},
  {spot:metroEntrance,w:25,d:25}
];
function isLandmarkLot(x,z){
  return landmarkFootprints.some(({spot,w,d})=>Math.abs(x-spot.x)<w/2+1&&Math.abs(z-spot.z)<d/2+1);
}
Object.assign(home,{x:starterHome.x,z:starterHome.front-3.25});
const restaurant=venue("restaurant","Neon Restoran",108,81);
const hotel=venue("hotel","Neon Otel",-198,135);
const carWashVenue=venue("carwash","Neon Oto Yıkama",81,-135);
const cafeVenue=venue("cafe","Neon Kafe",27,108);
const venues=[hospital,workshop,armory,market,precinct,garage,starterHome,barber,clothing,grocer,fireStation,mosque,parking,mall,restaurant,hotel,carWashVenue,cafeVenue];
const colorsByVenue={hospital:rgb(226,226,211),workshop:rgb(90,119,135),shop:rgb(122,99,78),
  market:rgb(85,132,106),precinct:rgb(87,122,173),garage:rgb(172,126,98),house:rgb(171,130,98),
  barber:rgb(91,125,139),clothing:rgb(143,106,151),grocery:rgb(160,126,75),fire:rgb(164,74,62),
  mosque:rgb(112,146,126),parking:rgb(85,91,96),mall:rgb(75,130,150),
  restaurant:rgb(160,88,67),hotel:rgb(77,113,145),carwash:rgb(48,137,164),cafe:rgb(73,128,139)};
const jobsByVenue={hospital:"Doktor",workshop:"Tamirci",shop:"Tezgâhtar",market:"Kasiyer",precinct:"Danışma görevlisi",garage:"Garaj görevlisi",
  house:"Ev görevlisi",barber:"Berber",clothing:"Mağaza görevlisi",grocery:"Bakkal",fire:"İtfaiyeci",mosque:"Görevli",parking:"Otopark görevlisi",mall:"AVM görevlisi",
  restaurant:"Restoran görevlisi",hotel:"Otel görevlisi",carwash:"Oto yıkama görevlisi",cafe:"Barista"};
const tealBadge=rgb(63,166,148);
const jobColors={"Doktor":rgb(210,228,224),"Tamirci":rgb(65,100,133),"Tezgâhtar":rgb(136,94,66),
  "Kasiyer":rgb(58,135,109),"Danışma görevlisi":rgb(60,92,142),"Garaj görevlisi":rgb(108,103,84),
  "Antrenör":rgb(156,80,55),"Kurye":rgb(194,128,50),"Temizlik görevlisi":rgb(100,115,135)};
function venueRoom(v,p){
  return p.z>v.front+.15&&p.z<v.back-.1&&Math.abs(p.x-v.x)<v.w/2-.18&&(p.floorY||0)<.6;
}
function makeVenue(v){
  const {x,front,back,w,kind}=v,z=(front+back)/2,d=back-front;
  if(kind==="parking"){
    plane(city,x,z,w,d,.045,asphalt,1);
    for(let row=0;row<2;row++) for(let slot=0;slot<4;slot++){
      const sx=x-w/2+1.35+slot*(w-2.7)/3,sz=z+(row?1:-1)*d*.27;
      plane(city,sx,sz,.12,Math.max(2,d*.34),.054,paint);
      box(city,sx,.12,sz,.20,.13,.20,steel);
    }
    box(city,x,.16,front+.9,w*.76,.20,.42,tealBadge);
    box(city,x,1.45,front+.9,.16,2.6,.16,steel);
    box(city,x,2.72,front+.9,2.4,.42,.18,parkingAccent,5);
    return;
  }
  const vehicleBay=kind==="garage"||kind==="workshop"||kind==="carwash",door=vehicleBay?4.8:3.0;
  const trim=colorsByVenue[kind],floor=vehicleBay?rgb(102,113,119):rgb(191,190,174);
  const white=rgb(232,235,219),teal=rgb(61,137,143),rubber=rgb(61,71,75);
  box(city,x,.17,z,w,.08,d,floor,vehicleBay?8:9);
  for(const side of [-1,1]){
    const edge=x+side*w/2;
    wall(edge,z,.28,d,4.25,trim);
    box(city,edge-side*.148,1.15,z,.05,1.32,d-.44,trim,8);
    const outer=(w-door)/2;
    if(vehicleBay){
      wall(x+side*(door/2+outer/2),front,outer,.31,4.25,trim);
    }else{
      wall(x+side*(door/2+outer/2),front,outer,.28,4.25,trim);
      box(city,x+side*(door/2+outer/2),1.14,front-.155,outer-.35,1.82,.06,glass,3);
      box(city,x+side*(door/2+outer/2),1.42,front+.151,outer-.35,1.45,.039,glass,3);
    }
    box(city,x+side*(door/2+.12),.18,front-.14,.22,3.31,.26,steel);
  }
  wall(x,back,w+.25,.27,4.25,trim);
  box(city,x,3.14,front,w+.22,1.11,.34,trim);
  box(city,x,4.25,z,w+.52,.28,d+.43,steel);
  box(city,x,3.22,front-.52,door+.75,.12,1.27,teal);
  box(city,x,3.18,front-.74,door+.40,.055,.10,white,5);
  for(const zPos of [front+2.5,back-2.0]){
    box(city,x,4.12,zPos,3.52,.11,.27,white,5);
    plane(city,x,zPos,4.25,2.23,.255,floor.map(c=>Math.min(1,c*1.14)),8);
  }
  if(kind==="hospital"){
    box(city,x,3.78,front-.193,.98,.24,.058,red,5);
    box(city,x,3.5,front-.195,.24,.83,.060,red,5);
    wall(x-3.35,front+4.30,2.1,.65,1.01,teal);
    box(city,x-3.31,1.19,front+4.36,.61,.39,.12,steel);
    for(const dz of [2.0,3.65,5.3]){
      box(city,x+4.1,.22,front+dz,.74,.46,1.30,teal);
      box(city,x+4.42,.61,front+dz,.16,.45,1.31,teal);
    }
    for(const side of [-1,1]){
      const bedX=x+side*3.85,bedZ=back-2.8;
      wall(bedX,bedZ,.98,2.08,.63,white);
      box(city,bedX,.63,bedZ,1.01,.14,2.09,teal,8);
      box(city,bedX,.75,bedZ+.63,.70,.13,.42,white,8);
      box(city,bedX-side*.82,.22,bedZ+.73,.12,1.65,.115,steel);
      box(city,bedX-side*.82,1.36,bedZ+.69,.29,.37,.17,white,8);
      box(city,bedX+side*.80,.9,bedZ+.77,.18,.63,.74,steel);
      box(city,bedX+side*.69,1.04,bedZ+.77,.05,.32,.49,go,5);
    }
    for(const side of [-1,1]) box(city,x+side*2.14,.27,back-2.6,.08,2.11,2.69,rgb(124,177,174),8);
  }else if(vehicleBay){
    if(kind==="carwash"){
      for(const side of [-1,1]){
        box(city,x+side*2.15,2.15,z, .22,3.85,.22,teal,5);
        box(city,x+side*2.15,3.98,z,.62,.18,.62,go,5);
        for(let k=0;k<5;k++)box(city,x+side*2.15,1.18+k*.48,z-1.75,.18,.34,.18,blue,3);
      }
      box(city,x,4.55,z,5.8,.20,2.2,teal,5);
      box(city,x,4.68,z,4.9,.07,.12,white,5);
    }
    for(const side of [-1,1]){
      const post=x+side*3.04;
      wall(post,z,.29,.37,2.92,rgb(53,112,159));
      box(city,post-side*.59,.22,z,1.26,.14,.46,gold);
      plane(city,x+side*1.53,z-1.04,.11,d-4,.26,gold);
      box(city,x+side*(w/2-1.05),.21,back-1.45,1.28,1.04,.72,rgb(151,66,47));
      for(let i=0;i<5;i++) box(city,x+side*(w/2-1.05),.37+i*.15,back-1.81,.88,.040,.07,steel);
    }
    for(let i=0;i<4;i++){
      box(city,x-w/2+1.06,.28+i*.29,z+.70,.79,.25,.80,rubber,0,i*.15);
    }
  }else{
    const shelf=kind==="market"?rgb(119,93,69):rgb(85,101,115);
    wall(x-3.20,front+4.12,2.35,.64,.98,shelf);
    box(city,x-3.28,1.18,front+4.07,.52,.38,.16,steel);
    for(const offset of [2.7,6.0,8.8]){
      const shelfX=x+w/2-1.1,shelfZ=front+offset;
      wall(shelfX,shelfZ,.70,1.95,1.56,shelf);
      for(let level=0;level<3;level++){
        box(city,shelfX-.26,.45+level*.43,shelfZ,.68,.095,2.02,shelf);
        const products=[rgb(199,143,67),rgb(162,99,78),rgb(121,167,155)];
        for(let k=0;k<5;k++) box(city,shelfX-.52,.54+level*.43,shelfZ-.75+k*.34,.26,.24,.235,
          kind==="market"||kind==="grocery"?products[(k+level)%3]:rgb(113+k*6,124,133),8);
      }
    }
    if(kind==="mall"){
      // AVM içi: orta koridor, mağaza vitrinleri, yemek katı ve sinema gişesi.
      plane(city,x,z,10.8,d-2.4,.285,rgb(174,178,169),8);
      for(const side of [-1,1]){
        box(city,x+side*7.1,1.0,z,2.3,1.9,d-4.0,side<0?rgb(75,123,145):rgb(144,91,112),8);
        box(city,x+side*7.1,2.08,z,2.36,.13,d-4.2,glass,3);
        for(let row=0;row<3;row++) box(city,x+side*7.1,.32,z-5.5+row*5.4,2.1,.55,1.0,woodColor(),8);
      }
      for(let i=-1;i<=1;i++){
        box(city,x+i*3.1,.62,z-1.1,1.65,.72,1.12,woodColor(),8);
        box(city,x+i*3.1,1.02,z-1.1,1.53,.08,1.02,glass,3);
      }
      box(city,x,2.72,front+.8,6.5,.22,.22,gold,5);
      box(city,x,1.15,back-2.3,5.8,1.08,.85,teal,8);
      box(city,x,1.78,back-2.3,5.0,.16,.62,glass,3);
      box(city,x,3.04,back-2.3,4.4,.13,.16,gold,5);
    }else if(kind==="house"){
      plane(city,x,z,5.8,7.6,.272,rgb(172,146,117),8);
      box(city,x-1.55,.63,front+5.8,2.0,.72,1.02,rgb(105,137,139),8);
      box(city,x-1.55,1.02,front+5.8,2.0,.14,1.02,rgb(79,107,111),8);
      box(city,x+1.35,.43,back-2.1,1.15,.77,1.1,woodColor(),8);
      box(city,x+1.35,.84,back-2.1,1.14,.10,1.1,white,8);
      box(city,x-1.1,.48,back-2.0,1.25,.11,.75,woodColor(),8);
      box(city,x-1.1,.96,back-2.0,.09,.92,.09,steel);
      box(city,x-1.1,1.42,back-2.0,.78,.46,.08,glass,3);
      for(let i=-1;i<=1;i++) box(city,x+i*1.1,.32,front+2.65,.52,.12,.72,teal,8);
      box(city,x,2.95,z,w-.8,.055,d-1.2,rgb(222,213,187),8);
    }else if(kind==="barber"){
      for(const dx of [-1.45,1.45]){
        box(city,x+dx,.72,front+4.4,.83,1.35,.72,blue,8);
        box(city,x+dx,1.54,front+4.4,.88,.10,.78,steel);
        box(city,x+dx,1.65,front+5.4,.84,1.15,.10,glass,3);
      }
      box(city,x,1.0,front+3.1,2.2,.85,.52,woodColor(),8);
      box(city,x,1.22,front+2.8,.95,.055,.06,glass,5);
      for(let i=0;i<3;i++) box(city,x-2.9+i*.22,1.0,back-1.8,.14,.52,.14,red,5);
    }else if(kind==="clothing"){
      for(const side of [-1,1]){
        box(city,x+side*2.5,1.22,z,.12,2.1,.12,steel);
        box(city,x+side*2.5,2.25,z,2.0,.10,.14,gold);
        for(let i=0;i<4;i++) box(city,x+side*2.5+side*(i-1.5)*.37,1.43,z,.33,.91,.13,
          [blue,red,teal,rgb(143,106,151)][i],8);
      }
      box(city,x,1.15,front+2.1,2.8,.82,.68,woodColor(),8);
      box(city,x,1.62,front+2.1,2.55,.09,.54,glass,3);
      // Ayrı soyunma kabini: üç perde duvarı ve aydınlatma.
      const cabinX=x+4.35,cabinZ=back-2.55,curtain=rgb(119,67,127);
      box(city,cabinX,1.15,cabinZ-1.0,.13,2.3,2.0,curtain,8);
      box(city,cabinX+1.05,1.15,cabinZ,.13,2.3,2.0,curtain,8);
      box(city,cabinX,2.3,cabinZ,2.2,.12,2.1,gold,5);
      box(city,cabinX,2.2,cabinZ-1.01,.75,.16,.10,go,5);
    }else if(kind==="fire"){
      for(let i=0;i<2;i++){
        const bayX=x+(i?2.25:-2.25);
        box(city,bayX,.8,front+3.2,2.2,1.45,2.2,red,8);
        box(city,bayX,1.72,front+3.2,1.9,.54,1.7,glass,3);
        box(city,bayX,.15,front+3.2,2.1,.19,2.15,steel);
      }
      box(city,x,3.4,front-.25,2.8,.55,.10,white,5);
    }else if(kind==="mosque"){
      for(let row=0;row<4;row++) for(let col=-2;col<=2;col++)
        plane(city,x+col*.78,front+4.2+row*.95,.51,.64,.278,row%2?rgb(51,133,118):rgb(62,147,129),8);
      box(city,x,1.1,back-1.45,1.35,1.85,.24,woodColor(),8);
      box(city,x,2.15,back-1.45,1.45,.10,.30,gold,5);
    }else if(kind==="restaurant"||kind==="cafe"){
      box(city,x,1.05,front+2.5,4.8,.92,.72,woodColor(),8);
      box(city,x,1.56,front+2.5,4.9,.10,.76,gold,5);
      for(const tx of [-3.2,0,3.2]){
        const tz=front+6.2;box(city,x+tx, .73,tz,1.42,.14,1.25,woodColor(),8);
        for(const side of [-1,1])box(city,x+tx+side*.92,.43,tz,.42,.72,.42,teal,8);
        box(city,x+tx,.82,tz,1.24,.06,1.08,white,8);
      }
      for(let i=0;i<3;i++)box(city,x-3.3+i*3.3,2.55,back-1.6,1.5,.10,.10,go,5);
    }else if(kind==="hotel"){
      box(city,x,1.18,front+2.2,5.4,1.0,.78,woodColor(),8);
      box(city,x,1.74,front+2.18,5.0,.12,.70,gold,5);
      for(const side of [-1,1]){
        const bx=x+side*3.25,bz=back-3.0;box(city,bx,.46,bz,1.55,.18,2.1,woodColor(),8);
        box(city,bx,1.02,bz-.42,1.42,1.0,.30,white,8);box(city,bx,1.50,bz-.44,1.43,.12,.32,teal,8);
      }
      box(city,x,2.55,back-1.4,3.8,.12,.12,go,5);
    }else if(kind==="shop"){
      for(const side of [-1,1]){
        box(city,x+side*2.25,1.0,back-2.1,.15,1.75,.15,steel);
        box(city,x+side*2.25,1.95,back-2.1,1.45,.12,.35,glass,3);
      }
      box(city,x,1.1,front+2.45,2.6,.85,.63,woodColor(),8);
    }else if(kind==="market"||kind==="grocery"){
      for(let i=0;i<3;i++){
        const fridgeX=x-2.55+i*1.03;
        box(city,fridgeX,1.30,back-1.12,.85,2.35,.56,steel,2);
        box(city,fridgeX,1.35,back-1.42,.68,1.88,.055,glass,3);
        for(let level=0;level<3;level++) box(city,fridgeX, .76+level*.49,back-1.46,.55,.10,.07,
          [rgb(90,160,130),gold,red][level],5);
      }
    }
  }
}
function buildBosphorus(){
  const stone=rgb(195,182,156),roof=rgb(74,98,114);
  for(const [place,r,h] of [[stoneTower,2.4,15.8],[quayTower,1.65,8.4]]){
    const x=place.x,z=place.z+4.7;
    box(city,x,.02,z,r*2.9,.24,r*2.9,stone,1);
    for(let k=0;k<12;k++){
      const a=k*Math.PI/6;
      box(city,x+Math.sin(a)*r,0,z+Math.cos(a)*r,r*.54,h,.57,stone,2,a);
      box(city,x+Math.sin(a)*r,h*.75,z+Math.cos(a)*r,r*.24,1.15,.68,glass,3,a);
    }
    for(let i=0;i<9;i++){
      const size=r*2.35-i*r*.245;
      box(city,x,h+i*.28,z,size,.33,size,roof,0,i*.025);
    }
    box(city,x,h+2.48,z,.17,1.17,.17,gold,5);
  }

}

function drawFerry(dst,t){
  const ferrySpan=cityBounds.east-cityBounds.west+30,x=cityBounds.west-15+(t*4.4)%ferrySpan;
  if(Math.hypot(x-player.x,player.z)>120) return;
  box(dst,x,-.38,0,7.6,.68,2.1,rgb(56,75,88));
  box(dst,x,.28,0,5.7,.92,1.86,paint);
  box(dst,x,.73,0,5.1,.31,1.89,glass,3);
  box(dst,x,1.24,0,4.36,.17,1.85,rgb(73,108,124));
  box(dst,x-.6,1.38,0,.42,.74,.42,steel);
  for(const j of [-.7,.7]) plane(dst,x-5.2,j,3.9,.16,-.49,paint);
}

function buildTrainingDistrict(){
  const {x}=gym,z=229;
  const whiteRope=rgb(204,222,211);
  const trim=rgb(64,126,114),wallTone=rgb(154,175,171),mat=rgb(45,61,71);
  box(city,x,.174,z,13.2,.075,14.2,mat,1);
  for(const side of [-1,1]){
    const edge=x+side*6.57;
    wall(edge,z,.28,14.2,4.7,wallTone);
    wall(x+side*4.25,z-7,4.7,.27,4.7,wallTone);
    box(city,x+side*1.9,.2,z-7.2,.28,3.7,.46,trim);
    box(city,x+side*3.65,2.13,z-7.19,2.35,1.55,.07,glass,3);
    box(city,x+side*3.6,4.52,z,2.45,.065,.29,paint,5);
  }
  wall(x,z+7,13.4,.28,4.7,wallTone);
  box(city,x,3.13,z-7,4.0,1.56,.32,trim);
  box(city,x,3.83,z-7.23,3.45,.19,.095,go,5);
  for(let i=-1;i<=1;i++) box(city,x+i*1.15,3.39,z-7.24,.80,.16,.10,paint,5);
  box(city,x,4.7,z,13.6,.23,14.6,trim);
  plane(city,x,z-6.0,3.4,2.4,.259,trim);
  for(const station of gymStations){
    plane(city,station.x,station.z,2.25,2.15,.259,rgb(55,99,88));
    const equipmentX=station.x+.58;
    if(station===gymStations[0]){
      box(city,equipmentX,.26,station.z,1.05,.23,2.12,steel);
      box(city,equipmentX,.49,station.z,.77,.055,1.42,rgb(100,112,109));
      for(const edge of [-.47,.47]) box(city,equipmentX+edge,.46,station.z+.75,.084,.98,.09,steel);
      box(city,equipmentX,1.42,station.z+.75,.97,.15,.22,go,5);
    }else if(station===gymStations[1]){
      box(city,equipmentX,.26,station.z,1.02,.45,.82,steel);
      box(city,equipmentX,.71,station.z,1.40,.095,.16,paint);
      for(const side of [-1,1]) box(city,equipmentX+side*.53,.51,station.z,.28,.48,.49,steel);
    }else{
      box(city,equipmentX,1.88,station.z,.10,2.8,.10,steel);
      box(city,equipmentX,2.18,station.z,.32,.11,.32,steel);
    }
  }
  const ringX=x-2.82,ringZ=z+4.35;
  plane(city,ringX,ringZ,3.75,3.6,.261,blue);
  for(const dx of [-1.89,1.89]) for(const dz of [-1.81,1.81]){
    box(city,ringX+dx,.25,ringZ+dz,.16,1.06,.16,paint);
  }
  for(const y of [.58,.88,1.17]) for(const side of [-1,1]){
    box(city,ringX+side*1.88,y,ringZ,.055,.055,3.62,whiteRope);
    box(city,ringX,y,ringZ+side*1.8,3.8,.055,.055,whiteRope);
  }
  const e=electionSquare;
  const paving=rgb(179,172,151);
  plane(city,e.x,e.z,12,12,.184,paving,1);
  box(city,e.x,.185,e.z+2,8,.54,4.6,trim);
  box(city,e.x,.72,e.z+1.35,.81,.89,.55,steel);
  box(city,e.x,.97,e.z+1.04,.42,.29,.08,gold,5);
  for(const side of [-1,1]){
    const bannerX=e.x+side*3.35;
    box(city,bannerX,.71,e.z+3.65,.09,3.56,.09,steel);
    box(city,bannerX,2.16,e.z+3.62,.98,1.58,.13,trim);
    box(city,bannerX,3.28,e.z+3.53,.63,.11,.09,gold,5);
  }
}

function buildMosqueExterior(){
  const x=mosque.x,z=(mosque.front+mosque.back)/2,w=mosque.w;
  const stone=rgb(207,207,185),dome=rgb(70,133,123),trim=rgb(225,197,128);
  box(city,x,4.75,z,w*.62,.75,(mosque.back-mosque.front)*.58,dome,1);
  box(city,x,5.22,z,w*.48,.34,(mosque.back-mosque.front)*.43,trim,5);
  const mx=x-w*.62;
  box(city,mx,5.0,z,.95,9.3,.95,stone,2);
  box(city,mx,10.0,z,1.35,.35,1.35,dome,2);
  box(city,mx,10.65,z,.12,1.0,.12,trim,5);
  box(city,x,6.0,mosque.front-.4,1.7,2.6,.28,stone,2);
  for(const side of [-1,1]) box(city,x+side*1.7,2.0,mosque.front-.38,.43,3.4,.30,stone,2);
  // Daha belirgin revak, kemerli pencere ritmi, ikinci minare ve avlu şadırvanı.
  for(const side of [-1,1]){
    const mx2=x+side*(w*.43);box(city,mx2,5.0,z,.72,10.4,.72,stone,2);box(city,mx2,10.45,z,.98,.3,.98,dome,2);box(city,mx2,11.0,z,.09,.85,.09,trim,5);
    for(let k=0;k<4;k++){const pz=mosque.front+3+k*3.1;box(city,x+side*w*.30,2.2,pz,.16,1.75,.72,glass,3);box(city,x+side*w*.30,3.1,pz,.9,.16,.88,trim,5);}
  }
  box(city,x,0.22,mosque.front-4.2,2.5,.42,2.5,stone,1);oval(city,x,.48,mosque.front-4.2,.62,.18,.62,glass,3);
  for(let i=0;i<7;i++){const px=x-6+i*2;box(city,px,.10,mosque.front-5.8,.11,1.25,.11,stone,2);}
}
function buildMysteryCave(){
  const x=caveSpot.x,z=caveSpot.z,rock=rgb(65,73,79),dark=rgb(12,19,26),crystal=rgb(70,190,205);
  plane(city,x,z,14,18,.035,rgb(105,100,89),1);
  wall(x-6.2,z,1.1,17,4.8,rock);wall(x+6.2,z,1.1,17,4.8,rock);
  wall(x,z+8.2,13.2,.9,5.0,rock);
  box(city,x,4.65,z,13.1,.8,17.0,rock,2);
  box(city,x,2.05,z-8.05,8.4,3.8,.12,dark,0);
  for(let i=0;i<9;i++){
    const px=x-4.6+(i%5)*2.2,pz=z-4.9+Math.floor(i/5)*3.2;
    box(city,px,.95+(i%3)*.15,pz,.31,1.4+(i%3)*.4,.31,crystal,5,(i%2)*.2);
    box(city,px,2.0,pz,.42,.22,.42,paint,5);
  }
  for(const side of [-1,1]) box(city,x+side*5.25,2.2,z-6.7,.18,2.0,.18,gold,5);
}

function roofColor(){return rgb(67,83,94);}

function buildMarina(){
  const x=marinaSpot.x,z=marinaSpot.z;
  const sand=rgb(202,185,143),wood=rgb(116,83,57),water=rgb(45,112,139),metal=rgb(75,101,113);
  // Marina çevresinde geniş kumsal ve parlak su havzası.
  plane(city,x,z,24,26,.075,sand,1);
  plane(city,x,z-1.8,13.4,18.0,.205,water,3);
  plane(city,x,z+10.0,19.0,5.4,.085,rgb(218,198,151),1);
  // İskeleler ve bağlantı yürüyüş yolu.
  for(const side of [-1,1]){
    box(city,x+side*4.45,.29,z-2.0,.62,.20,14.8,wood,1);
    for(let dz=-8;dz<=5;dz+=2.6){
      box(city,x+side*4.45,.05,z+dz,.18,.72,.18,wood,2);
      box(city,x+side*4.45,.72,z+dz,.13,.13,.13,metal,2);
    }
    box(city,x+side*7.2,.23,z+8.4,4.3,.18,1.0,wood,1);
  }
  box(city,x,.26,z-10.3,2.2,.18,5.2,wood,1);
  for(const side of [-1,1]) box(city,x+side*1.0,.68,z-10.3,.12,.8,.12,metal,2);
  // Küçük tekne gövdeleri; sahne dekoru olarak suyun üzerinde dururlar.
  for(const [dx,dz,angle,color] of [[-2.4,-5.2,.18,rgb(231,231,216)],[2.5,2.0,-.2,rgb(204,90,65)],[0,-1.0,.05,rgb(71,105,143)]]){
    box(city,x+dx,-.03,z+dz,1.75,.48,3.6,color,1,angle);
    box(city,x+dx,-.005,z+dz-.10,1.35,.27,2.3,paint,3,angle);
    box(city,x+dx,.30,z+dz,.09,.72,.09,metal,2,angle);
  }
  // Şemsiye ve sahil oturma alanı.
  for(const dx of [-8.2,8.2]){
    box(city,x+dx,.05,z+10.6,.13,2.1,.13,wood,2);
    box(city,x+dx,.99,z+10.6,2.55,.18,2.55,rgb(220,112,79),1,.28);
    box(city,x+dx,.34,z+13.2,2.4,.28,.7,wood,1);
  }
  // Fener ve marina tabelası.
  box(city,x-10.1,.05,z-8.6,.62,4.6,.62,stoneColor(),2);
  box(city,x-10.1,4.65,z-8.6,1.05,.30,1.05,gold,5);
  box(city,x+10.6,1.75,z+9.6,3.1,1.0,.24,metal,2);
  box(city,x+10.6,2.35,z+9.6,2.7,.18,.15,go,5);
}
function stoneColor(){return rgb(151,153,145);}

function buildUniversity(){
  const x=universitySpot.x,z=universitySpot.z;
  const stone=rgb(174,176,166),roof=rgb(69,90,105),glassBlue=rgb(80,139,166),metal=rgb(75,101,113);
  plane(city,x,z,24,24,.075,rgb(167,174,146),1);
  // Ana fakülte bloğu ve iki yan kanat.
  box(city,x,.20,z-1.0,11.8,5.9,9.5,stone,2);
  box(city,x,6.12,z-1.0,12.3,.34,10.0,roof,2);
  for(const side of [-1,1]){
    box(city,x+side*7.6,.18,z+2.0,4.7,4.1,7.8,stone,2);
    box(city,x+side*7.6,4.33,z+2.0,5.0,.28,8.1,roof,2);
    for(let row=0;row<2;row++) for(let col=-1;col<=1;col++)
      box(city,x+side*7.6+col*1.35,1.35+row*1.35,z-2.0, .78,.88,.07,glassBlue,3);
  }
  for(let col=-2;col<=2;col++){
    box(city,x+col*1.8,2.1,z-5.78,1.08,1.45,.08,glassBlue,3);
    box(city,x+col*1.8,3.95,z-5.78,1.08,1.12,.08,glassBlue,3);
  }
  // Avlu, bayrak direği ve açık hava çalışma alanı.
  plane(city,x,z+9.3,16,3.4,.092,rgb(191,187,166),1);
  box(city,x-8,.12,z+8.0,.16,5.1,.16,metal,2);
  box(city,x-6.95,4.4,z+8.0,2.0,.8,.08,red,5);
  for(const dx of [-5.5,5.5]){
    box(city,x+dx,.18,z+9.3,2.2,.32,1.0,woodColor(),1);
    box(city,x+dx,.35,z+8.85,2.2,.12,.12,woodColor(),1);
  }
  box(city,x,3.0,z-6.1,4.4,.20,.13,gold,5);
}

function buildStadium(){
  const x=stadiumSpot.x,z=stadiumSpot.z;
  const seatA=rgb(42,104,155),seatB=rgb(177,67,69),field=rgb(48,126,68),metal=rgb(68,87,99);
  const white=rgb(239,242,224),night=rgb(22,42,60),net=rgb(211,224,226);
  const line=.255;
  plane(city,x,z,58,68,.075,rgb(125,132,124),1);
  // Old Bosphorus-facing stadium placement remains unchanged; only pitch/stadium detailing is improved.
  for(const side of [-1,1]){
    for(let row=0;row<8;row++){
      const sx=x+side*(18.3+row*1.05),seatY=.26+row*.31;
      box(city,sx,.12+row*.30,z,.96,.16,39.5,concrete,1);
      for(let slot=0;slot<15;slot++){
        if(slot===7) continue;
        const sz=z-18.9+slot*2.70,col=(slot+row)%2?seatA:seatB;
        box(city,sx,seatY,sz,.82,.39,.78,col,2);
        box(city,sx,seatY+.31,sz+side*.13,.82,.48,.15,col,2);
        for(const arm of [-1,1]) box(city,sx+arm*.37,seatY+.35,sz,.09,.13,.68,white,2);
      }
    }
    const aisleX=x+side*21.9;
    box(city,aisleX,.18,z,1.45,.18,39.0,rgb(128,133,132),1);
    for(const railSide of [-1,1]) box(city,aisleX+railSide*.65,1.05,z,.08,1.7,39.0,metal,2);
    box(city,x+side*27.2,.22,z,1.0,2.2,42.0,metal,2);
    box(city,x+side*27.2,2.46,z,1.05,.16,42.0,white,2);
    box(city,x+side*23.3,8.65,z,7.9,.35,42.0,night,2);
    for(let beam=-18;beam<=18;beam+=6) box(city,x+side*23.3,8.40,z+beam,8.0,.16,.22,metal,2);
  }
  for(const end of [-1,1]){
    for(let row=0;row<5;row++) for(let slot=0;slot<15;slot++){
      if(slot===7) continue;
      const sx=x-17.0+slot*2.43,sz=z+end*(26.3+row*1.03),seatY=.26+row*.29,col=(slot+row)%2?seatA:seatB;
      box(city,sx,.12+row*.28,sz,.78,.14,.80,concrete,1);
      box(city,sx,seatY,sz,.72,.40,.72,col,2);
      box(city,sx,seatY+.31,sz+end*.13,.72,.45,.14,col,2);
    }
    box(city,x,.30,z+end*32.2,34.0,2.0,.95,metal,2);
    for(let slot=-3;slot<=3;slot++) box(city,x+slot*4.1,.35,z+end*30.1,.16,.72,.16,gold,2);
  }
  // 32 x 48 metre pitch with proper markings and alternating mowing strips.
  plane(city,x,z,32.0,48.0,.245,field,1);
  for(let band=0;band<8;band++) plane(city,x,z-21+band*6,31.7,3.0,.252,band%2?rgb(52,132,73):rgb(45,119,65),1);
  plane(city,x,z,.13,47.5,line,white,0);plane(city,x,z,31.7,.13,line,white,0);
  for(const end of [-1,1]){
    plane(city,x,z+end*23.85,31.7,.13,line,white,0);
    plane(city,x,z+end*16.2,16.0,.13,line,white,0);
    plane(city,x,z+end*18.35,16.0,.13,line,white,0);
    plane(city,x-end*8,z+end*19.95,.13,7.8,line,white,0);
    plane(city,x+end*8,z+end*19.95,.13,7.8,line,white,0);
    const gz=z+end*23.9,goalW=7.32,goalH=2.44,goalDepth=2.15;
    // Full-size white goal frame.
    for(const side of [-1,1]) box(city,x+side*goalW/2,goalH/2,gz+end*.35,.16,goalH,.16,white,2);
    box(city,x,goalH,gz+end*.35,goalW+.16,.16,.16,white,2);
    // Net roof, side panels and rear mesh make the goal visible from the stands.
    for(let i=0;i<=12;i++){
      const gx=x-goalW/2+i*goalW/12;
      box(city,gx,goalH/2,gz+end*goalDepth,.035,goalH,.035,net,2);
      box(city,gx,goalH,gz+end*goalDepth/2,.035,.035,goalDepth,net,2);
    }
    for(let j=0;j<=5;j++){
      const gy=.12+j*(goalH-.12)/5;
      box(city,x,gy,gz+end*goalDepth,goalW,.025,.035,net,2);
      box(city,x,gy,gz+end*goalDepth/2,goalW,.025,.035,net,2);
    }
    for(const side of [-1,1]){
      box(city,x+side*goalW/2,goalH/2,gz+end*goalDepth/2,.035,goalH,.035,net,2);
      box(city,x+side*goalW/2,goalH,gz+end*goalDepth/2,.035,.035,goalDepth,net,2);
    }
    // Penalty area and goal area.
    plane(city,x,z+end*12.3,17.0,.12,line,white,0);
    plane(city,x,z+end*12.3,.12,7.8,line,white,0);
    // Corner arcs and flags.
    for(const sx of [-1,1]) for(const sz of [-1,1]){
      const fx=x+sx*15.7,fz=z+sz*23.55;
      box(city,fx,.78,fz,.07,1.5,.07,metal,2);
      box(city,fx+sx*.28,1.30,fz,.58,.38,.045,sz===1?red:blue,5);
      for(let k=0;k<6;k++){
        const a=k*Math.PI/2/6;
        plane(city,x+sx*(15.2+Math.cos(a)*.62),z+sz*(23.25+Math.sin(a)*.62),.16,.16,line,white,0);
      }
    }
  }
  plane(city,x,z,31.7,.13,line,white,0);
  for(let i=0;i<48;i++){const a=i*Math.PI*2/48;plane(city,x+Math.cos(a)*4.5,z+Math.sin(a)*4.5,.19,.19,line,white,0);}
  // Roofed substitutes' benches on both touchlines.
  for(const side of [-1,1]){
    const bx=x+side*17.7,bz=z+1.5;
    box(city,bx,.48,bz,2.5,.16,8.2,metal,2);
    for(let seat=0;seat<7;seat++){
      box(city,bx,.82,bz-3.1+seat*1.03,.76,.38,.80,seat%2?seatA:seatB,2);
      box(city,bx,.98,bz-3.1+seat*1.03,.76,.38,.12,seat%2?seatA:seatB,2);
    }
    for(const end of [-1,1]) box(city,bx,1.95,bz+end*4.05,2.8,.10,.12,metal,2);
    box(city,bx,2.10,bz,2.8,.13,8.8,glass,3);
  }
  // Four floodlight towers and two scoreboards.
  for(const side of [-1,1]) for(const end of [-1,1]){
    const lx=x+side*27.2,lz=z+end*28.0;
    box(city,lx,.1,lz,.42,14.8,.42,metal,2);
    box(city,lx,7.65,lz,1.55,.35,.62,white,5);
    for(let k=0;k<6;k++) box(city,lx+(k-2.5)*.23,7.96,lz,.13,.15,.13,gold,5);
  }
  box(city,x,7.3,z-32.2,13.0,4.4,.78,night,2);
  box(city,x,7.3,z-31.75,12.1,3.65,.10,blue,5);
  box(city,x,9.65,z-32.2,14.0,.24,.84,gold,5);
  box(city,x,7.3,z+32.2,13.0,4.4,.78,night,2);
  box(city,x,7.3,z+31.75,12.1,3.65,.10,blue,5);
  for(const side of [-1,1]){
    box(city,x+side*8.0,.35,z-33.0,5.4,.55,1.1,concrete,2);
    box(city,x+side*8.0,.75,z-33.0,5.4,.15,1.1,white,2);
  }
}

function whiteColor(){return rgb(231,231,215);}

function buildAquarium(){
  const x=aquariumSpot.x,z=aquariumSpot.z;
  const wallTone=rgb(72,117,137),glassTone=rgb(74,160,185),roof=rgb(51,81,97);
  plane(city,x,z,24,23,.075,rgb(159,174,168),1);
  box(city,x,.18,z,15.8,5.2,13.7,wallTone,2);
  box(city,x,5.4,z,16.4,.42,14.2,roof,2);
  // Büyük cam akvaryum cepheleri ve iç mavi havuzlar.
  for(const side of [-1,1]){
    box(city,x+side*7.96,2.45,z,.075,3.15,10.5,glassTone,3);
    for(const dz of [-3.4,0,3.4]) box(city,x+side*8.02,2.45,z+dz,.12,3.3,.15,paint,2);
  }
  box(city,x,2.0,z-6.91,8.6,2.9,.10,glassTone,3);
  box(city,x,1.0,z,8.0,.20,6.3,rgb(42,104,139),3);
  for(let i=0;i<9;i++){
    const fx=x-3.1+(i%5)*1.5,fz=z-2.0+Math.floor(i/5)*2.1;
    box(city,fx,1.45+(i%3)*.22,fz,.42,.16,.19,i%2?gold:rgb(231,148,98),5,(i%2)*.1);
  }
  box(city,x,4.0,z-7.08,5.2,.72,.16,gold,5);
  box(city,x,4.0,z+7.08,5.2,.72,.16,go,5);
}

function buildBotanicalGarden(){
  const x=botanicalSpot.x,z=botanicalSpot.z;
  const glassRoof=rgb(92,153,162),frame=rgb(72,92,93),soil=rgb(99,130,77);
  plane(city,x,z,24,24,.075,rgb(154,172,137),1);
  box(city,x,.18,z,13.6,3.9,15.0,glassRoof,3);
  box(city,x,4.18,z,14.2,.27,15.6,frame,2);
  for(const side of [-1,1]){
    box(city,x+side*6.85,2.0,z,.19,4.1,15.2,frame,2);
    for(let row=0;row<4;row++) box(city,x+side*6.85,1.0+row*.82,z, .25,.10,14.8,paint,5);
  }
  for(let row=-2;row<=2;row++){
    box(city,x,.24,z+row*2.7,1.0,.28,.32,soil,1);
    for(let col=-2;col<=2;col++){
      const px=x+col*2.1,pz=z+row*2.7;
      if(Math.abs(col)+Math.abs(row)<2) continue;
      box(city,px,.26,pz,.36,.9,.36,woodColor(),2);
      box(city,px,1.02,pz,1.45,1.35,1.42,green,1,.25*col);
    }
  }
  box(city,x,2.05,z-7.7,5.6,.76,.13,go,5);
}

function buildCityForest(){
  const x0=forestSpot.x,z0=forestSpot.z;
  const forest=rgb(47,99,57),deep=rgb(31,73,44),trunk=rgb(99,72,49),leaf=rgb(57,116,60);
  plane(city,x0,z0,112,100,.075,forest,1);
  // Geniş yürüyüş yolları, piknik alanı ve daha büyük gölet.
  box(city,x0+7,.15,z0,3.0,.07,78,rgb(190,177,135),1,.10);
  box(city,x0-20,.15,z0+8,40,.07,2.8,rgb(190,177,135),1,-.19);
  box(city,x0+29,.15,z0-17,34,.07,2.4,rgb(190,177,135),1,.22);
  plane(city,x0+26,z0-18,21,15,.205,rgb(39,112,142),3);
  for(const side of [-1,1]){
    box(city,x0+26+side*10.7,.36,z0-18,.16,.64,15.2,woodColor(),2);
    for(let dz=-8;dz<=8;dz+=2.5) box(city,x0+26+side*10.7,.75,z0-18+dz,.13,.13,.13,paint,5);
  }
  // Ağaç yoğunluğu artırıldı; yollar, gölet ve kent arterleri boş bırakılır.
  let planted=0,tries=0;
  while(planted<116&&tries<2500){
    tries++;
    const x=x0-52+rand()*104,z=z0-46+rand()*92;
    if(Math.abs(x-(x0+26))<13&&Math.abs(z-(z0-18))<9) continue;
    if(Math.abs(x-(x0+7))<3.2||Math.abs(x-(x0-20))<2.8||Math.abs(z-(z0+8))<3.0||Math.abs(z-(z0-17))<2.8) continue;
    if(xs.some(road=>Math.abs(x-road)<5.8)||zs.some(road=>Math.abs(z-road)<5.8)) continue;
    const height=3.2+rand()*2.6,spread=1.0+rand()*.9;
    box(city,x,.08,z,.38,height,.38,trunk,2);
    box(city,x,height*.48,z,spread*1.9,height*.62,spread*1.9,rand()<.5?leaf:deep,1,rand()*.45);
    box(city,x,height*.91,z,spread*1.55,height*.60,spread*1.55,rand()<.5?green:leaf,1,rand()*.5);
    box(city,x,height*1.28,z,spread*1.08,height*.46,spread*1.08,deep,1,rand()*.4);
    planted++;
  }
  // Piknik masaları, çocuk oyun alanı ve seyir kulesi.
  for(const dx of [-17,-5,7,19]){
    box(city,x0+dx,.18,z0+34,3.2,.25,1.1,woodColor(),1);
    box(city,x0+dx,.42,z0+33.55,3.2,.16,.14,woodColor(),1);
  }
  const playX=x0-28,playZ=z0+24;
  plane(city,playX,playZ,17,13,.10,rgb(173,148,108),1);
  for(const dx of [-5,5]){
    box(city,playX+dx,.10,playZ,.22,3.6,.22,steel,2);
    box(city,playX+dx,.10,playZ+2.8,2.5,.18,.18,gold,5);
  }
  const tx=x0-39,tz=z0-34;
  for(const dx of [-1,1]) box(city,tx+dx*1.45,.1,tz,.23,6.0,.23,trunk,2);
  for(const dz of [-1,1]) box(city,tx,.1,tz+dz*1.45,2.9,.23,.23,trunk,2);
  box(city,tx,6.05,tz,3.3,.24,3.3,woodColor(),2);
  box(city,tx,7.25,tz,2.3,2.2,2.3,woodColor(),2);
  box(city,tx,8.45,tz,2.8,.22,2.8,deep,1);
  // Üstteki sinyal feneri, yan hikâyenin keşif noktası.
  box(city,tx,9.0,tz,.45,.82,.45,gold,5);
  box(city,tx,9.48,tz,1.18,.14,1.18,blue,5);
  box(city,x0,.1,z0+46,.22,3.6,.22,steel,2);
  box(city,x0,3.0,z0+46,7.0,1.0,.18,green,5);
}
function buildSportCourts(){
  const wood=rgb(164,119,72),courtBlue=rgb(54,107,151),white=rgb(236,236,216),metal=rgb(67,79,88);
  const glassHall=rgb(76,139,158),deepBlue=rgb(34,72,97),warmRed=rgb(135,58,57),roof=rgb(44,62,75),gold=rgb(235,135,42);
  function sportHall(spot,wallColor,accentColor,signColor,signText){
    const x=spot.x,z=spot.z;
    plane(city,x,z,32,28,.055,rgb(133,145,145),1);
    for(const side of [-1,1]){
      box(city,x+side*15.35,0,z,.46,5.6,27.4,wallColor,2);
      box(city,x+side*15.08,4.7,z,.08,1.45,17.0,glassHall,3);
      for(let dz=-10;dz<=10;dz+=5) box(city,x+side*15.0,0,z+dz,.20,5.75,.24,accentColor,2);
      // Three raised spectator tiers along each side.
      for(let row=0;row<3;row++) for(let seat=0;seat<6;seat++){
        const sx=x+side*(12.35+row*.76),sz=z-7.2+seat*2.75;
        box(city,sx,.28+row*.32,sz,.66,.42,1.02,(seat+row)%2?accentColor:metal,2);
        box(city,sx,.47+row*.32,sz-side*.43,.66,.40,.12,(seat+row)%2?accentColor:metal,2);
      }
    }
    for(const end of [-1,1]) for(const side of [-1,1]){
      box(city,x+side*10.95,0,z+end*13.65,8.5,5.6,.46,wallColor,2);
      box(city,x+side*10.95,4.7,z+end*13.38,8.4,1.45,.08,glassHall,3);
    }
    for(let dz=-11;dz<=11;dz+=5.5){
      box(city,x,6.15,z+dz,31.0,.22,.34,roof,2);
      for(const side of [-1,1]) box(city,x+side*14.0,5.95,z+dz,.24,.55,.24,accentColor,2);
    }
    for(let dx=-8;dx<=8;dx+=4) box(city,x+dx,6.45,z,.18,.22,26.0,metal,2);
    box(city,x,4.45,z+14.15,10.0,1.15,.28,signColor,5);
    box(city,x,4.43,z+14.0,8.8,.20,.09,white,5);
    for(const side of [-1,1]){
      box(city,x+side*5.0,.14,z+16.2,.20,3.2,.20,metal,2);
      box(city,x+side*5.0,3.38,z+16.2,.72,.20,.72,signColor,5);
    }
    plane(city,x,z+17.6,14,5.5,.07,rgb(154,160,151),1);
  }
  // VOLLEYBALL: 18 x 9 metre playable court; net is centred at z=spot.z and runs across x.
  let x=volleyballSpot.x,z=volleyballSpot.z;
  sportHall(volleyballSpot,deepBlue,rgb(69,124,156),rgb(67,177,191),"VOLEYBOL");
  plane(city,x,z,22,19,.09,courtBlue,1);
  plane(city,x,z,.13,18.2,.105,white,0);plane(city,x,z,21.2,.13,.105,white,0);
  for(const end of [-1,1]) plane(city,x,z+end*8.2,21.2,.12,.105,white,0);
  for(const side of [-1,1]){
    plane(city,x+side*3.0,z, .12,18.0,.105,white,0);
  }
  // Antennae/poles sit at the two sidelines. Net spans the complete width at the centre line.
  for(const side of [-1,1]){
    box(city,x+side*10.55,1.35,z,.16,2.75,.16,metal,2);
    box(city,x+side*10.55,2.77,z,.26,.10,.26,gold,5);
    box(city,x+side*10.55,1.72,z,.12,1.78,.12,white,5);
  }
  box(city,x,2.52,z,21.15,.11,.12,white,5);
  box(city,x,.53,z,21.15,.09,.10,white,5);
  for(let i=0;i<=42;i++){
    const nx=x-10.5+i*.5;
    box(city,nx,1.51,z,.026,1.95,.026,i%2?white:rgb(190,211,216),5);
  }
  for(let j=0;j<=4;j++) box(city,x, .58+j*.48,z,21.0,.022,.028,white,5);
  // Referee tower and chair beyond the sideline.
  box(city,x-12.0,.85,z-1.6,.75,1.7,.75,woodColor(),2);
  box(city,x-12.0,1.85,z-1.6,.9,.14,.9,metal,2);
  box(city,x-12.0,2.55,z-1.6,.12,1.45,.12,metal,2);
  box(city,x-12.0,3.24,z-1.6,.95,.12,.9,glass,3);
  box(city,x,5.4,z-12.8,8.0,1.1,.24,deepBlue,5);
  box(city,x+14.95,4.0,z,1.0,2.0,5.2,roof,2);
  box(city,x+14.36,4.1,z,.08,1.0,3.6,rgb(58,201,190),5);

  // BASKETBALL: 22 x 19 metre hardwood court with endline hoops at z +/- 8.2.
  x=basketballSpot.x;z=basketballSpot.z;
  sportHall(basketballSpot,warmRed,rgb(190,106,73),rgb(224,145,71),"BASKETBOL");
  plane(city,x,z,22,19,.09,wood,1);
  plane(city,x,z,.13,18.2,.105,white,0);plane(city,x,z,21.2,.13,.105,white,0);
  for(const end of [-1,1]){
    const baseline=z+end*8.2;
    plane(city,x,baseline,21.2,.12,.105,white,0);
    // Painted key / rebound zone.
    plane(city,x,baseline-end*2.85,4.9,5.55,.101,rgb(179,104,62),1);
    plane(city,x,baseline-end*2.85,4.9,.10,.105,white,0);
    plane(city,x-2.45,baseline-end*2.85,.10,5.55,.105,white,0);
    plane(city,x+2.45,baseline-end*2.85,.10,5.55,.105,white,0);
    plane(city,x,baseline-end*5.62,4.9,.10,.105,white,0);
    // Three-point arc: short bright floor segments, beyond the key.
    for(let i=0;i<=36;i++){
      const a=(-1.12+i*(2.24/36));
      const px=x+Math.sin(a)*8.7,pz=baseline-end*(Math.cos(a)*8.7);
      plane(city,px,pz,.23,.23,.108,white,0);
    }
    // Backboard is on the endline, rim extends back into the court.
    const boardZ=baseline+end*.10,rimZ=baseline-end*.82;
    box(city,x,3.38,boardZ,1.86,1.08,.12,glass,3);
    box(city,x,3.38,boardZ-end*.071,1.56,.78,.035,white,5);
    box(city,x,3.38,boardZ-end*.095, .70,.43,.025,red,5);
    for(const side of [-1,1]){
      box(city,x+side*.35,3.38,boardZ-end*.11,.055,.43,.025,red,5);
    }
    box(city,x,3.155,rimZ,1.1,.07,.07,gold,5);
    // Orange rim ring made from 12 short curved segments.
    for(let i=0;i<12;i++){
      const a=i*Math.PI*2/12,b=(i+1)*Math.PI*2/12;
      muscleSegment(city,[x+Math.cos(a)*.63,3.12,rimZ+Math.sin(a)*.34],
        [x+Math.cos(b)*.63,3.12,rimZ+Math.sin(b)*.34],.045,.045,gold);
      muscleSegment(city,[x+Math.cos(a)*.50,3.10,rimZ+Math.sin(a)*.27],
        [x+Math.cos(b)*.50,2.50,rimZ+Math.sin(b)*.27],.018,.018,white);
    }
    box(city,x,2.48,rimZ,.05,.04,.05,white,5);
    // Backboard pole/support.
    box(city,x,1.80,baseline+end*.93,.16,2.85,.16,metal,2);
    box(city,x,2.78,baseline+end*.58,.16,.16,1.0,metal,2);
    // Rebound semicircle / free-throw arc.
    for(let i=0;i<=24;i++){
      const a=Math.PI+(i/24)*Math.PI;
      plane(city,x+Math.cos(a)*3.0,baseline-end*5.55+Math.sin(a)*3.0,.22,.22,.108,white,0);
    }
  }
  plane(city,x,z,.13,18.2,.11,white,0);
  for(let i=0;i<40;i++){
    const a=i*Math.PI*2/40;
    plane(city,x+Math.cos(a)*1.8,z+Math.sin(a)*1.8,.20,.20,.112,white,0);
  }
  box(city,x,4.0,z-13.3,8.5,1.25,.22,roof,2);
  box(city,x,4.0,z-13.15,7.7,.75,.08,rgb(235,170,77),5);
}

function buildFerryDocks(){
  for(const dock of ferryDocks){
    const inward=dock.z>0?-1:1;
    box(city,dock.x,.07,dock.z+inward*4.0,3.2,.18,15.5,woodColor(),2);
    box(city,dock.x,.42,dock.z+inward*4.0,3.0,.13,15.2,woodColor(),2);
    for(const side of [-1,1]){
      box(city,dock.x+side*1.45,.36,dock.z+inward*4.0,.13,.62,15.0,steel,2);
      for(let step=0;step<5;step++) box(city,dock.x+side*1.45,.88,dock.z+inward*(step*2.0),.18,.12,.18,gold,5);
    }
    box(city,dock.x,1.42,dock.z+inward*1.2,2.4,1.0,.22,teal,8);
    box(city,dock.x,2.02,dock.z+inward*1.2,2.0,.13,.17,gold,5);
  }
}

function buildBank(){
  const facade=rgb(79,111,126),accent=rgb(225,185,87);
  bankRoom=building(bankSpot.x,bankSpot.z,15.5,18.0,6.2,facade,true);
  box(city,bankSpot.x,3.45,bankSpot.z-8.95,8.4,.42,.22,accent,5);
  box(city,bankSpot.x,3.45,bankSpot.z-8.78,7.4,.20,.08,blue,5);
  for(const side of [-1,1]){
    box(city,bankSpot.x+side*6.3,.15,bankSpot.z-8.9,.5,3.0,.5,accent,2);
    box(city,bankSpot.x+side*6.3,3.18,bankSpot.z-8.9,.75,.18,.75,whiteColor(),5);
  }
  const bankIndex=interiors.indexOf(bankRoom);
  if(bankIndex>=0) interiors.splice(bankIndex,1);
}
function buildGasStation(){
  const x=gasStationSpot.x,z=gasStationSpot.z;
  const white=rgb(225,230,226),accent=rgb(40,128,166),pump=rgb(231,234,226);
  plane(city,x,z,9.7,8.0,.085,concrete,1);
  plane(city,x,z+.25,8.35,6.5,.115,asphalt,1);
  for(const side of [-1,1]){
    box(city,x+side*3.65,.16,z-1.6,.18,3.15,.18,steel,2);
    box(city,x+side*3.65,1.82,z-1.6,.43,.16,.43,accent,5);
  }
  box(city,x,2.92,z-1.6,8.0,.24,5.9,white,2);
  box(city,x,3.06,z-1.6,7.35,.09,5.30,accent,5);
  for(const side of [-1,1]){
    const px=x+side*1.65;
    box(city,px,.78,z+1.0,.70,1.45,.62,pump,2);
    box(city,px,1.05,z+.68,.42,.32,.06,glass,5);
    box(city,px+side*.34,.95,z+1.22,.10,.78,.10,steel,2);
    box(city,px,1.52,z+1.0,.08,.32,.08,steel,2);
    box(city,px,1.72,z+1.0,.36,.10,.28,go,5);
  }
  box(city,x,2.28,z-4.78,4.4,.34,.18,steel,2);
  box(city,x,2.34,z-4.64,4.0,.20,.06,go,5);
}
function pineTree(x,z,height=6.4,variant=0){
  const bark=rgb(103,75,50),leafA=variant%2?rgb(30,91,66):rgb(36,105,73),leafB=rgb(45,126,84),leafC=rgb(27,78,60);
  box(city,x,.10,z,.34,height*.44,.34,bark,2);
  const tiers=4;
  for(let i=0;i<tiers;i++){
    const y=height*(.31+i*.17),size=2.85-i*.43;
    box(city,x,y,z,size,height*.36,size,i%2?leafB:leafA,1,(variant%3)*.08);
  }
  box(city,x,height*.98,z,1.0,height*.30,1.0,leafC,1);
}
function picnicBench(x,z,a=0){
  box(city,x,.48,z,2.25,.16,.48,woodColor(),1,a);
  box(city,x,.79,z-.18*Math.cos(a),2.25,.48,.14,woodColor(),1,a);
  for(const side of [-1,1]) box(city,x+side*.86*Math.cos(a),.22,z-side*.86*Math.sin(a),.12,.50,.12,steel,2,a);
}
function buildAppleStore(){
  const x=appleStoreSpot.x,z=appleStoreSpot.z,w=18,d=15,front=z-d/2,back=z+d/2;
  const shell=rgb(225,231,233),frame=rgb(83,105,116),glassTone=rgb(100,167,190),wood=rgb(154,164,165);
  plane(city,x,z,w+2,d+2,.075,rgb(143,151,151),1);
  // Clean white showroom with a wide open entrance and full-height glass frontage.
  box(city,x-w/2+.18,0,z,.36,4.0,d,shell,2);
  box(city,x+w/2-.18,0,z,.36,4.0,d,shell,2);
  box(city,x,0,back,w,4.0,.36,shell,2);
  box(city,x-w/2+.18,0,front,.36,4.0,.36,shell,2);
  box(city,x+w/2-.18,0,front,.36,4.0,.36,shell,2);
  box(city,x,4.12,z,w+.35,.26,d+.35,frame,2);
  box(city,x,4.02,front-.22,8.4,.58,.17,shell,5);
  box(city,x,3.99,front-.325,6.6,.10,.05,blue,5);
  oval(city,x,4.28,front-.40,.42,.34,.055,rgb(48,55,62),0);
  box(city,x+.17,4.62,front-.40,.09,.20,.06,rgb(48,55,62),5,-.38);
  for(const side of [-1,1]) box(city,x+side*5.0,0,front-.03,3.1,3.8,.10,glassTone,3);
  for(let row=0;row<2;row++) for(let col=-1;col<=1;col++){
    const sx=x+col*4.1,sz=z+2.8-row*5.0;
    box(city,sx,.84,sz,2.4,.16,1.25,wood,1);
    box(city,sx,1.03,sz,1.85,.07,.88,glassTone,3);
    box(city,sx,1.22,sz,1.28,.06,.65,steel,2);
    box(city,sx,1.34,sz,1.14,.055,.56,blue,5);
  }
  for(const side of [-1,1]){
    box(city,x+side*7.1,.46,z+5.1,.16,.75,.16,frame,2);
    box(city,x+side*7.1,.88,z+5.1,.68,.10,.68,gold,5);
  }
}
function buildPicnicDistrict(){
  const x=picnicSpot.x,z=picnicSpot.z,grass=rgb(61,119,70),path=rgb(197,183,145);
  plane(city,x,z,27,25,.075,grass,1);
  plane(city,x,z,2.5,22,.12,path,1);
  plane(city,x,z,22,1.8,.125,path,1);
  // Six picnic tables with paired benches.
  for(const dx of [-8,0,8]) for(const dz of [-6,6]){
    box(city,x+dx,.88,z+dz,2.7,.16,1.3,woodColor(),1);
    for(const side of [-1,1]){
      box(city,x+dx,.47,z+dz+side*1.15,2.5,.16,.38,woodColor(),1);
      for(const edge of [-.92,.92]) box(city,x+dx+edge,.25,z+dz+side*1.15,.12,.48,.12,steel,2);
    }
  }
  // Open-sided wooden gazebo.
  const gx=x+9,gz=z-8;
  for(const sx of [-1,1]) for(const sz of [-1,1]) box(city,gx+sx*2.45,0,gz+sz*2.15,.20,3.1,.20,woodColor(),2);
  box(city,gx,3.16,gz,5.35,.20,4.9,woodColor(),2);
  box(city,gx,3.72,gz,5.9,.32,5.4,rgb(105,74,48),2,.03);
  for(const side of [-1,1]) picnicBench(gx+side*3.7,gz+2.5,side*.03);
  // Evergreen trees frame the park and leave the walking paths clear.
  const trees=[[-11,-10],[-11,10],[-5,-10],[-5,10],[2,-10],[2,10],[11,-10],[11,10],[-12,0],[12,0]];
  trees.forEach(([dx,dz],i)=>pineTree(x+dx,z+dz,5.2+(i%3)*.55,i));
  for(const dx of [-9,9]){
    box(city,x+dx,.12,z-1.8,.18,2.8,.18,steel,2);
    box(city,x+dx,2.95,z-1.8,.65,.20,.65,gold,5);
  }
}
function buildMetroStation(){
  const x=metroEntrance.x,z=metroEntrance.z;
  const stone=rgb(73,91,103),tile=rgb(88,112,125),accent=rgb(47,158,190),glassTone=rgb(74,160,185),steelTone=rgb(75,87,95);
  // Surface plaza and elevator pavilion.
  plane(city,x,z,17,17,.078,rgb(142,153,154),1);
  plane(city,x,z,4.8,4.8,.105,accent,5);
  for(const side of [-1,1]){
    box(city,x+side*2.8,0,z,.22,2.9,.22,steelTone,2);
    box(city,x+side*2.8,2.95,z,.42,.18,.42,accent,5);
    box(city,x,2.95,z+side*2.8,5.8,.18,.22,steelTone,2);
  }
  box(city,x,3.08,z,5.9,.18,5.9,stone,2);
  box(city,x,3.22,z,4.7,.08,4.7,accent,5);
  box(city,x,2.78,z-3.02,4.3,.54,.16,accent,5);
  box(city,x-.40,2.84,z-3.12,.16,.30,.08,rgb(238,248,250),5);
  box(city,x,2.84,z-3.12,.16,.30,.08,rgb(238,248,250),5);
  box(city,x+.40,2.84,z-3.12,.16,.30,.08,rgb(238,248,250),5);
  // Underground concourse at floorY=-12.0. Doors stay clear in the middle for elevator travel.
  const floor=metroUnderground.floor;
  plane(city,x,z,22,30,floor,tile,1);
  box(city,x-10,floor,z,.42,4.9,30,stone,2);
  box(city,x+10,floor,z,.42,4.9,30,stone,2);
  box(city,x,floor,z+14,20,4.9,.42,stone,2);
  box(city,x-6.3,floor,z-14,7.4,4.9,.42,stone,2);
  box(city,x+6.3,floor,z-14,7.4,4.9,.42,stone,2);
  // A short underground tunnel continues from the far platform; it stays fully enclosed.
  plane(city,x,z-35,11.0,42.0,floor,tile,1);
  box(city,x-5.5,floor,z-35,.42,4.9,42.0,stone,2);
  box(city,x+5.5,floor,z-35,.42,4.9,42.0,stone,2);
  box(city,x,floor,z-56,11.0,4.9,.42,stone,2);
  box(city,x,floor+5.05,z-35,11.0,.30,42.0,steelTone,2);
  for(let at=-18;at>=-50;at-=8){
    box(city,x,floor+3.95,z+at,1.2,.16,.22,accent,5);
    box(city,x-4.3,floor+3.8,z+at,.20,.14,.20,gold,5);
    box(city,x+4.3,floor+3.8,z+at,.20,.14,.20,gold,5);
  }
  // Roof panels leave a clear 3.6 x 3.6 m elevator shaft in the middle.
  box(city,x-5.9,floor+5.05,z,8.2,.30,30.2,steelTone,2);
  box(city,x+5.9,floor+5.05,z,8.2,.30,30.2,steelTone,2);
  box(city,x,floor+5.05,z-9.4,3.6,.30,11.2,steelTone,2);
  box(city,x,floor+5.05,z+9.4,3.6,.30,11.2,steelTone,2);
  // Transparent shaft rails connect the surface pavilion to the underground platform.
  for(const side of [-1,1]){
    box(city,x+side*1.82,floor,z,.12,12.0,3.6,glassTone,3);
    box(city,x,floor,z+side*1.82,3.6,12.0,.12,glassTone,3);
  }
  for(const side of [-1,1]){
    plane(city,x+side*7.1,z,1.5,25,floor+.035,accent,5);
    for(let at=-10;at<=10;at+=5){
      box(city,x+side*8.0,floor+3.15,z+at,.14,.16,.14,gold,5);
    }
  }
  // Platform edge, rails and stylised train cabin.
  plane(city,x-3.8,z+5,5.0,22,floor+.04,rgb(123,137,144),1);
  plane(city,x-5.8,z+5,.22,22,floor+.07,gold,5);
  for(const at of [-9,-5,-1,3,7,11]){
    box(city,x+2.0,floor+.10,z+at,.12,.16,.12,steelTone,2);
    box(city,x+4.8,floor+.10,z+at,.12,.16,.12,steelTone,2);
  }
  // Train carriages are rendered dynamically to avoid duplicating static geometry.
  // Signage and benches on the far platform.
  for(const side of [-1,1]){
    box(city,x+side*7.0,floor+1.22,z-7,2.2,.18,.62,woodColor(),1);
    box(city,x+side*7.0,floor+1.56,z-7,2.2,.48,.14,woodColor(),2);
  }
  box(city,x,floor+3.8,z-12,7.4,.56,.20,accent,5);
}
function buildRamadanDecor(){
  const x=mosque.x,z=mosque.z;
  const warm=rgb(255,197,91),deep=rgb(38,68,85),dark=rgb(28,45,61);
  // Crescent and star above the mosque courtyard.
  oval(city,x-3.8,7.6,z-.5,.92,.92,.18,warm,0);
  oval(city,x-3.35,7.75,z-.38,.76,.83,.20,deep,0);
  box(city,x-1.7,8.2,z-.45,.20,.95,.20,warm,5,.78);
  box(city,x-1.7,8.2,z-.45,.95,.20,.20,warm,5,.78);
  // Warm lantern strings over the courtyard and picnic tables.
  for(const side of [-1,1]){
    const laneX=x+side*7.5;
    box(city,laneX,5.0,z, .10,.10,19,dark,2);
    for(let dz=-8;dz<=8;dz+=4){
      box(city,laneX,4.28,z+dz,.24,.42,.24,warm,5);
      box(city,laneX,4.02,z+dz,.13,.10,.13,gold,5);
    }
  }
  // Iftar tables and a small seasonal market stall.
  for(let i=-1;i<=1;i++){
    const tx=x+i*4.4,tz=z+10.5;
    box(city,tx,.78,tz,3.1,.16,1.25,woodColor(),1);
    for(let cup=0;cup<4;cup++) box(city,tx-1.1+cup*.72,.96,tz,.16,.22,.16,cup%2?rgb(220,111,75):warm,5);
  }
  box(city,x,2.1,z+15.4,5.8,3.8,.35,dark,2);
  box(city,x,3.55,z+15.2,6.2,.18,.55,warm,5);
}
function buildExpansionDistrict(){
  buildAppleStore();
  buildPicnicDistrict();
  buildMetroStation();
  buildRamadanDecor();
}

function buildNeonWorldLandmarks(){
  // Bowling: compact coastal recreation building with visible lanes and pins.
  {
    const x=bowlingSpot.x,z=bowlingSpot.z,wallTone=rgb(48,65,82),accent=rgb(235,91,135);
    plane(city,x,z,25,20,.075,concrete,1);
    box(city,x,2.0,z,21,4.0,16,wallTone,2);
    box(city,x,4.15,z,22,.28,17,accent,5);
    box(city,x,2.35,z-8.08,12,2.9,.12,glass,3);
    box(city,x,3.9,z,23,.18,18,steel,2);
    for(let lane=0;lane<5;lane++){
      const lx=x-8+lane*4;
      plane(city,lx,z+1.0,2.7,10.5,.18,lane%2?rgb(119,91,67):rgb(145,111,78),1);
      for(let pin=0;pin<3;pin++){
        const pz=z-4.6+pin*.82;
        box(city,lx,.48,pz,.18,.72,.18,white,2);
        oval(city,lx,.86,pz,.15,.12,.15,red,0);
      }
    }
    box(city,x,4.7,z-8.35,9,.5,.18,gold,5);
  }
  // Arcade: colorful arcade hall, machine cabinets visible through the front.
  {
    const x=arcadeSpot.x,z=arcadeSpot.z,accent=rgb(73,210,205);
    plane(city,x,z,23,19,.075,concrete,1);
    box(city,x,2.05,z,19.4,4.1,15.2,rgb(33,48,68),2);
    box(city,x,4.2,z,20,.24,15.8,accent,5);
    box(city,x,2.0,z-7.72,13.2,2.7,.14,glass,3);
    for(let i=0;i<5;i++){
      const px=x-7.2+i*3.6;
      box(city,px,1.05,z-5.8,1.55,1.75,.72,[rgb(210,69,96),rgb(58,139,190),rgb(120,83,185),rgb(52,166,126),rgb(218,157,57)][i],2);
      box(city,px,1.62,z-6.19,1.18,.66,.07,rgb(58,211,225),5);
      box(city,px,2.08,z-5.56,.52,.09,.22,gold,5);
    }
    box(city,x,4.65,z-7.95,10,.48,.18,gold,5);
  }
  // Construction land: staged tower is drawn dynamically as the player invests.
  {
    const x=constructionSpot.x,z=constructionSpot.z;
    plane(city,x,z,30,25,.08,rgb(134,128,111),1);
    for(let dx=-12;dx<=12;dx+=4) box(city,x+dx,.3,z+10,.55,.6,.55,steel,2);
    for(let dx=-12;dx<=12;dx+=4) box(city,x+dx,.62,z+10,.72,.14,.72,gold,5);
    box(city,x,0.15,z,24,.18,18,rgb(92,101,105),1);
  }
  // Small secret island beyond the eastern shore, reachable by boat.
  {
    const x=islandSpot.x,z=islandSpot.z;
    plane(city,x,z,48,39,-.10,rgb(197,181,137),1);
    plane(city,x-1.5,z+1.0,31,25,.04,rgb(70,119,73),1);
    for(const [dx,dz,h] of [[-15,-9,4.8],[-10,10,5.5],[9,-8,4.4],[15,8,5.2]]){
      box(city,x+dx,.08,z+dz,.42,h,.42,woodColor(),2);
      box(city,x+dx,h*.67,z+dz,3.0,2.4,3.0,green,1,.25);
      box(city,x+dx,h*1.03,z+dz,2.2,1.9,2.2,rgb(49,105,59),1,.16);
    }
    for(let i=0;i<8;i++){
      const a=i*Math.PI/4;
      box(city,x+Math.cos(a)*20,.5,z+Math.sin(a)*16,2.3,1.1,2.0,rgb(102,105,102),2,a);
    }
    // Old beacon/ruins give the island a clear landmark silhouette.
    box(city,x+2,.1,z-2,4.8,.3,4.8,concrete,1);
    box(city,x+2,2.5,z-2,1.25,5.0,1.25,rgb(181,174,153),2);
    box(city,x+2,5.15,z-2,2.0,.35,2.0,gold,5);
    box(city,x+2,5.75,z-2,.42,.9,.42,blue,5);
  }
  // A second tiny offshore islet with coral-colored rock formations.
  {
    const x=coralSpot.x,z=coralSpot.z;
    plane(city,x,z,30,24,-.11,rgb(205,190,151),1);
    plane(city,x,z,19,15,.035,rgb(76,132,89),1);
    for(let i=0;i<7;i++){
      const a=i*Math.PI*2/7;
      box(city,x+Math.cos(a)*10,.65,z+Math.sin(a)*7,2.6,1.25,2.2,
        i%2?rgb(167,116,104):rgb(184,137,113),2,a);
    }
    for(const [dx,dz] of [[-4,-3],[5,2]]){
      box(city,x+dx,.1,z+dz,.36,3.2,.36,woodColor(),2);
      box(city,x+dx,2.6,z+dz,2.2,1.8,2.2,green,1,.35);
    }
  }
}

function buildExtraLandmarks(){
  buildGasStation();
  buildBank();
  buildFerryDocks();
  buildMarina();
  buildUniversity();
  buildStadium();
  buildSportCourts();
  buildAquarium();
  buildBotanicalGarden();
  buildCityForest();
  buildExpansionDistrict();
  buildNeonWorldLandmarks();
  // Ana sahil boyunca oturma cepleri, seyir noktaları ve aydınlatmalar.
  for(const side of [-1,1]){
    for(let x=cityBounds.west+34;x<cityBounds.east-14;x+=58){
      if(bridges.some(b=>Math.abs(x-b)<10)) continue;
      box(city,x,.15,side*14.3,4.2,.20,1.15,woodColor(),1);
      box(city,x,.52,side*14.3,4.2,.13,.13,woodColor(),1);
      box(city,x+2.8,.10,side*14.5,.12,3.0,.12,steel,2);
      box(city,x+2.8,3.05,side*14.5,.50,.20,.50,gold,5);
    }
  }
}

function buildCoastalDistrict(){
  const zMid=(coastAccess.south+coastAccess.north)/2;
  const zSpan=coastAccess.north-coastAccess.south;
  const shore=coastAccess.shore;
  const sand=rgb(218,198,154),wetSand=rgb(167,160,130),sea=rgb(38,112,148);
  const board=rgb(126,88,57),rail=rgb(104,119,119),leaf=rgb(53,127,79);

  // Geniş, yürünebilir kumsal ve kıyı çizgisinin hemen ötesinde ufka uzanan deniz.
  plane(city,(coastAccess.beachStart+shore)/2,zMid,shore-coastAccess.beachStart,zSpan,.035,sand,1);
  plane(city,shore-2.45,zMid,4.9,zSpan,.052,wetSand,1);
  plane(city,shore+504.5,zMid,1000,520,-.56,sea,3);
  plane(city,shore+2.35,zMid,4.8,zSpan,-.485,rgb(100,169,183),3);

  // Kıyı boyunca ahşap yürüyüş yolu; banklar ve sıcak ışıklı lambalar.
  plane(city,coastAccess.beachStart+14,zMid,7.2,zSpan-13,.085,board,1);
  for(let z=coastAccess.south+12;z<coastAccess.north-7;z+=19){
    box(city,coastAccess.beachStart+17.1,.22,z,.15,.45,.15,rail,2);
    box(city,coastAccess.beachStart+10.9,.22,z,.15,.45,.15,rail,2);
    if(Math.floor(z)%2===0){
      const bx=coastAccess.beachStart+19.5;
      box(city,bx,.37,z,1.65,.19,.52,board,1);
      box(city,bx,.72,z-.20,1.65,.48,.13,board,1);
    }
  }
  for(let z=coastAccess.south+19;z<coastAccess.north-9;z+=38){
    const x=coastAccess.beachStart+9.4;
    box(city,x,.04,z,.17,3.7,.17,steel,2);
    box(city,x,3.52,z,.72,.16,.48,steel,2);
    oval(city,x,3.43,z,.24,.07,.18,rgb(255,222,160),0);
  }

  // Şemsiyeler, şezlonglar ve palmiye benzeri kıyı ağaçları.
  const umbrellaColors=[rgb(205,75,71),rgb(65,137,166),rgb(230,190,105),rgb(119,91,157)];
  for(let i=0;i<8;i++){
    const x=coastAccess.beachStart+43+(i%2)*34;
    const z=coastAccess.south+17+Math.floor(i/2)*42;
    const color=umbrellaColors[i%umbrellaColors.length];
    box(city,x,.18,z,.13,2.65,.13,steel,2);
    oval(city,x,2.82,z,1.55,.19,1.32,color,0);
    box(city,x-2.0,.20,z+2.25,1.45,.18,.58,board,1,.10);
    box(city,x+1.9,.20,z+2.25,1.45,.18,.58,board,1,-.10);
  }
  for(let i=0;i<4;i++){
    const x=coastAccess.beachStart+27,z=coastAccess.south+28+i*49;
    box(city,x,.05,z,.34,4.2,.34,woodColor(),1,.06);
    for(let k=0;k<4;k++){
      const a=k*Math.PI/2;
      oval(city,x+Math.cos(a)*.72,4.12,z+Math.sin(a)*.72,1.23,.18,.48,leaf,a);
    }
  }

  // İki açık sahil köşkü: küçük kafe ve deniz manzaralı dinlenme noktası.
  function coastPavilion(x,z,accent){
    plane(city,x,z,18,13,.075,concrete,1);
    for(const dx of [-7.4,7.4]) for(const dz of [-5.1,5.1])
      box(city,x+dx,1.42,z+dz,.38,2.85,.38,steel,2);
    box(city,x,1.55,z-5.02,14.4,2.65,.19,glass,3);
    box(city,x,3.12,z,19,.43,14,accent,2);
    box(city,x,3.39,z,19.4,.13,14.4,board,1);
    box(city,x,1.02,z+5.02,11.5,.20,.44,board,1);
    for(let dx=-4.2;dx<=4.2;dx+=2.1)
      box(city,x+dx,1.75,z-5.16,.08,1.62,.08,steel,2);
  }
  coastPavilion(coastAccess.beachStart+24,coastAccess.south+17,rgb(65,121,132));
  coastPavilion(coastAccess.beachStart+24,coastAccess.north-17,rgb(157,116,78));

  // Deniz feneri: kıyının kuzeydoğu köşesinde uzaktan seçilebilen bir işaret noktası.
  const lx=shore-13,lz=coastAccess.north-13;
  plane(city,lx,lz,12,12,.07,concrete,1);
  box(city,lx,.08,lz,5.0,.22,5.0,concrete,1);
  box(city,lx,7.0,lz,3.1,13.8,3.1,rgb(232,226,207),2);
  for(const y of [2.2,5.6,9.0,12.3]) box(city,lx,y,lz,3.22,.16,3.22,red,2);
  box(city,lx,14.2,lz,3.6,.62,3.6,glass,3);
  box(city,lx,14.65,lz,4.0,.23,4.0,roofColor(),2);
  oval(city,lx,15.55,lz,.43,.28,.43,gold,0);

  // Kısa iskeleler ve korkuluklar; sahile gelen oyuncular denize doğru yürüyebilir.
  for(const z of [coastAccess.south+48,zMid,coastAccess.north-45]){
    plane(city,shore-24,z,47,4.6,.105,board,1);
    for(let x=shore-45;x<=shore-3;x+=7){
      for(const side of [-1,1]) box(city,x,.16,z+side*2.12,.15,.88,.15,rail,2);
    }
    box(city,shore-2.5,.20,z,4.2,.28,5.2,board,1);
  }
}

function buildBorderLandmarks(){
  const stone=rgb(137,151,154),trim=rgb(203,178,121);
  function borderArch(x,z,alongX,accent){
    const offset=alongX?6.0:0,side=alongX?0:5.0;
    for(const sign of [-1,1]){
      box(city,x+sign*offset,.05,z+sign*side,1.05,4.9,1.05,stone,2);
      box(city,x+sign*offset,4.72,z+sign*side,1.42,.25,1.42,trim,5);
    }
    box(city,x,4.92,z,alongX?13.0:1.15,.70,alongX?1.15:11.0,stone,2);
    box(city,x,5.35,z,alongX?8.8:.55,.12,alongX?.30:7.1,accent,5);
    plane(city,x,z,alongX?15.0:8.0,alongX?8.0:15.0,.035,concrete,1);
  }
  // Kuzey/güney seyir girişleri ve batı mahalle kapıları.
  borderArch(-423,258,false,blue);
  borderArch(-423,-258,false,go);
  borderArch(-205,coastAccess.north-1,true,gold);
  borderArch(75,cityBounds.south+8,true,go);
}

const neonRoadworkZones=[
  {x:27,z:-27,r:15,label:"Merkez Kavşak Bakımı"},
  {x:-81,z:135,r:12,label:"Kuzey Mahallesi Yol Çalışması"}
];
function buildCivicRoadworks(){
  const orange=rgb(239,132,43),stripe=rgb(245,218,126),barrier=rgb(66,76,82);
  for(const site of neonRoadworkZones){
    for(let i=0;i<5;i++){
      const x=site.x-5+i*2.5,z=site.z+4.0;
      box(city,x,.34,z,.48,.68,.48,orange,2);
      box(city,x,.70,z,.60,.10,.60,stripe,5);
    }
    box(city,site.x,.62,site.z+5.0,11.6,.20,.35,barrier,2);
    box(city,site.x,.72,site.z+5.0,10.8,.10,.12,stripe,5);
    box(city,site.x,2.05,site.z+5.0,2.0,1.0,.20,orange,2);
    box(city,site.x,2.12,site.z+4.88,1.72,.08,.04,white,5);
  }
}
function buildCivicCafe(){
  const x=27,z=108;plane(city,x,z,13,10,.045,rgb(181,166,137),8);
  box(city,x,1.35,z-4.7,5.8,2.7,.36,rgb(65,115,133),8);
  box(city,x,2.82,z-4.7,5.3,.14,.42,gold,5);
  for(const dx of [-4.2,4.2]){box(city,x+dx,.72,z+1.1,1.45,.15,1.25,woodColor(),8);for(const side of [-1,1])box(city,x+dx+side*.95,.42,z+1.1,.38,.65,.38,teal,8);}
  box(city,x,1.18,z-4.49,2.4,.62,.08,white,5);
}
let neonBakedTreePositions=[];
function buildCity(){
  const center=(cityBounds.west+cityBounds.east)/2, width=cityBounds.east-cityBounds.west;
  const depth=cityBounds.north-9;
  for(const sign of [-1,1]) plane(city,center,sign*(9+depth/2),width+2,depth,-.025,asphalt,1);
  plane(city,center,0,width+2,40.0,-.56,rgb(45,111,139),3);
  for(const [bridgeIndex,x] of bridges.entries()){
    const w=widthsX[xs.indexOf(x)];
    box(city,x,-.25,0,w,.28,39.5,asphalt,1);
    for(const sign of [-1,1]){
      const px=x+sign*(w/2-.18);
      wall(px,0,.34,39.5,1.05,concrete);
      for(let z=-19;z<=19;z+=4) box(city,px,0,z,.43,1.16,.38,steel);
      // Kıyı girişlerinde korkuluk başları ve sıcak renkli aydınlatmalar.
      for(const end of [-1,1]){
        const lampZ=end*17.1;
        box(city,px,.12,lampZ,.18,3.15,.18,steel,2);
        box(city,px,3.22,lampZ,.56,.23,.56,gold,5);
      }
    }
    // Her dördüncü köprüde yüksek kemerli geçiş kapısı.
    if(bridgeIndex%4===0){
      for(const side of [-1,1]){
        const px=x+side*(w/2+.35);
        box(city,px,.10,0,.42,5.15,.48,roofColor(),2);
        box(city,px,5.18,0,.64,.28,.68,gold,5);
      }
      box(city,x,5.24,0,w+1.1,.34,.52,steel,2);
      box(city,x,5.44,0,w*.72,.08,.58,gold,5);
    }
  }
  for(let i=0;i<xs.length;i++) for(let j=0;j<zs.length;j++){
    junction(xs[i],zs[j],widthsX[i],widthsZ[j]);
    if(widthsX[i]<10&&widthsZ[j]<10) continue;
    // Zebra stripes span the asphalt width of each road approach; none are placed on the sidewalks.
    if(i%2===0&&j%3===0) for(const approach of [-1,1]){
      const verticalCrossing=zs[j]+approach*(widthsZ[j]/2+1.65);
      for(let stripe=0;stripe<4;stripe++){
        plane(city,xs[i],verticalCrossing+approach*stripe*.78,widthsX[i]-1.2,.48,.046,paint,1);
      }
      const horizontalCrossing=xs[i]+approach*(widthsX[i]/2+1.65);
      for(let stripe=0;stripe<4;stripe++){
        plane(city,horizontalCrossing+approach*stripe*.78,zs[j],.48,widthsZ[j]-1.2,.046,paint,1);
      }
    }
  }
  for(const x of xs) for(let z=cityBounds.south;z<=cityBounds.north;z+=5){
    if(Math.abs(z)<20&&!bridges.includes(x)) continue;
    if(zs.some(c=>Math.abs(z-c)<widthsZ[zs.indexOf(c)]/2+5)) continue;
    // Double amber center divider and dashed white lane guides.
    plane(city,x-.12,z,.075,2.15,.036,gold,5);plane(city,x+.12,z,.075,2.15,.036,gold,5);
    for(const lane of [-3.0,3.0]) plane(city,x+lane,z,.075,1.3,.036,paint,0);
  }
  for(const z of zs) for(let x=cityBounds.west;x<=cityBounds.east;x+=5){
    if(!xs.some(c=>Math.abs(x-c)<widthsX[xs.indexOf(c)]/2+5)){
      plane(city,x,z,2.15,.075,.036,paint,0);
    }
  }
  const colors=[rgb(170,124,101),rgb(188,183,167),rgb(123,145,152),rgb(149,151,140)];
  for(let i=0;i<xs.length-1;i++) for(let j=0;j<zs.length-1;j++){
    if(zs[j]===-13||(xs[i]===-252&&zs[j]===-189)) continue;
    const left=xs[i]+widthsX[i]/2,right=xs[i+1]-widthsX[i+1]/2;
    const front=zs[j]+widthsZ[j]/2,back=zs[j+1]-widthsZ[j+1]/2;
    const x=(left+right)/2,z=(front+back)/2,w=right-left,d=back-front;
    const reservedLandmark=isLandmarkLot(x,z);
    if(!reservedLandmark) box(city,x,0,z,w,.17,d,concrete,1);
    else continue;
    if(d<8.7||w<8.7||(xs[i]===0&&zs[j]===-81)||
       (xs[i]===-54&&zs[j]===81)||(xs[i]===-144&&zs[j]===13)||
       (xs[i]===-306&&(zs[j]===189||zs[j]===216))) continue;
    if(venues.some(v=>v.column===xs[i]&&v.row===zs[j])) continue;
    if(useExpansionLot(x,z,w,d)) continue;
    if(xs[i]===0&&zs[j]===27){makePark(x,z,w,d);continue;}
    const midpointX=(xs[i]+xs[i+1])/2,midpointZ=(zs[j]+zs[j+1])/2;
    const protectedBlock=openSites.some(([a,b])=>a===midpointX&&b===midpointZ)||(Math.abs(x-42)<.02&&Math.abs(z-68.75)<.02);
    if(!protectedBlock&&(i+j-5)%8===0){
      plane(city,x,z,w-1,d-1,.181,green,1);
      for(const dx of [-2.5,2.5]){
        box(city,x+dx,.17,z,.35,2,.35,rgb(101,74,55));
        box(city,x+dx,1.9,z,2.3,2.3,2.1,green,1,.4);
      }
      continue;
    }
    const cx=(xs[i]+xs[i+1])/2,cz=(zs[j]+zs[j+1])/2;
    // Every generated building has a clear ground-floor entrance and a furnished interior.
    const missionDepotLot=missionDepotSpecs.some(p=>p.lotX===cx&&p.lotZ===cz);
    building(x,z,w-(missionDepotLot?2.8:4.5),d-(missionDepotLot?2.8:4.5),7+rand()*15,colors[Math.floor(rand()*4)],
             openSites.some(([a,b])=>a===cx&&b===cz));
  }
  for(const p of [home,depot]){
    plane(city,p.x,p.z,2.5,.35,.04,go,5);plane(city,p.x,p.z,.35,2.5,.04,go,5);
  }
  makeAirport();
  buildBosphorus();
  buildTrainingDistrict();
  for(const venue of venues) makeVenue(venue);
  buildMosqueExterior();
  buildMysteryCave();
  buildExtraLandmarks();
  // Sahil yürüyüş yolu ve küçük iskeleler
  const sand=rgb(191,174,132),rail=rgb(109,121,119);
  for(const side of [-1,1]){
    plane(city,center,side*21.0,width-10,3.2,.018,sand,1);
    for(let px=cityBounds.west+18;px<cityBounds.east-10;px+=42){
      if(bridges.some(b=>Math.abs(px-b)<8)) continue;
      box(city,px,.12,side*21.0,8.0,.20,1.75,woodColor(),1);
      for(const edge of [-1,1]) box(city,px+edge*3.55,.62,side*21.0,.12,1.0,1.6,rail,2);
    }
  }
  buildStreetLife();
  drawStaticStreetFurniture(city);
  buildCoastalDistrict();
  buildBorderLandmarks();
  buildFrontier();
  buildCityWalls();
  buildRaisedStreets();
  buildCivicRoadworks();
  buildCivicCafe();
  // Ağaç ve aydınlatma direkleri sabittir: bir kez şehir tamponuna aktarılır.
  neonBakedTreePositions=[];
  const treeWood=rgb(110,75,50),treeLeaf=rgb(58,120,70),treeIron=rgb(60,66,74);
  for(const tx of xs) for(const tz of zs){
    const q={x:tx+5.8,z:tz+9};
    if(!clear(q.x,q.z,.6)||roadAt(q)) continue;
    const index=neonBakedTreePositions.length;neonBakedTreePositions.push(q);
    if(index%3===0){
      box(city,q.x,1.6,q.z,.16,3.2,.16,treeIron);
      box(city,q.x,3.3,q.z,.45,.3,.45,rgb(255,210,130),0);
    }else{
      box(city,q.x,.8,q.z,.3,1.6,.3,treeWood);
      box(city,q.x,2,q.z,1.6,1,1.6,treeLeaf,1);
      box(city,q.x,2.8,q.z,1,.8,1,treeLeaf,1);
      if(index%3===2){box(city,q.x+1.5,.45,q.z,.5,.1,1.8,treeWood);box(city,q.x+1.75,.75,q.z,.1,.5,1.8,treeWood);}
    }
  }
  gl.bindBuffer(gl.ARRAY_BUFFER,fixed);
  uploadCitySectors();
}
buildCity();

// Çöp kutuları yalnızca kaldırım kenarlarına, bina/yol geçişlerini kapatmadan dağıtılır.
function scatterRandomBins(target=28){
  const candidates=[];
  for(let i=0;i<xs.length;i++) for(const side of [-1,1]){
    const edge=widthsX[i]/2,walkX=xs[i]+side*(edge+1.08);
    const segments=sidewalkSegments(cityBounds.south+3,cityBounds.north-3,zs,widthsZ);
    for(const [a,b] of segments){
      const samples=Math.max(2,Math.floor((b-a)/13));
      for(let n=0;n<samples;n++) candidates.push({x:walkX+side*1.20,z:a+3+rand()*Math.max(1,b-a-6),axis:"z"});
    }
  }
  for(let j=0;j<zs.length;j++) for(const side of [-1,1]){
    const edge=widthsZ[j]/2,walkZ=zs[j]+side*(edge+1.08);
    const segments=sidewalkSegments(cityBounds.west+3,cityBounds.east-3,xs,widthsX);
    for(const [a,b] of segments){
      const samples=Math.max(2,Math.floor((b-a)/13));
      for(let n=0;n<samples;n++) candidates.push({x:a+3+rand()*Math.max(1,b-a-6),z:walkZ+side*1.20,axis:"x"});
    }
  }
  for(let i=candidates.length-1;i>0;i--){const j=Math.floor(rand()*(i+1));[candidates[i],candidates[j]]=[candidates[j],candidates[i]];}
  const placed=[];
  for(const point of candidates){
    if(placed.length>=target) break;
    if(!clear(point.x,point.z,.38)) continue;
    if(stops.some(stop=>Math.hypot(stop.x-point.x,stop.z-point.z)<4.8)) continue;
    if(streetProps.some(prop=>!prop.broken&&Math.hypot(prop.x-point.x,prop.z-point.z)<prop.radius+1.05)) continue;
    if(placed.some(bin=>Math.hypot(bin.x-point.x,bin.z-point.z)<7.2)) continue;
    placed.push(point);
  }
  for(const point of placed) streetProps.push({kind:"bin",x:point.x,z:point.z,radius:.45,broken:false,axis:point.axis});
  return placed.length;
}
scatterRandomBins(28);
rebuildStreetPropBuckets();

// Şehirdeki üç hazır konut binası artık satın alınabilir güvenli evlerdir.
const homeProperties=[
  {id:"central",label:"Merkez Dairesi",price:450,room:buildingFloors.find(r=>Math.hypot(r.x-(-40.5),r.z-(-40.5))<5)},
  {id:"waterfront",label:"Boğaz Manzaralı Villa",price:1200,room:buildingFloors.find(r=>Math.hypot(r.x-40.5,r.z-40.5)<5)},
  {id:"garden",label:"Kuzey Bahçeli Ev",price:1750,room:buildingFloors.find(r=>Math.hypot(r.x-(-67.5),r.z-67.5)<5)}
].filter(p=>p.room).map(p=>({...p,x:p.room.x,z:p.room.z,entrance:{x:p.room.x,z:p.room.door-2.5}}));
let ownedHomes=[];
const missionDepots=missionDepotSpecs.map(spec=>{
  const room=buildingFloors.find(r=>Math.abs(r.x-spec.lotX)<1.5&&Math.abs(r.z-spec.lotZ)<1.5);
  if(room){room.label=spec.label;room.missionDepot=spec.id;}
  return room;
});
if(missionDepots.some(room=>!room)) throw new Error("Hikâye depoları oluşturulamadı");

function npc(x,z,role,phase=0){
  return {x,z,home:{x,z},role,phase,hp:role==="drone"?58:65,a:0,wait:0,hit:false,walk:0,room:null};
}
const people=[];
const cats=[];
const catHomes=[
  [-54,-54],[27,108],[-144,27],[15,39],[-239,17],[-293,202],
  [-198,27],[-279,202],[-81,-189],[54,-135],[81,135],[-225,135],
  [27,-162],[-306,135],[54,189],[-171,-216],[-333,-162],[-115,189]
];
const catCoats=[
  {body:rgb(177,133,92),light:rgb(216,184,143)},
  {body:rgb(67,62,58),light:rgb(105,98,90)},
  {body:rgb(218,207,187),light:rgb(244,235,218)},
  {body:rgb(174,93,62),light:rgb(213,145,108)},
  {body:rgb(112,111,108),light:rgb(174,171,165)}
];
for(let i=0;i<26;i++){
  const homeSpot=catHomes[i%catHomes.length];let x=homeSpot[0],z=homeSpot[1],found=false;
  for(let attempt=0;attempt<12;attempt++){
    const candidateX=homeSpot[0]+(rand()-.5)*6.4,candidateZ=homeSpot[1]+(rand()-.5)*6.4;
    if(clear(candidateX,candidateZ,.32)){x=candidateX;z=candidateZ;found=true;break;}
  }
  if(!found){x=homeSpot[0];z=homeSpot[1];}
  const coat=catCoats[i%catCoats.length];
  cats.push({x,z,a:rand()*Math.PI*2,phase:rand()*8,walk:0,petUntil:0,fur:coat.body,furLight:coat.light,home:{x,z}});
}
function updateCats(dt){
  for(const c of cats){
    if(c.petUntil>simTime){c.walk=0;continue;}
    c.phase+=dt;c.walk+=dt;
    if(c.walk>2.5+Math.sin(c.phase)*1.2){
      c.a+=Math.sin(c.phase*1.7)*.8;
      const nx=c.x+Math.sin(c.a)*dt*.65,nz=c.z+Math.cos(c.a)*dt*.65;
      if(clear(nx,nz,.30)&&!streetProps.some(prop=>!prop.broken&&Math.hypot(nx-prop.x,nz-prop.z)<prop.radius+.20)){c.x=nx;c.z=nz;}
      if(Math.hypot(c.x-c.home.x,c.z-c.home.z)>5){c.a=Math.atan2(c.home.x-c.x,c.home.z-c.z);}
    }
  }
}
function catMesh(dst,c,t){
  const bob=Math.sin(t*4+c.phase)*.025,co=Math.cos(c.a),si=Math.sin(c.a),x=c.x,z=c.z;
  const fur=c.fur||rgb(177,133,92),light=c.furLight||rgb(190,151,111);
  oval(dst,x,.26+bob,z,.30,.23,.48,fur,c.a);
  oval(dst,x+si*.31,.36+bob,z+co*.31,.23,.20,.23,light,c.a);
  for(const side of [-1,1]){
    box(dst,x+si*.38+side*.11,.55+bob,z+co*.38,.12,.22,.12,light,1,c.a);
    oval(dst,x+si*.43+side*.09,.38+bob,z+co*.43,.035,.035,.035,rgb(35,28,22),0);
  }
  oval(dst,x-si*.42,.25+bob,z-co*.42,.11,.10,.34,fur,c.a);
  for(const side of [-1,1]) box(dst,x+side*.14,.10,z,.09,.20,.10,fur,1,c.a);
}
const bahadir=npc(home.x-2.3,home.z-1.8,"civilian",3.1);
bahadir.job="Bahadır";bahadir.name="Bahadır";bahadir.companion=true;bahadir.companionSlot=0;bahadir.companionMode="follow";
bahadir.outfitColor=rgb(64,130,104);bahadir.hairColor=rgb(45,39,35);people.push(bahadir);
const omer=npc(home.x+2.7,home.z-2.4,"civilian",4.6);
omer.job="Ömer";omer.name="Ömer";omer.companion=true;omer.companionSlot=1;omer.companionMode="follow";
omer.outfitColor=rgb(61,103,158);omer.hairColor=rgb(39,43,53);people.push(omer);
const ramazan=npc(home.x,home.z-3.4,"civilian",3.6);ramazan.job="Ramazan";ramazan.name="Ramazan";ramazan.companion=true;ramazan.companionSlot=2;ramazan.companionMode="follow";
ramazan.outfitColor=rgb(178,72,60);ramazan.hairColor=rgb(40,32,28);people.push(ramazan);
const yaman=npc(home.x+3.3,home.z+1.5,"civilian",5.2);
yaman.job="Yaman";yaman.name="Yaman";yaman.companion=true;yaman.companionSlot=3;yaman.companionMode="follow";
yaman.outfitColor=rgb(32,65,105);yaman.hairColor=rgb(29,26,31);yaman.visualScale=1.06;yaman.hairStyle=1;
people.push(yaman);
const gymCoach=npc(gym.x-3.6,224.5,"civilian",2);
gymCoach.stationary=true;gymCoach.job="Antrenör";
people.push(gymCoach);
for(const x of xs) for(const z of zs){
  const edge=widthsX[xs.indexOf(x)]/2+.62;
  if(clear(x+edge,z+4)) people.push(npc(x+edge,z+4,"civilian",rand()*6));
  if(rand()<.55&&clear(x-edge,z-4)) people.push(npc(x-edge,z-4,rand()<.27?"guard":"civilian",rand()*6));
}
for(const room of interiors){
  if(homeProperties.some(p=>p.room===room)||room===missionDepots[0]) continue;
  for(const sign of [-1,1]){
    const a=npc(room.x+sign*1.8,room.z+2.1,"hostile");a.room=room;people.push(a);
  }
}
let simTime=0; // NPC routines use simulation time while the city is being assembled.
addStreetResidents();
addVenueResidents();
const player={x:home.x,z:home.z,yaw:0,pitch:0,car:null,plane:null,hp:100,cash:500,y:0,vy:0,vx:0,vz:0,walk:0,floorY:0,stair:null};
const colors=[rgb(165,60,54),rgb(48,103,140),rgb(220,209,182),rgb(83,117,91),rgb(124,107,151)];

const vehicleLimits={supra:169,octavia:205,astra:175,insignia:212,sedan:188,sport:166,police:225,tank:480,bus:260,minibus:205,truck:340,boat:130,jetski:95,motorcycle:138};
const ROAD_CARS=Object.freeze({
  tank:{name:"Tank",top:10,boost:12,acceleration:5,brake:16,reverse:4,grip:.94,steering:4.5,coast:1.6,engine:38,npcCruise:6},
  bus:{name:"Otobüs",top:12,boost:13,acceleration:6,brake:20,reverse:4.5,grip:1.10,steering:5.1,coast:2.0,engine:43,npcCruise:7.5},
  minibus:{name:"Minibüs",top:16,boost:19,acceleration:8,brake:24,reverse:5,grip:1.24,steering:7.0,coast:2.2,engine:47,npcCruise:8.2},
  truck:{name:"Tır",top:11.5,boost:13,acceleration:5.2,brake:21,reverse:3.8,grip:1.05,steering:4.2,coast:2.5,engine:50,npcCruise:6.6},
  boat:{name:"Sürat teknesi",top:15.5,boost:18,acceleration:8.2,brake:8,reverse:4.0,grip:1.15,steering:4.8,coast:1.1,engine:56,npcCruise:7},
  jetski:{name:"Jet-ski",top:18,boost:21,acceleration:10,brake:9,reverse:4.5,grip:1.2,steering:6.2,coast:1.0,engine:61,npcCruise:8},
  motorcycle:{name:"Motosiklet",top:25,boost:30,acceleration:15.5,brake:28,reverse:5,grip:1.42,steering:8.8,coast:2.0,engine:46,npcCruise:0},
  sedan:Object.freeze({
    name:"Sedan",top:18.4,boost:22.6,acceleration:10.1,brake:26.5,
    reverse:6.2,grip:1.69,steering:8.0,coast:2.55,engine:52,npcCruise:8.8
  }),
  sport:Object.freeze({
    name:"Spor araba",top:23.5,boost:29.4,acceleration:14.4,brake:30.0,
    reverse:6.9,grip:1.54,steering:6.5,coast:2.15,engine:64,npcCruise:10.0
  }),
  police:Object.freeze({
    name:"Polis arabası",top:20.7,boost:25.1,acceleration:12.6,brake:34.5,
    reverse:6.4,grip:1.83,steering:9.3,coast:2.45,engine:48,npcCruise:9.3
  })
});

function drivingProfile(car){
  return car.patrol?ROAD_CARS.police:car.kind==="supra"?ROAD_CARS.sport:(ROAD_CARS[car.kind]||ROAD_CARS.sedan);
}

function vehicle(x,z,a,index,route=null,point=0,kind=null){
  const model=kind||(index%4===2?"sport":"sedan");
  return {x,z,a,hp:vehicleLimits[model],car:true,color:colors[index%colors.length],route,point,speed:0,bump:0,
          pushX:0,pushZ:0,patrol:false,driver:null,replan:0,fuel:100,
          watercraft:model==="boat"||model==="jetski",kind:model};
}
const cars=[];
for(let i=0;i<xs.length;i++){
  cars.push(vehicle(xs[i]+3.05,-49,0,i));
  cars.push(vehicle(xs[i]-3.05,47,Math.PI,i+2));
}
cars.push(vehicle(6,-25.1,Math.PI/2,0,null,0,"sedan"));
const speedBoat=vehicle(-239,8.2,Math.PI/2,22,null,0,"boat");
speedBoat.color=rgb(229,232,219);speedBoat.watercraft=true;speedBoat.name="Sürat teknesi";cars.push(speedBoat);
const jetSki=vehicle(-239,-8.2,Math.PI/2,23,null,0,"jetski");
jetSki.color=rgb(230,110,63);jetSki.watercraft=true;jetSki.name="Jet-ski";cars.push(jetSki);
function routeTouchesPedestrian(path){
  for(let i=0;i<path.length;i++){const a=path[i],b=path[(i+1)%path.length];const n=Math.max(1,Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])/1.5));for(let j=0;j<=n;j++){const t=j/n;if(inPedestrianZone(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,1.5))return true;}}
  return false;
}
const loops=[
  [[-54,-54],[27,-54],[27,54],[-54,54]],
  [[27,-81],[-54,-81],[-54,81],[27,81]],
  [[-81,-27],[-27,-27],[-27,-81],[-81,-81]],
  [[0,27],[81,27],[81,81],[0,81]],
  [[-81,27],[-27,27],[-27,81],[-81,81]],
  [[27,-27],[81,-27],[81,-81],[27,-81]],
  [[-198,-108],[-115,-108],[-115,108],[-198,108]],
  [[-144,27],[-81,27],[-81,135],[-144,135]],
  [[-171,-135],[-54,-135],[-54,-81],[-171,-81]],
  [[-54,81],[54,81],[54,135],[-54,135]],
  [[-333,-216],[-279,-216],[-279,-135],[-333,-135]],
  [[-333,-54],[-252,-54],[-252,81],[-333,81]],
  [[-306,135],[-144,135],[-144,216],[-306,216]],
  [[-81,-189],[54,-189],[54,-243],[-81,-243]],
  [[189,135],[243,135],[243,216],[189,216]],
  [[-414,-216],[-360,-216],[-360,-135],[-414,-135]]
];
function lanes(loop){
  return loop.map(([x,z],i)=>{
    const a=loop[(i+loop.length-1)%loop.length],b=loop[(i+1)%loop.length];
    return [x+1.8*(Math.sign(z-a[1])+Math.sign(b[1]-z)),
            z-1.8*(Math.sign(x-a[0])+Math.sign(b[0]-x))];
  });
}
function routeTouchesSports(path){
  for(let i=0;i<path.length;i++){
    const a=path[i],b=path[(i+1)%path.length];
    const steps=Math.max(1,Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])/1.5));
    for(let j=0;j<=steps;j++){
      const t=j/steps,x=a[0]+(b[0]-a[0])*t,z=a[1]+(b[1]-a[1])*t;
      if(sportSpots.some(spot=>Math.abs(x-spot.x)<22.0&&Math.abs(z-spot.z)<20.5)) return true;
    }
  }
  return false;
}
function safeBusLoop(left,right,low,high,zone){
  let loop=[[left,low],[right,low],[right,high],[left,high]],path=lanes(loop);
  if(!routeTouchesSports(path)) return path;
  const alternatives=zs.filter(z=>Math.sign(z)===zone&&Math.abs(z)>20&&z!==low&&z!==high)
    .sort((a,b)=>Math.abs(a-high)-Math.abs(b-high));
  for(const candidate of alternatives){
    const attempt=lanes([[left,low],[right,low],[right,candidate],[left,candidate]]);
    if(!routeTouchesSports(attempt)) return attempt;
  }
  // Çok dar bir bölgede güvenli dikdörtgen bulunamazsa o hattı kapat.
  return [];
}
for(let k=0;k<loops.length;k++){
  const path=lanes(loops[k]);
  if(routeTouchesPedestrian(path)||routeTouchesSports(path)) continue;
  for(let i=0;i<4;i++){
    const a=path[i],b=path[(i+1)%4],heading=Math.atan2(b[0]-a[0],b[1]-a[1]);
    const t=.32+rand()*.19;
    cars.push(vehicle(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,heading,k,path,(i+1)%4));
  }
}
// Ek şehir trafiği: mevcut güvenli rotalara her döngü için bir araç daha eklenir.
for(let k=0;k<loops.length;k++){
  const path=lanes(loops[k]);
  if(routeTouchesPedestrian(path)||routeTouchesSports(path)) continue;
  let placed=false;
  for(let offset=0;offset<4&&!placed;offset++){
    const i=(k+offset)%4,a=path[i],b=path[(i+1)%4];
    const heading=Math.atan2(b[0]-a[0],b[1]-a[1]);
    for(const t of [.73,.82,.64]){
      const x=a[0]+(b[0]-a[0])*t,z=a[1]+(b[1]-a[1])*t;
      if(cars.some(car=>car.hp>0&&Math.hypot(car.x-x,car.z-z)<7.4)) continue;
      const kind=k%4===0?"sport":"sedan";
      const extra=vehicle(x,z,heading,40+k,path,(i+1)%4,kind);
      extra.color=kind==="sport"?rgb(174,66,53):colors[(k+2)%colors.length];
      cars.push(extra);placed=true;break;
    }
  }
}
const gates=[[27,54],[-54,54],[-54,-54],[27,-54]];
fillInteriors();
const missions=[
  ["Kurye paketini al",{x:27,z:-27},0],["Paketi teslim et",{x:54,z:27},250],
  ["Araçla rallinin başlangıcına gel",{x:27,z:27},0],["Ralli: dört kontrol noktası",null,450],
  ["Üç güvenlik dronunu durdur",{x:27,z:54},500],
  ["Teknisyeni bul",{x:-54,z:54},0],["Teknisyeni yaya olarak kliniğe götür",{x:-54,z:27},600],
  ["Vericiyi sığınağa teslim et",depot,800],
  ["Şehir Parkı: banktaki mesajı al",park,140],
  ["Mor girişli depodan yedek şarj cihazını al",missionDepots[0],250],
  ["Kanal devriyesi: batı köprüsünü araçla geç",{x:-54,z:0},230],
  ["Kurye aracını parkın yanına getir",{x:27,z:39},250],
  ["Havaalanı teknisyenini yol kenarında bul",{x:81,z:27},170],
  ["Teknisyeni havaalanına kadar yaya olarak götür",airport,410],
  ["İkinci deponun muhafızlarını etkisiz hâle getir",missionDepots[1],520],
  ["Yol rölesini yeniden aç",{x:81,z:54},210],
  ["Hangarın yanındaki yakıt kutusunu al",hangar,240],
  ["Uçak kargosunu pist başına ulaştır",{x:runway.x,z:28},310],
  ["Gökdelen: en üst katın muhafızlarını etkisiz hâle getir",null,620],
  ["Kaçış: polisi atlat ve havaalanından uç",null,1200]
];

let collection={sedan:188}, customCars={}, customPaints={}, cityFlags={}, bossDefeated=[], redRun=0;
let mayor=false, sideJob=null, transit=null, routeMode=0, routeCache=null, modalReturn=false, tankOwned=false;
const achievements=[
  ["courier","İlk Teslimat","Ana hikâyedeki ilk görevi bitir.",()=>Math.max(stage,!practice?savedGame?.stage||0:0)>=1],
  ["rally","Dört Kapı","Rallide dört kontrol noktasından geç ve görevi tamamla.",()=>Math.max(stage,!practice?savedGame?.stage||0:0)>=4],
  ["garage","Yağ ve Anahtar","Garajda bir aracını tamir ettir.",()=>cityFlags.repaired],
  ["sport","Garaj Koleksiyonu","Spor arabayı satın al.",()=>collection.sport!==undefined],
  ["jobs","Mahalleli","Bir yan görevi tamamla.",()=>cityFlags.sideCompleted],
  ["transit","Aktarma","Hem trene hem otobüse en az bir kez bin.",()=>cityFlags.train&&cityFlags.bus],
  ["signal","Beş Kırmızı","Arka arkaya beş kırmızı ışık ihlali biriktir.",()=>cityFlags.fiveRed],
  ["tank","Çelik Kabuğu","Kurgusal askeri üste bir tanka bin.",()=>cityFlags.tank],
  ["boss","İlk Rakip","İlk mini boss'u etkisiz hâle getir.",()=>bossDefeated.length>=1],
  ["mayor","Başkan","Dört mini boss'u bitir, gizli sonu aç.",()=>mayor],
  ["fitness","Mahallenin Güçlüsü","Kuzey Spor Merkezi’nde 5 antrenman tamamla.",()=>fitness>=5],
  ["escape","Gökyüzüne","Ana hikâyedeki 20 görevi tamamla.",()=>Math.max(stage,!practice?savedGame?.stage||0:0)>=missions.length]
];
const tank=vehicle(yard.x,yard.z-1,Math.PI,0,null,0,"tank");
cars.push(tank);
const bosses=bossSites.map((site,i)=>{
  const a=npc(site.x,site.z,"hostile",i+7);
  a.bossId=i;a.hp=site.hp;a.bossMax=site.hp;a.style=site.style;
  people.push(a);return a;
});

for(const s of transitStops){
  const x=s.x+(s.kind==="train"?1.22:.85),z=s.z+(s.kind==="train"?-.58:.60);
  if(clear(x,z,.4)){
    const a=npc(x,z,"civilian",4+s.line);
    a.stationary=false;a.home={x,z};a.socialAt=simTime+rand()*8;
    a.parkWalk=[[x,z],[x+.85,z+.95],[x+1.05,z+.18],[x+.25,z-.92],[x-.72,z-.55]];
    a.walkIndex=0;people.push(a);
  }
}
const districtColumns=spreadIndices(xs,4).map(i=>xs[i]);
for(const zone of [-1,1]){
  const rows=zs.filter(z=>Math.sign(z)===zone&&Math.abs(z)>20);
  const use=spreadIndices(rows,3).map(i=>rows[i]);
  for(let column=0;column+1<districtColumns.length;column++){
    const left=districtColumns[column],right=districtColumns[column+1];
    const low=use[column%2],high=use[1+column%2];
    // Spor salonlarının güney kapısı önündeki eski 135 m hattı otobüse kapalı;
    // güvenli rota hesaplayıcı bu hattı bir üst paralel caddeye (189 m) alır.
    const track=safeBusLoop(left,right,low,high,zone);
    if(track.length<3) continue;
    const p=track[0],q=track[1],startX=p[0]+(q[0]-p[0])*.46,startZ=p[1]+(q[1]-p[1])*.46;
    const bus=vehicle(startX,startZ,Math.atan2(q[0]-p[0],q[1]-p[1]),3,track,1,"bus");
    bus.color=zone>0?rgb(44,126,102):rgb(62,123,146);
    bus.routeName="Güvenli Otobüs Hattı "+(zone>0?"Kuzey":"Güney")+" "+(column+1);
    cars.push(bus);
  }
}
// Şehir hatlarında minibüs ve yük taşımacılığı yapan tırlar.
for(const [index,kind] of [[2,"minibus"],[5,"minibus"],[8,"truck"],[11,"truck"]]){
  const path=lanes(loops[index%loops.length]);
  if(routeTouchesPedestrian(path)||routeTouchesSports(path)) continue;
  const a=path[0],b=path[1];
  const fraction=.18+(index%3)*.19;
  const c=vehicle(a[0]+(b[0]-a[0])*fraction,a[1]+(b[1]-a[1])*fraction,
    Math.atan2(b[0]-a[0],b[1]-a[1]),index,path,1,kind);
  c.color=kind==="truck"?rgb(161,112,68):rgb(62,139,149);cars.push(c);
}
const convoyMeet={x:-279,z:-27,label:"Zırhlı Nakil Buluşma Noktası"};
const armoredConvoy=vehicle(-279,-27,Math.PI/2,27,lanes([[-279,-27],[-225,-27],[-225,54],[-279,54]]),1,"truck");
armoredConvoy.armored=true;armoredConvoy.color=rgb(68,79,87);armoredConvoy.routeName="Zırhlı Banka Nakil Konvoyu";cars.push(armoredConvoy);
const coastGuardBoat={...vehicle(-185,-5.8,Math.PI/2,28,null,0,"boat"),watercraft:true,coastGuard:true,speed:0};

function addRandomStreetResidents(target=30){
  const anchors=streetProps.filter(prop=>prop.kind==="lamp"||prop.kind==="bench");
  const outfits=[rgb(54,113,147),rgb(176,91,69),rgb(194,157,91),rgb(77,131,91),rgb(125,104,151),rgb(184,180,165)];
  const hair=[rgb(45,39,35),rgb(91,65,48),rgb(35,37,42),rgb(157,128,91)];
  let added=0,attempts=0;
  while(added<target&&attempts<target*45&&anchors.length){
    attempts++;
    const anchor=anchors[Math.floor(rand()*anchors.length)];
    const along=(rand()-.5)*7.2,across=(rand()-.5)*.62;
    const x=anchor.x+(anchor.axis==="x"?along:across);
    const z=anchor.z+(anchor.axis==="z"?along:across);
    if(!clear(x,z,.38)) continue;
    if(streetProps.some(prop=>!prop.broken&&Math.hypot(x-prop.x,z-prop.z)<prop.radius+.62)) continue;
    if(people.some(person=>person.hp>0&&Math.hypot(x-person.x,z-person.z)<1.65)) continue;
    if(cars.some(car=>car.hp>0&&Math.hypot(x-car.x,z-car.z)<3.0)) continue;
    const person=npc(x,z,"civilian",rand()*9);
    person.socialAt=simTime+rand()*16;
    person.outfitColor=outfits[Math.floor(rand()*outfits.length)];
    person.hairColor=hair[Math.floor(rand()*hair.length)];
    people.push(person);added++;
  }
  return added;
}
addRandomStreetResidents(30);
function addFemaleStreetResidents(target=18){
  const anchors=streetProps.filter(prop=>prop.kind==="lamp"||prop.kind==="bench");
  const outfits=[rgb(177,86,133),rgb(74,128,156),rgb(180,137,84),rgb(104,141,100),rgb(143,105,163)];
  const hairs=[rgb(45,35,28),rgb(91,63,43),rgb(40,43,49),rgb(159,119,72)];
  const skins=[rgb(229,188,158),rgb(202,151,119),rgb(169,118,91),rgb(239,205,177)];
  const accents=[rgb(246,205,124),rgb(89,198,181),rgb(226,132,167),rgb(191,204,225)];
  let added=0,tries=0;
  while(added<target&&tries<target*55&&anchors.length){
    tries++;
    const anchor=anchors[Math.floor(rand()*anchors.length)],along=(rand()-.5)*5.4,across=(rand()-.5)*.55;
    const x=anchor.x+(anchor.axis==="x"?along:across),z=anchor.z+(anchor.axis==="z"?along:across);
    if(!clear(x,z,.38)||people.some(p=>p.hp>0&&Math.hypot(x-p.x,z-p.z)<1.7)||cars.some(c=>c.hp>0&&Math.hypot(x-c.x,z-c.z)<2.8)) continue;
    const person=npc(x,z,"civilian",rand()*11);
    person.isFemale=true;person.outfitColor=outfits[Math.floor(rand()*outfits.length)];
    person.hairColor=hairs[Math.floor(rand()*hairs.length)];person.hairStyle=Math.floor(rand()*4);
    person.skinColor=skins[Math.floor(rand()*skins.length)];
    person.accentColor=accents[Math.floor(rand()*accents.length)];
    person.accessoryStyle=Math.floor(rand()*4);
    people.push(person);added++;
  }
  return added;
}
// Kadın NPC sayısı, bu noktaya kadar oluşturulmuş sivil NPC'lerin yaklaşık dörtte biri olur.
// Sahildeki altı isimli kadın NPC bu toplamın içinde sayıldığı için sokak kotasından düşülür.
const femaleNpcBaseCount=people.filter(p=>p.role==="civilian"&&!p.isFemale&&!p.isPlayer&&!p.companion).length;
const femaleNpcTarget=Math.ceil(femaleNpcBaseCount/4);
const femaleNpcStreetAdded=addFemaleStreetResidents(Math.max(0,femaleNpcTarget-6));
function addCoastResidents(maxToAdd=6){
  const profiles=[
    {x:296,z:190,name:"Ece",job:"Can kurtaran",color:rgb(196,87,91)},
    {x:316,z:211,name:"Mina",job:"Sahil görevlisi",color:rgb(75,132,160)},
    {x:341,z:184,name:"Zeynep",job:"Fotoğrafçı",color:rgb(148,105,166)},
    {x:326,z:260,name:"Aylin",job:"Kafe çalışanı",color:rgb(184,132,75)},
    {x:355,z:284,name:"Defne",job:"Sahil ziyaretçisi",color:rgb(77,139,105)},
    {x:300,z:295,name:"Ceren",job:"Balıkçı",color:rgb(86,125,157)}
  ];
  let added=0;
  for(let i=0;i<profiles.length&&added<maxToAdd;i++){
    const spec=profiles[i];
    let x=spec.x,z=spec.z,found=clear(x,z,.38);
    if(!found){
      for(let k=1;k<=8&&!found;k++){
        const candidateX=spec.x+(k%2?1:-1)*Math.ceil(k/2)*1.25;
        const candidateZ=spec.z+(k%3-1)*.8;
        if(clear(candidateX,candidateZ,.38)){x=candidateX;z=candidateZ;found=true;}
      }
    }
    if(!found) continue;
    const person=npc(x,z,"civilian",i*1.37+5.2);
    person.isFemale=true;person.name=spec.name;person.job=spec.job;
    person.hairStyle=i%4;
    person.hairColor=[rgb(48,37,31),rgb(104,72,49),rgb(43,47,54),rgb(163,124,77)][i%4];
    person.skinColor=[rgb(229,188,158),rgb(202,151,119),rgb(169,118,91),rgb(239,205,177)][i%4];
    person.accentColor=[rgb(246,205,124),rgb(89,198,181),rgb(226,132,167),rgb(191,204,225)][i%4];
    person.accessoryStyle=i%4;
    person.outfitColor=spec.color;person.socialAt=simTime+2+i*1.8;
    const route=[placePoint(x-1.8,z-1.0),placePoint(x+1.8,z-1.0),
      placePoint(x+1.8,z+1.0),placePoint(x-1.8,z+1.0)];
    if(i%2===0) makeRoutine(person,route,i%route.length);
    people.push(person);added++;
  }
  return added;
}
const coastResidentsAdded=addCoastResidents(Math.min(6,Math.max(0,femaleNpcTarget-femaleNpcStreetAdded)));
const femaleNpcMissing=Math.max(0,femaleNpcTarget-femaleNpcStreetAdded-coastResidentsAdded);
if(femaleNpcMissing>0) addFemaleStreetResidents(femaleNpcMissing);

function vehicleLimit(c){
  return c.patrol?vehicleLimits.police:vehicleLimits[c.kind]||vehicleLimits.sedan;
}
function toggleVehiclePanels(){
  let target=player.car;
  if(!target){
    target=cars.filter(c=>c.hp>0&&!c.watercraft&&dist(c,player)<5.2&&Math.abs(c.speed||0)<1.2)
      .sort((a,b)=>dist(a,player)-dist(b,player))[0];
  }
  if(!target){say("Kapı, kaput ve bagaj için duran bir araca yaklaş");return;}
  if(Math.abs(target.speed||0)>1.0){say("Kapakları açmadan önce aracı durdur");return;}
  target.openables=target.openables||{doors:0,hood:0,trunk:0};
  const next=((target.openCycle||0)+1)%4;target.openCycle=next;
  target.openables={doors:next===1?1:0,hood:next===2?1:0,trunk:next===3?1:0};
  say(["Araç kapıları açıldı","Kaput açıldı · Motor bölümü görünüyor","Bagaj açıldı","Kapılar, kaput ve bagaj kapatıldı"][next]);
}

function garageSync(c){
  if(c.registered) collection[c.registered]=Math.ceil(c.hp);
}
function rememberCity(){
  return {collection:{...collection},customCars:{...customCars},customPaints:{...customPaints},cityFlags:{...cityFlags},bossDefeated:[...bossDefeated],mayor,fitness,ownedHomes:[...ownedHomes],
    hairColor:[...playerHairColor],outfitColor:[...playerOutfitColor],hairStyle:playerHairStyle,outfitStyle:playerOutfitStyle,gender:playerGender,jobsCompleted,
    careerTrack,careerChosen,ownedOutfits:[...ownedOutfits],equippedOutfitId,sportProgress:{...sportProgress},
    bahadirMode:bahadir.companionMode||"follow",bahadirWaitPoint:bahadir.waitPoint?{x:bahadir.waitPoint.x,z:bahadir.waitPoint.z}:null,
    omerMode:omer.companionMode||"follow",omerWaitPoint:omer.waitPoint?{x:omer.waitPoint.x,z:omer.waitPoint.z}:null,
    ramazanMode:ramazan.companionMode||"follow",ramazanWaitPoint:ramazan.waitPoint?{x:ramazan.waitPoint.x,z:ramazan.waitPoint.z}:null,
    yamanMode:yaman.companionMode||"follow",yamanWaitPoint:yaman.waitPoint?{x:yaman.waitPoint.x,z:yaman.waitPoint.z}:null};
}
function restoreCity(data){
  const selectionMade=genderChosen,selectedGender=playerGender;
  collection={sedan:188,...data.collection};customCars={...data.customCars};customPaints={...data.customPaints};cityFlags={...data.cityFlags};
  ownedHomes=Array.isArray(data.ownedHomes)?[...new Set(data.ownedHomes.filter(id=>homeProperties.some(p=>p.id===id)))]:[];
  fitness=clamp(data.fitness||0,0,5);
  if(data.gender==="female"||data.gender==="male") {playerGender=data.gender;genderChosen=true;}
  else if(selectionMade) {playerGender=selectedGender;genderChosen=true;}
  else {playerGender="male";genderChosen=false;}
  jobsCompleted=clamp(Number(data.jobsCompleted)||0,0,9999);
  careerTrack=["football","volleyball","basketball","explorer"].includes(data.careerTrack)?data.careerTrack:"explorer";
  careerChosen=Boolean(data.careerChosen)&&["football","volleyball","basketball","explorer"].includes(careerTrack);
  ownedOutfits=Array.isArray(data.ownedOutfits)?[...new Set(data.ownedOutfits.filter(id=>Number.isInteger(id)&&id>=0&&id<=6))]:[0];
  if(!ownedOutfits.includes(0)) ownedOutfits.unshift(0);
  equippedOutfitId=Number.isInteger(data.equippedOutfitId)&&ownedOutfits.includes(data.equippedOutfitId)?data.equippedOutfitId:0;
  sportProgress={football:clamp(Number(data.sportProgress?.football)||0,0,99),volleyball:clamp(Number(data.sportProgress?.volleyball)||0,0,99),basketball:clamp(Number(data.sportProgress?.basketball)||0,0,99)};
  if(Array.isArray(data.hairColor)&&data.hairColor.length===3) playerHairColor=data.hairColor.map(v=>clamp(Number(v)||0,0,1));
  if(Array.isArray(data.outfitColor)&&data.outfitColor.length===3) playerOutfitColor=data.outfitColor.map(v=>clamp(Number(v)||0,0,1));
  playerHairStyle=clamp(Number(data.hairStyle)||0,0,3);
  playerOutfitStyle=clamp(Number(data.outfitStyle)||0,0,4);
  bahadir.companionMode=["follow","wait","ride","support"].includes(data.bahadirMode)?data.bahadirMode:"follow";
  bahadir.waitPoint=data.bahadirWaitPoint&&Number.isFinite(data.bahadirWaitPoint.x)&&Number.isFinite(data.bahadirWaitPoint.z)?{x:clamp(data.bahadirWaitPoint.x,-400,400),z:clamp(data.bahadirWaitPoint.z,-400,400)}:null;
  omer.companionMode=["follow","wait","ride","support"].includes(data.omerMode)?data.omerMode:"follow";
  omer.waitPoint=data.omerWaitPoint&&Number.isFinite(data.omerWaitPoint.x)&&Number.isFinite(data.omerWaitPoint.z)?{x:clamp(data.omerWaitPoint.x,-400,400),z:clamp(data.omerWaitPoint.z,-400,400)}:null;
  ramazan.companionMode=["follow","wait"].includes(data.ramazanMode)?data.ramazanMode:"follow";
  ramazan.waitPoint=data.ramazanWaitPoint&&Number.isFinite(data.ramazanWaitPoint.x)&&Number.isFinite(data.ramazanWaitPoint.z)?{x:clamp(data.ramazanWaitPoint.x,-400,400),z:clamp(data.ramazanWaitPoint.z,-400,400)}:null;
  yaman.companionMode=["follow","wait","ride","support"].includes(data.yamanMode)?data.yamanMode:"follow";
  yaman.waitPoint=data.yamanWaitPoint&&Number.isFinite(data.yamanWaitPoint.x)&&Number.isFinite(data.yamanWaitPoint.z)?{x:clamp(data.yamanWaitPoint.x,-400,400),z:clamp(data.yamanWaitPoint.z,-400,400)}:null;
  if(data.gender==="female"){
    outfitCatalog[0].color=rgb(231,91,158);
    if(playerOutfitStyle===0) playerOutfitColor=rgb(231,91,158);
  }else outfitCatalog[0].color=rgb(48,103,140);
  bossDefeated=[...new Set(data.bossDefeated||[])];mayor=Boolean(data.mayor)&&bossDefeated.length===bosses.length;
  for(const a of bosses) if(bossDefeated.includes(a.bossId)) a.hp=0;
  for(const c of cars) if(carCatalog[c.kind]) paintModel(c);
}
function panel(title,markup,inGame){
  modalReturn=inGame;
  if(inGame){pause();$("menu").hidden=true;}
  $("cityTitle").textContent=title;$("cityContent").innerHTML=markup;$("cityPanel").hidden=false;
}
function closePanel(){
  $("cityPanel").hidden=true;
  if(modalReturn){modalReturn=false;$("start").click();}
}
function medalPanel(){
  const done=achievements.filter(([, , ,test])=>test()).length;
  panel("Başarımlar · "+done+"/"+achievements.length,achievements.map(([,title,description,test])=>
    "<li><b>"+(test()?"✓ ":"○ ")+title+"</b><br><span>"+description+"</span></li>").join(""),playing);
}
function buyHomeFeature(key,label,price){
  if(cityFlags[key]){say(label+" zaten evinde var");return;}
  if(player.cash<price){say(label+" için "+price+" $ gerekiyor");return;}
  player.cash-=price;cityFlags[key]=true;saveProgress(true);say(label+" evine eklendi");
}
function homeSleep(){
  const segment=Math.floor(simTime/300);
  simTime=(segment%2===0?segment+2:segment+1)*300;
  player.hp=healthLimit();ammo=readyAmmo();stash=spareAmmo();reload=0;
  saveProgress(true);closePanel();say("Dinlendin · Yeni bir güne uyandın");
}
function homeLivingButtons(){
  return "<p><button id='homeSofa'>Koltuk satın al · 120 $</button> <button id='homeTV'>Televizyon satın al · 180 $</button></p>"+
    "<p><button id='homeBed'>Yatak odası yükseltmesi · 220 $</button> <button id='homeSleep'>Uyu ve yeni güne başla</button></p>";
}
function bindHomeLiving(){
  $("homeSofa").onclick=()=>{buyHomeFeature("homeSofa","Koltuk",120);};
  $("homeTV").onclick=()=>{buyHomeFeature("homeTV","Televizyon",180);};
  $("homeBed").onclick=()=>{buyHomeFeature("homeBed","Yatak odası",220);};
  $("homeSleep").onclick=homeSleep;
}

function homePanel(property){
  const owned=ownedHomes.includes(property.id);
  const room=property.room;
  const detail=owned
    ?"Bu ev senin. İçeride canını ve ekipmanını yenileyebilirsin. Her 2 oyun dakikasında 18 $ pasif gelir sağlar."
    :"Bu konut satın alındığında güvenli evin olur. İç mekânı dinlenme ve ikmal için kullanabilirsin. Satın alırsan her 2 oyun dakikasında 18 $ pasif gelir sağlar.";
  panel(property.label+(owned?" · Mülkün":" · Satılık"),
    "<p>"+detail+"</p><p>Fiyat: "+(owned?"Satın alındı":property.price+" $")+"</p>"+
    (owned?"<button id='homeUse'>Dinlen ve ikmal yap</button>"+homeLivingButtons():"<button id='homeBuy'>Evi satın al</button>"),true);
  if(owned){
    bindHomeLiving();
    $("homeUse").onclick=()=>{
      player.hp=healthLimit();ammo=readyAmmo();stash=spareAmmo();reload=0;
      saveProgress(true);closePanel();say(property.label+" · Dinlendin, canın ve ekipmanın yenilendi");
    };
  }else{
    $("homeBuy").onclick=()=>{
      if(player.cash<property.price){closePanel();say("Bu ev için "+property.price+" $ gerekiyor");return;}
      player.cash-=property.price;ownedHomes.push(property.id);
      saveProgress(true);closePanel();say(property.label+" satın alındı · Artık senin güvenli evin");
    };
  }
}
function ownedKind(){return $("garageType").value;}
function garagePrice(kind){
  const owned=collection[kind];
  return owned===undefined?(carCatalog[kind]?.price||480):Math.ceil((vehicleLimits[kind]-owned)*.62);
}
function buyOrRepair(){
  const kind=ownedKind();
  const owned=collection[kind];
  const price=garagePrice(kind);
  if(!price){say("Aracın hazır");return;}
  if(player.cash<price){say("Bu işlem için "+price+" $ gerekiyor");return;}
  player.cash-=price;
  if(owned!==undefined) cityFlags.repaired=true;
  collection[kind]=vehicleLimits[kind];
  for(const c of cars) if(c.registered===kind&&c.hp) c.hp=vehicleLimits[kind];
  saveProgress(true);closePanel();say(owned===undefined?(carCatalog[kind]?.name||"Araç")+" satın alındı":"Araç tamir edildi");
}
function summonOwned(){
  const kind=ownedKind();
  if(collection[kind]===undefined){say("Önce aracı satın al");return;}
  if(collection[kind]===0){say("Çağırmadan önce bu aracı tamir et");return;}
  const slot=[{x:14,z:-77},{x:9,z:-77},{x:18,z:-77}]
    .find(p=>clear(p.x,p.z,1.65)&&!cars.some(c=>c.hp&&dist(c,p)<3.5));
  if(!slot){closePanel();say("Garaj çıkışında yer aç");return;}
  const old=cars.find(c=>c.registered===kind&&c.hp);
  if(old&&player.car===old){closePanel();say("Aracın zaten sende");return;}
  if(old){old.route=null;old.speed=0;old.x=slot.x;old.z=slot.z;old.a=0;setStreet(old,undefined);}
  else{
    const c=vehicle(slot.x,slot.z,0,kind==="sport"?2:1,null,0,kind);
    c.registered=kind;c.hp=collection[kind];paintModel(c);cars.push(c);
  }
  closePanel();say("Aracın garaj çıkışında");
}
function parkOwned(){
  const c=player.car;
  if(!c||c.patrol||collection[c.kind]===undefined){closePanel();say("Garaja bırakmak için sahip olduğun araçla gel");return;}
  leaveCar();
  if(player.car){closePanel();return;}
  collection[c.kind]=Math.ceil(c.hp);
  const index=cars.indexOf(c);
  if(index!==-1) cars.splice(index,1);
  closePanel();saveProgress(true);say("Aracın garaja kaydedildi");
}

function garagePanel(){
  const options=Object.entries(carCatalog).map(([id,p])=>
    "<option value='"+id+"'>"+p.name+" · "+(collection[id]===undefined?p.price+" $":collection[id]+" can")+"</option>").join("");
  panel("Boğaz Garajı","<label>Araç <select id='garageType'><option value='sedan'>Sedan</option>"+
    "<option value='sport'>Spor araba</option>"+options+"</select></label><p id='garagePrice'></p>"+
    "<button id='garageRepair'>Satın al / tamir</button> <button id='garageSummon'>Aracı getir</button> "+
    "<button id='garagePark'>Park et</button><p><button id='garageNitro'>Nitro · 160 $</button> "+
    "<button id='garageWheels'>Canavar tekerlek · 190 $</button> <button id='garageEngine'>Motor yükseltmesi · 250 $</button></p>"+
    "<p><button id='garageNeon'>Neon alt aydınlatma · 210 $</button> <button id='garageTint'>Cam filmi · 150 $</button></p>"+
    "<label>Gövde boyası <select id='garagePaintColor'>"+
    "<option value='0'>Okyanus mavisi</option><option value='1'>Yarış kırmızısı</option>"+
    "<option value='2'>Metalik altın</option><option value='3'>Orman yeşili</option>"+
    "<option value='4'>Gece siyahı</option></select></label> <button id='garagePaintApply'>Boyayı uygula · 130 $</button>",true);
  $("garageRepair").onclick=buyOrRepair;$("garagePark").onclick=parkOwned;$("garageSummon").onclick=summonOwned;
  const update=()=>{$("garagePrice").textContent="İşlem bedeli: "+garagePrice(ownedKind())+" $ · Nitro B tuşuyla çalışır · Motor ve boya yükseltmeleri";};
  $("garageType").onchange=update;update();
  function mod(bit,price){
    const k=ownedKind();
    if(!carCatalog[k]||collection[k]===undefined){closePanel();say("Önce Supra, Octavia, Astra veya Insignia'yı satın al");return;}
    const active=customCars[k]||0;
    if(active&bit){closePanel();say("Bu parça takılı");return;}
    if(player.cash<price){closePanel();say("Para yetersiz");return;}
    player.cash-=price;customCars[k]=active|bit;saveProgress(true);closePanel();say("Modifiye takıldı");
  }
  $("garageNitro").onclick=()=>mod(1,160);$("garageWheels").onclick=()=>mod(2,190);
  $("garageEngine").onclick=()=>mod(4,250);
  $("garageNeon").onclick=()=>mod(8,210);$("garageTint").onclick=()=>mod(16,150);
  $("garagePaintApply").onclick=()=>{
    const k=ownedKind(),shade=Number($("garagePaintColor").value);
    if(!carCatalog[k]||collection[k]===undefined){closePanel();say("Önce Supra, Octavia, Astra veya Insignia satın al");return;}
    if(!Number.isInteger(shade)||shade<0||shade>4){say("Boya seçimi geçersiz");return;}
    if(customPaints[k]===shade){say("Bu boya zaten aracında");return;}
    if(player.cash<130){say("Boya için 130 $ gerekiyor");return;}
    player.cash-=130;customPaints[k]=shade;
    for(const c of cars) if((c.registered||c.kind)===k) paintModel(c);
    saveProgress(true);closePanel();say("Gövde boyası uygulandı");
  };
}
function startSide(kind){
  if(sideJob){closePanel();say("Aktif yan görevi bitir veya panoda iptal et");return;}
  const plans={
    cargo:{title:"Gece kuryesi",points:[{x:54,z:54},{x:-27,z:81}],seconds:105,reward:210},
    taxi:{title:"Taksi şoförlüğü",points:[{x:54,z:-81},{x:-27,z:54},{x:-171,z:-54}],seconds:185,reward:310,requiresCar:true},
    bus:{title:"Otobüs şoförlüğü",points:[{x:-193,z:-108},{x:-139,z:54},{x:-49,z:108},{x:34.5,z:-81}],seconds:260,reward:430,requiresBus:true},
    fire:{title:"İtfaiye destek görevi",points:[{x:0,z:135},{x:-27,z:54},{x:54,z:-81}],seconds:220,reward:360,requiresCar:true},
    ambulance:{title:"Ambulans ulaşım görevi",points:[{x:-27,z:54},{x:27,z:54},{x:-225,z:-162}],seconds:220,reward:360,requiresCar:true},
    rally:{title:"Kuzey turu",points:[{x:54,z:81},{x:54,z:135},{x:-27,z:135},{x:-27,z:54}],seconds:140,reward:320,requiresCar:true},
    nightRace:{title:"Gece sokak yarışı",points:[{x:-54,z:-54},{x:27,z:-54},{x:27,z:54},{x:-54,z:54}],seconds:180,reward:520,requiresCar:true,nightOnly:true,fee:80},
    portDelivery:{title:"Liman ithalat teslimatı",points:[{x:-279,z:54},{x:-306,z:54},{x:-319.5,z:48}],seconds:250,reward:480,requiresTruck:true},
    convoy:{title:"Zırhlı nakil güvenlik eskortu",points:[{x:-225,z:-54},{x:-279,z:-27},{x:-306,z:27}],seconds:190,reward:420},
    flight:{title:"Hava turu",points:[{x:runway.x,z:82},{x:runway.x,z:110},{x:airport.x,z:132}],seconds:160,reward:390}
  };
  if(!plans[kind]) return;
  const plan=plans[kind];
  if(plan.nightOnly&&!lightCycle(simTime).night){closePanel();say("Sokak yarışı yalnızca gece başlar");return;}
  if(plan.fee&&player.cash<plan.fee){closePanel();say("Yarış giriş ücreti için "+plan.fee+" $ gerekiyor");return;}
  if(plan.requiresTruck&&(!player.car||player.car.kind!=="truck")){closePanel();say("Liman teslimatı için tıra bin");return;}
  if(plan.requiresCar&&!player.car){closePanel();say("Bu meslek için önce bir araca bin");return;}
  if(plan.requiresBus&&(!player.car||!['bus','minibus'].includes(player.car.kind))){closePanel();say("Otobüs görevi için otobüs veya minibüse bin");return;}
  if(plan.fee) player.cash-=plan.fee;
  sideJob={...plan,type:kind,step:0,racers:[]};
  if(kind==="nightRace"){
    const route=lanes([[-54,-54],[27,-54],[27,54],[-54,54]]);
    for(let i=0;i<3;i++){
      const point=route[0],next=route[1];
      const c=vehicle(point[0]-3.5+i*3.5,point[1]-4.0,Math.atan2(next[0]-point[0],next[1]-point[1]),30+i,route,1,"sport");
      c.color=[rgb(197,54,47),rgb(47,122,190),rgb(223,180,65)][i];c.raceOpponent=true;cars.push(c);sideJob.racers.push(c);
    }
  }
  routeMode=1;routeCache=null;
  closePanel();saveProgress(true);say(sideJob.title+" başladı");
}
function clearSideRacers(job=sideJob){
  if(!job||!Array.isArray(job.racers)) return;
  for(const racer of job.racers){const index=cars.indexOf(racer);if(index>=0) cars.splice(index,1);}
  job.racers=[];
}
function sidePanel(){
  panel("Meslek ve Yan Görev Panosu","<p>Şehirde çalış, para kazan ve yeni araçlar ile ev eşyaları al.</p>"+
    "<button id='sideCargo'>Kurye</button> <button id='sideTaxi'>Taksi</button> <button id='sideBus'>Otobüs</button> "+
    "<button id='sideFire'>İtfaiye</button> <button id='sideAmbulance'>Ambulans</button> "+
    "<button id='sideRally'>Kuzey turu</button> <button id='sideNightRace'>Gece yarışı · 80 $</button> "+
    "<button id='sidePort'>Liman teslimatı · Tır</button> <button id='sideConvoy'>Zırhlı eskort</button> "+
    "<button id='sideFlight'>Hava turu</button> <button id='sideCancel'>İptal</button>"+
    "<p>Tamamlanan işler: "+jobsCompleted+"</p>",true);
  $("sideCargo").onclick=()=>startSide("cargo");$("sideTaxi").onclick=()=>startSide("taxi");
  $("sideBus").onclick=()=>startSide("bus");$("sideFire").onclick=()=>startSide("fire");
  $("sideAmbulance").onclick=()=>startSide("ambulance");
  $("sideRally").onclick=()=>startSide("rally");$("sideNightRace").onclick=()=>startSide("nightRace");
  $("sidePort").onclick=()=>startSide("portDelivery");$("sideConvoy").onclick=()=>startSide("convoy");
  $("sideFlight").onclick=()=>startSide("flight");
  $("sideCancel").onclick=()=>{clearSideRacers();sideJob=null;routeMode=0;routeCache=null;closePanel();};
}

function aboveTransitStops(){
  return (player.floorY||0)>.5||
    (typeof streetHeight==="function"&&streetHeight(player)>.5);
}
function nearestTransit(radius){
  let closest=null,best=radius;
  for(const station of transitStops){
    const gap=dist(station,player);
    if(gap<best){best=gap;closest=station;}
  }
  return closest;
}
function boardTransit(station,next){
  if(!station||!next||station===next||station.kind!==next.kind||player.car||player.plane||transit) return;
  if(stars){closePanel();say("Takip bitince toplu taşımaya binebilirsin");return;}
  const time=station.kind==="train"?3.1:4.2;
  transit=makeJourney(station,next);
  keys.clear();
  closePanel();
  say((station.kind==="train"?"Tren":"Otobüs")+" · "+next.label);
  sound(84,165,.32,.12);
}
function travel(station){
  if(player.car||player.plane||transit) return;
  if(stars){say("Takip bitince toplu taşımaya binebilirsin");return;}
  const stops=transitStops.filter(next=>next.kind===station.kind&&next!==station)
             .sort((a,b)=>a.line-b.line||a.label.localeCompare(b.label,"tr"));
  if(!stops.length) return;
  panel(station.label, "<label>Varış durağı <select id='transitTo'>"+
    stops.map((s,index)=>"<option value='"+index+"'>"+s.label+"</option>").join("")+
    "</select></label><p><button id='transitGo' type='button'>Yola çık</button></p>", true);
  $("transitGo").onclick=()=>boardTransit(station,stops[Number($("transitTo").value)]);
}

function ferryPanel(station){
  const next=ferryDocks.find(point=>point!==station);
  if(!next) return;
  panel(station.label,"<p>Vapur karşı kıyıya hareket edecek. Yolculuk yaklaşık birkaç saniye sürer.</p><button id='ferryGo'>Karşı kıyıya geç</button>",true);
  $("ferryGo").onclick=()=>{
    if(stars){say("Vapura binmeden önce aranma seviyesinin düşmesini bekle");return;}
    const points=[{x:player.x,z:player.z},{x:station.x,z:station.z},{x:station.x,z:0},{x:next.x,z:0},{x:next.x,z:next.z}];
    const distances=[0];
    for(let i=1;i<points.length;i++) distances.push(distances[i-1]+dist(points[i-1],points[i]));
    transit={time:7.5,total:7.5,next,kind:"ferry",points,distances,camera:null};
    keys.clear();closePanel();say("Vapur kalktı · Boğaz yolculuğu başladı");sound(84,145,.38,.10);
  };
}

function nearbyStation(){
  if(player.car||player.plane||streetHeight(player)>1||player.z<222.6||player.z>236||
     Math.abs(player.x-gym.x)>6.4) return null;
  return gymStations.find(station=>dist(player,station)<2.15);
}
function updatePassiveIncome(){
  const cycle=Math.floor(simTime/120);
  if(cycle<=propertyIncomeCycle) return;
  propertyIncomeCycle=cycle;
  const income=ownedHomes.length*18+(cityFlags.bankBusiness?60:0);
  if(income>0){player.cash+=income;say("Mülklerinden pasif gelir aldın · +"+income+" $");saveProgress(true);}
}
function streetEventPoints(){
  return [
    {x:bankSpot.x,z:bankSpot.z-12.0,label:"Neon Bankası önü",kind:"bank"},
    {x:park.x+5,z:park.z+5,label:"Şehir Parkı",kind:"park"},
    {x:workBoard.x+2,z:workBoard.z+3,label:"Mahalle görev panosu",kind:"road"},
    {x:mall.x,z:mall.back+3.5,label:"Neon Mega AVM",kind:"mall"},
    {x:picnicSpot.x+4,z:picnicSpot.z+4,label:"Çamlık Piknik Alanı",kind:"parkEvent"},
    {x:marinaSpot.x+5,z:marinaSpot.z+7,label:"Marina ve sahil",kind:"coast"},
    {x:stadiumSpot.x+34,z:stadiumSpot.z+4,label:"Stadyum meydanı",kind:"stadium"},
    {x:forestSpot.x+7,z:forestSpot.z-34,label:"Şehir Ormanı",kind:"forest"}
  ];
}
function tickStreetEvents(){
  if(streetEvent&&simTime>streetEvent.expires){
    for(const actor of [streetEvent.person,...(Array.isArray(streetEvent.crowd)?streetEvent.crowd:[])]){
      if(!actor)continue;const i=people.indexOf(actor);if(i>=0)people.splice(i,1);
    }
    streetEvent=null;nextStreetEventAt=simTime+45+rand()*45;
  }
  if(streetEvent||simTime<nextStreetEventAt) return;
  const points=streetEventPoints().filter(p=>clear(p.x,p.z,.8)&&dist(player,p)>18&&dist(player,p)<145);
  if(!points.length){nextStreetEventAt=simTime+16;return;}
  const point=points[Math.floor(rand()*points.length)];
  const templates=point.kind==="bank"?
    [{title:"Banka güvenlik desteği",desc:"Güvenlik görevlisine ulaş ve dışarıdaki vatandaşlara yardımcı ol.",reward:135}]:
    point.kind==="park"||point.kind==="parkEvent"?
    [{title:"Parkta yardım çağrısı",desc:"Parkta yönünü kaybeden ziyaretçiye çıkış yolunu göster.",reward:85},
     {title:"Piknik alanı etkinliği",desc:"Çamlık piknik alanındaki görevliye ulaş ve etkinliğin hazırlanmasına yardım et.",reward:115}]:
    point.kind==="coast"?
    [{title:"Sahil temizliği",desc:"Marina görevlisine ulaş ve sahil etkinliğinin tamamlanmasına yardım et.",reward:145},
     {title:"Tekne turu hazırlığı",desc:"Marina iskelesindeki görevliye ulaş ve ziyaretçilere yardımcı ol.",reward:125}]:
    point.kind==="stadium"?
    [{title:"Stadyum etkinliği",desc:"Stadyum meydanındaki görevliye ulaş ve taraftar etkinliğinin hazırlanmasına yardım et.",reward:140}]:
    point.kind==="forest"?
    [{title:"Doğa yürüyüşü desteği",desc:"Orman girişindeki görevliye ulaş ve yürüyüş grubuna yardımcı ol.",reward:110}]:
    point.kind==="mall"?
    [{title:"AVM etkinlik desteği",desc:"AVM önündeki görevliye ulaş ve ziyaretçi etkinliğine yardımcı ol.",reward:120}]:
    [{title:"Yolda kalan vatandaş",desc:"Yardım isteyen sürücüye ulaş ve güvenli yardım noktasına eşlik et.",reward:100},
     {title:"Kayıp eşya",desc:"Bulunan çantayı yakındaki görevliye teslim et.",reward:75}];
  const task=templates[Math.floor(rand()*templates.length)];
  const person=npc(point.x+1.15,point.z+.85,"civilian",rand()*6);person.stationary=true;person.job="Yardım isteyen vatandaş";
  person.outfitColor=rgb(190,145,83);people.push(person);
  const crowd=[];
  const crowdCount=["parkEvent","coast","stadium","forest","mall"].includes(point.kind)?3:1;
  for(let i=0;i<crowdCount;i++){
    const guest=npc(point.x-2.0+i*1.45,point.z+2.2+(i%2)*.85,"civilian",rand()*6);
    guest.stationary=true;guest.job="Şehir etkinliği ziyaretçisi";guest.activity="chat";
    guest.outfitColor=[rgb(62,126,170),rgb(184,91,75),rgb(75,137,91)][i%3];
    people.push(guest);crowd.push(guest);
  }
  streetEvent={...point,...task,person,crowd,expires:simTime+115};
  say("Yeni sokak olayı: "+task.title+" · J ile yardım et");
}
function companionPanel(person){
  const mode=person.companionMode||"follow",name=person.name||"Yoldaş",prefix=person===omer?"omer":person===yaman?"yaman":"bahadir";
  panel(name+" · Yoldaş", "<p>"+name+" seni takip edebilir, bir noktada bekleyebilir, araca binebilir veya yanında destek olabilir.</p>"+
    "<p>Mevcut komut: <b>"+({follow:"Seni takip ediyor",wait:"Burada bekliyor",ride:"Araçta yolcu",support:"Destek oluyor"}[mode]||"Seni takip ediyor")+"</b></p>"+
    "<p><button id='"+prefix+"Follow'>Benimle gel</button> <button id='"+prefix+"Wait'>Burada bekle</button> <button id='"+prefix+"Ride' "+(!player.car?"disabled":"")+">Araca bin</button> <button id='"+prefix+"Support'>Destek ol</button></p>",true);
  $(prefix+"Follow").onclick=()=>{person.companionMode="follow";person.waitPoint=null;saveProgress(true);closePanel();say(name+" seni takip ediyor");};
  $(prefix+"Wait").onclick=()=>{person.companionMode="wait";person.waitPoint={x:person.x,z:person.z};saveProgress(true);closePanel();say(name+" burada bekleyecek");};
  $(prefix+"Ride").onclick=()=>{if(!player.car){say("Önce E ile bir araca bin");return;}person.companionMode="ride";person.waitPoint=null;saveProgress(true);closePanel();say(name+" yolcu koltuğuna geçti");};
  $(prefix+"Support").onclick=()=>{person.companionMode="support";person.waitPoint=null;person.supportHealAt=simTime+3;saveProgress(true);closePanel();say(name+" yanında destek olacak");};
}
function bahadirPanel(){companionPanel(bahadir);}
function omerPanel(){companionPanel(omer);}
function yamanPanel(){companionPanel(yaman);}

function bankPanel(){
  const owned=Boolean(cityFlags.bankBusiness);
  panel("Neon Bankası · Şehir Güveni",owned?
    "<p>Bankanın küçük yatırım ortağısın. Şehrin ekonomisine katkı sağlıyorsun.</p><p>Gelir: her 2 oyun dakikasında 60 $.</p>":
    "<p>Şehirde küçük bir yatırım işletmesi satın alıp düzenli gelir elde edebilirsin.</p><p>İşletme bedeli: 1.500 $ · Gelir: her 2 oyun dakikasında 60 $.</p><button id='buyBankBusiness'>İşletmeyi satın al · 1.500 $</button>",true);
  if(!owned) $("buyBankBusiness").onclick=()=>{
    if(player.cash<1500){say("İşletme için 1.500 $ gerekiyor");return;}
    player.cash-=1500;cityFlags.bankBusiness=true;saveProgress(true);closePanel();say("Neon Bankası yatırım ortağı oldun · Pasif gelir açıldı");
  };
}
function policeStationPanel(){
  if(stars>0){
    const fine=stars*125;
    panel("Merkez Karakolu · Resmî İşlemler","<p>Aranma seviyesi: <b>"+stars+" / 5</b>.</p><p>İki güvenli seçenek var: yasal cezayı ödeyebilir veya teslim olup işlemi tamamlayabilirsin.</p>"+
      "<p><button id='payLegalFine'>Yasal cezayı öde · "+fine+" $</button> <button id='surrenderPolice'>Teslim ol</button></p>",true);
    $("payLegalFine").onclick=()=>{
      if(player.cash<fine){say("Cezayı ödemek için "+fine+" $ gerekiyor");return;}
      player.cash-=fine;stars=0;quiet=0;reinforce=0;
      for(const a of people) if(a.role==="police") a.hit=false;
      saveProgress(true);closePanel();say("Yasal ceza ödendi · Aranma kaydı kapandı · -"+fine+" $");
    };
    $("surrenderPolice").onclick=()=>{
      const fee=Math.min(player.cash,Math.max(45,stars*70));player.cash-=fee;stars=0;quiet=0;reinforce=0;
      player.hp=Math.max(45,player.hp);for(const a of people) if(a.role==="police") a.hit=false;
      Object.assign(player,{x:precinct.x,z:precinct.front+2.1,car:null,plane:null,vx:0,vz:0});
      saveProgress(true);closePanel();say("Teslim oldun · Resmî işlem tamamlandı · -"+fee+" $");
    };
  }else{
    panel("Merkez Karakolu","<p>Aranma kaydın bulunmuyor. Burada şehir güvenliği hakkında bilgi alabilir ve resmî işlemlerini takip edebilirsin.</p><p>Şehirde güvenli sürüş ve trafik kurallarına uymayı unutma.</p>",true);
  }
}
function ordinaryBuildingPanel(room){
  const floor=Math.round((player.floorY||0)/room.floorHeight)+1;
  const title=(room.label||"Mahalle Binası")+" · İç Mekân";
  panel(title,"<p>Binanın içindesin. Bu mekânda çalışma masası, raflar, oturma alanı ve aydınlatma bulunuyor.</p>"+
    "<p>Kat: "+floor+" / "+room.levels+" · Giriş kapısı güney cephede.</p>"+
    (room.levels>1?"<p><b>G</b> ile üst kata, <b>Shift+G</b> ile alt kata çıkabilirsin.</p>":"")+
    "<p><button id='roomExit'>Girişe dön</button></p>",true);
  $("roomExit").onclick=()=>{
    player.floorY=0;player.stair=null;stairAssist=null;player.vx=player.vz=0;
    player.x=room.x;player.z=room.door-2.35;closePanel();say("Binadan dışarı çıktın");
  };
}

function fuelStationPanel(){
  if(!player.car){say("Yakıt almak için aracınla pompaya yanaş");return;}
  const fuel=Math.round(player.car.fuel??100),price=Math.ceil((100-fuel)*2.2);
  const fuelTitle=player.car.watercraft?"İskele Yakıt İkmali":"Neon Akaryakıt · Pompa";
  panel(fuelTitle, "<p>Depo: <b>"+fuel+"%</b></p><p>Depoyu doldurmak için <b>"+price+" $</b> gerekiyor.</p><button id='buyFuel'>Depoyu doldur · "+price+" $</button>",true);
  $("buyFuel").onclick=()=>{
    if(!player.car){closePanel();say("Önce aracına bin");return;}
    const cost=Math.ceil((100-(player.car.fuel??100))*2.2);
    if(cost<=0){say("Depo zaten dolu");return;}
    if(player.cash<cost){say("Yakıt için para yetersiz");return;}
    player.cash-=cost;player.car.fuel=100;saveProgress(true);closePanel();say("Depo dolduruldu · -"+cost+" $");
  };
}
function convoyPanel(){
  panel("Zırhlı Nakil · Güvenli Sevkiyat", "<p>Neon Bankası'nın zırhlı nakil aracı limana gidecek. Güvenli eskort görevine katılıp işaretli kontrol noktalarını takip et.</p><p>Ödül: 420 $</p><button id='joinConvoy'>Eskort görevine katıl</button>",true);
  $("joinConvoy").onclick=()=>startSide("convoy");
}
function useMetroLift(){
  const nearEntry=!metroLevel&&dist(player,metroEntrance)<7.0;
  const nearExit=metroLevel&&dist(player,metroUnderground.exit)<7.0;
  if(!nearEntry&&!nearExit) return false;
  if(player.car||player.plane||transit||stairAssist||ending){say("Metro asansörüne binmek için araçtan in");return true;}
  if(metroLiftRide){say("Asansör hareket ediyor");return true;}
  const x=metroEntrance.x,z=metroEntrance.z;
  if(nearEntry){
    metroLiftRide={elapsed:0,total:2.2,fromY:player.floorY||0,toY:metroUnderground.floor,entering:true};
    player.x=x;player.z=z;setStreet(player,undefined);player.vx=player.vz=player.y=player.vy=0;keys.clear();return true;
  }
  if(nearExit){
    metroLiftRide={elapsed:0,total:2.2,fromY:player.floorY||metroUnderground.floor,toY:0,entering:false};
    player.x=x;player.z=z;setStreet(player,undefined);player.vx=player.vz=player.y=player.vy=0;keys.clear();return true;
  }
  return false;
}
function appleStorePanel(){
  const owned=Boolean(cityFlags.appleDeviceOwned);
  panel("Apple Store · Teknoloji Mağazası",owned?
    "<p>Hoş geldin! Neon Tablet koleksiyonuna kaydedilmiş.</p><p>Mağazada telefon, tablet ve aksesuar reyonları bulunuyor.</p>":
    "<p>Yeni nesil bir şehir tableti satın alabilirsin.</p><p>Neon Tablet · 240 $ · Satın alındığında koleksiyonuna kaydedilir.</p><button id='buyCityTablet'>Neon Tablet satın al · 240 $</button>",true);
  if(!owned) $("buyCityTablet").onclick=()=>{
    if(player.cash<240){say("Neon Tablet için 240 $ gerekiyor");return;}
    player.cash-=240;cityFlags.appleDeviceOwned=true;saveProgress(true);closePanel();say("Neon Tablet satın alındı · Apple Store");
  };
}
function cityInteract(){
  if(!player.car&&dist(player,vault)<3){vaultGame();return;}
  if(lifeInteract())return;
  if(!player.car&&!player.plane&&ramadanMealInteract())return;
  if(!player.car&&!player.plane&&dist(player,ramazan)<4.8){ramazanPanel();return;}
  if(!player.car&&!player.plane&&dist(player,yaman)<4.8){yamanPanel();return;}
  if(useMetroLift()) return;
  if(!player.car&&!player.plane&&!metroLevel&&dist(player,{x:appleStoreSpot.x,z:appleStoreSpot.z-10.0})<5.2){appleStorePanel();return;}
  const tr=!player.car&&grid.find(g=>!cityFlags["grid"+g.n]&&dist(player,g)<5);
  if(tr){cityFlags["grid"+tr.n]=true;player.cash+=200;saveProgress(true);say(tr.n+" trafosu onarıldı · +200 $ · Mahallenin neonları döndü");return;}
  if(!player.car&&!player.plane&&!transit&&!ending){
    const pitch=sportSpots.find(s=>s.kind==="football"?Math.abs(player.x-s.x)<18&&Math.abs(player.z-s.z)<27:dist(player,s)<8);
    if(pitch){sportCareerPanel(pitch.kind);return;}
  }
  if(!player.plane){
    if(venueRoom(carWashVenue,player)||dist(player,carWashVenue)<5.2){carWashPanel();return;}
    if(!player.car&&!player.plane&&venueRoom(restaurant,player)){neonRestaurantPanel();return;}
    if(!player.car&&!player.plane&&venueRoom(hotel,player)){neonHotelPanel();return;}
    if(!player.car&&!player.plane&&(venueRoom(cafeVenue,player)||dist(player,cafeSpot)<5.2)){neonCafePanel();return;}
  }
  const atFuelPoint=dist(player,gasStationSpot)<8||
    (player.car?.watercraft&&ferryDocks.some(dock=>dist(player,dock)<7));
  if(atFuelPoint){fuelStationPanel();return;}
  if(!player.car&&!player.plane&&dist(player,convoyMeet)<6){convoyPanel();return;}
  if(!player.car&&!player.plane&&dist(player,precinct)<5.8){policeStationPanel();return;}
  if(streetEvent&&!player.car&&!player.plane&&dist(player,streetEvent)<5.8){
    player.cash+=streetEvent.reward;jobsCompleted++;streetEventsCompleted++;
    for(const actor of [streetEvent.person,...(Array.isArray(streetEvent.crowd)?streetEvent.crowd:[])]){
      if(!actor)continue;const i=people.indexOf(actor);if(i>=0)people.splice(i,1);
    }
    const title=streetEvent.title;streetEvent=null;nextStreetEventAt=simTime+55+rand()*55;
    cityFlags.streetHelp=true;saveProgress(true);say(title+" tamamlandı · +"+(streetEventsCompleted)+" yardım · ödül alındı");return;
  }
  const gymStation=nearbyStation();
  if(gymStation){
    if(fitness>=5){say("Spor seviyesi 5/5");return;}
    if(stars){say("Antrenman için aranma seviyesinin düşmesini bekle");return;}
    training={station:gymStation,elapsed:0};
    $("gymActivity").textContent=gymStation.name+" · Q ile iptal";
    $("trainingProgress").value=0;$("gymProgress").hidden=false;
    keys.clear();aiming=false;
    const onBelt=gymStation===gymStations[0];
    training.yaw=onBelt?0:Math.atan2(gymStation.x+.58-player.x,gymStation.z+.25-player.z);
    training.onBelt=onBelt;
    training.startX=player.x;training.startZ=player.z;
    training.startYaw=player.yaw;training.startPitch=player.pitch;
    return;
  }
  if(transit||ending||aboveTransitStops()) return;
  if(!player.car&&!player.plane){
    if(bankRoom&&floorRoom(player.x,player.z)===bankRoom){bankPanel();return;}
    const sport=sportSpots.find(s=>dist(player,s)<8);
    if(sport){sportCareerPanel(sport.kind);return;}
    const fittingPoint={x:clothing.x+4.35,z:clothing.back-2.55};
    if(venueRoom(clothing,player)&&dist(player,fittingPoint)<3.0){fittingRoomPanel();return;}
    if(venueRoom(starterHome,player)||dist(player,{x:starterHome.x,z:starterHome.front-1.1})<4.6){starterHomePanel();return;}
    const property=homeProperties.find(p=>floorRoom(player.x,player.z)===p.room||dist(player,p.entrance)<5.5);
    if(property){homePanel(property);return;}
  }
  const secretPassage={x:caveSpot.x+8.2,z:caveSpot.z+4.4};
  if(!player.car&&!player.plane&&dist(player,secretPassage)<3.2){
    if(stars>0){stars=Math.max(0,stars-1);quiet=0;cityFlags.secretPassage=true;saveProgress(true);say("Gizli mağara geçidini buldun · Aranma seviyesi 1 yıldız azaldı");}
    else say("Gizli geçit keşfedildi · Şu anda aranma kaydın yok");
    return;
  }
  if(dist(player,caveSpot)<7&&!player.car){cavePanel();return;}
  const forestSignalPoint={x:forestSpot.x-39,z:forestSpot.z-34};
  if(!player.car&&!player.plane&&dist(player,forestSignalPoint)<7){forestSignalPanel();return;}
  if(!player.car&&!player.plane&&venueRoom(mall,player)){mallPanel();return;}
  if(!player.car&&!player.plane&&!metroLevel&&dist(player,marinaSpot)<11){fishingPanel();return;}
  const dock=ferryDocks.find(point=>dist(player,point)<5.5);
  if(dock&&!player.car&&!player.plane){ferryPanel(dock);return;}
  if(venueRoom(parking,player)){garagePanel();return;}
  if(dist(player,airportControl)<7){say("Havalimanı Kontrol Kulesi · Hava trafiği izleniyor");return;}
  if(!player.car&&venueRoom(barber,player)){barberPanel();return;}
  if(!player.car&&venueRoom(clothing,player)){clothingPanel();return;}
  if(!player.car&&venueRoom(grocer,player)){groceryPanel();return;}
  if(!player.car&&venueRoom(fireStation,player)){fireStationPanel();return;}
  if(!player.car&&!player.plane&&venueRoom(mosque,player)){say("Merkez Camii · Ramazan ışıkları, hilal ve iftar meydanı");return;}
  if(!player.car&&venueRoom(armory,player)){supplyPanel();return;}
  if(venueRoom(workshop,player)||dist(player,workshop)<3&&player.car){garagePanel();return;}
  if(venueRoom(hospital,player)&&!player.car){
    if(stars){say("Hastaneye girmeden önce takibi atlat");return;}
    player.hp=healthLimit();saveProgress(true);say("Hastanede canın yenilendi");return;
  }
  if(venueRoom(garage,player)||dist(player,garage)<3&&player.car){garagePanel();return;}
  if(dist(player,workBoard)<5){sidePanel();return;}
  if(venueRoom(market,player)&&!player.car){marketPanel();return;}
  const local=venues.find(v=>dist(player,v)<5);
  if(local&&!venueRoom(local,player)){say(local.label+" · Açık girişten içeri gir");return;}
  const currentInterior=floorRoom(player.x,player.z);
  if(currentInterior&&!player.car&&!player.plane){ordinaryBuildingPanel(currentInterior);return;}
  const station=nearestTransit(4.5);
  if(station){travel(station);return;}
  if(!player.car&&!player.plane){
    const companion=[bahadir,omer].filter(a=>a.hp).sort((a,b)=>dist(player,a)-dist(player,b))[0];
    if(companion&&dist(player,companion)<4.8){companionPanel(companion);return;}
  }
  const talker=people.filter(a=>a&&a.hp>0&&a.role==="civilian"&&!a.companion&&!a.sportAI&&!a.isPlayer&&!a.bossId)
    .map(a=>({person:a,gap:dist(player,a)})).filter(item=>item.gap<4.5)
    .sort((a,b)=>a.gap-b.gap)[0];
  if(talker){neonNpcTalkPanel(talker.person);return;}
  say("J · Açık işletmeler, bina içleri, yan görev panosu ve istasyonlar");
}
let training=null,mayorScene=null,fitness=0;
const healthLimit=()=>100+fitness*12;
function stopTraining(){
  training=null;
  $("gymProgress").hidden=true;
}
function beginMayorScene(){
  keys.clear();aiming=false;
  mayorScene={elapsed:0};
  $("subtitle").style.display="block";
  $("subtitle").textContent="Kuzey Meydanı · Belediye seçimi";
  sound(220,740,.62,.12);
}
function endMayorScene(){
  mayorScene=null;
  $("subtitle").style.display="none";
  panel("Gizli son · Belediye başkanı",
    "<p>Mahalleler yeniden açıldı. Şehir halkı seni belediye başkanı seçti.</p>"+
    (practice?"<p>Bu deneme ana kaydını değiştirmedi.</p>":"<p>Sonuçlar ilerleme kaydına işlendi.</p>"),true);
}
function specialTick(dt){
  if(mayorScene){
    mayorScene.elapsed+=dt;
    const time=mayorScene.elapsed;
    $("subtitle").textContent=time<2.8?"Kuzey Meydanı · Belediye seçimi":
      time<5.9?"Seçim kurulu: Oy sayımı tamamlandı.":"Sunucu: Şehrin yeni belediye başkanı seçildin!";
    if(time>=8.5) endMayorScene();
    return true;
  }
  if(training){
    training.elapsed+=dt;
    const p=clamp(training.elapsed/.36,0,1),ease=p*p*(3-2*p),turn=training.yaw-training.startYaw;
    player.yaw=training.startYaw+Math.atan2(Math.sin(turn),Math.cos(turn))*ease;
    player.pitch=training.startPitch+(-.16-training.startPitch)*ease;
    if(training.onBelt){
      const x=training.startX+(training.station.x+.58-training.startX)*ease;
      const z=training.startZ+(training.station.z-training.startZ)*ease;
      slide(player,x-player.x,z-player.z);
    }
    $("trainingProgress").value=training.elapsed;
    if(training.elapsed>=4){
      fitness++;player.hp=Math.min(healthLimit(),player.hp+24);
      stopTraining();saveProgress(true);
      sound(440,880,.27);say("Spor seviyesi "+fitness+"/5 · Hız, azami can ve yumruk gücü arttı");
    }
    return true;
  }
  if(transit){
    transit.time-=dt;updateJourney();
    if(transit.time<=0){
      const {next,kind}=transit;
      returnOnFoot(next);player.car=null;player.plane=null;keys.clear();
      cityFlags[kind]=true;transit=null;routeCache=null;
      say(next.label+" durağına vardın");saveProgress(true);
    }
    return true;
  }
  const inYard=(player.floorY||0)<4&&player.x>yard.west&&player.x<yard.east&&player.z>yard.south&&player.z<yard.north;
  if(inYard&&!tankOwned){tankOwned=true;wanted(5,"Askeri üs alarmı · 5 yıldız");}
  if(!inYard) tankOwned=false;
  if(inYard) stars=5;
  if(sideJob){
    sideJob.seconds-=dt;
    const point=sideJob.points[sideJob.step];
    const ready=sideJob.type==="flight"?Boolean(player.plane&&aircraft.alt>3):Boolean((sideJob.requiresCar||sideJob.requiresBus||sideJob.requiresTruck||sideJob.type==="rally"||sideJob.type==="nightRace")?player.car:!player.plane);
    if(sideJob.seconds<=0){clearSideRacers();sideJob=null;routeMode=0;routeCache=null;say("Yan görev süresi doldu");}
    else if(ready&&(sideJob.type==="flight"||(!player.plane&&streetHeight(player)<1.6))&&dist(player,point)<(sideJob.type==="flight"?12:5)){
      sideJob.step++;routeCache=null;sound(360,750,.16);
      if(sideJob.step>=sideJob.points.length){
        const completedJob=sideJob;player.cash+=completedJob.reward;cityFlags.sideCompleted=true;jobsCompleted++;
        if(completedJob.type==="nightRace") cityFlags.nightRaceWon=true;
        if(completedJob.type==="portDelivery") cityFlags.portDelivery=true;
        if(completedJob.type==="convoy") cityFlags.convoyEscort=true;
        clearSideRacers(completedJob);
        say("Yan görev tamamlandı  +"+completedJob.reward+" $ · İş sayısı: "+jobsCompleted);sideJob=null;routeMode=0;saveProgress(true);
      }else say("Yan görev: sıradaki nokta");
    }
  }
  for(const a of bosses){
    if(a.hp||bossDefeated.includes(a.bossId)) continue;
    bossDefeated.push(a.bossId);player.cash+=420;
    routeCache=null;say(bossSites[a.bossId].title+" karargâhı tamamlandı · "+bossDefeated.length+"/4 · +420 $");
    const unit=neonBossGuardUnits[a.bossId]||[];
    for(const guard of unit){guard.hp=0;guard.hit=false;guard.activity="";}
    if(bossDefeated.length===bosses.length&&!mayor){
      mayor=true;stars=0;for(const cop of people) if(cop.role==="police") cop.hit=false;
      beginCompanionLossScene();
    }
    saveProgress(true);
  }
  return false;
}

const routeMenu=["Görev","Yan görev","Garaj","Büfe","Askeri üs","Tren garı","Otobüs terminali","Mini boss"];
function routeGoal(){
  if(manualMapGoal) return manualMapGoal;
  switch(routeMode){
    case 1:return sideJob?.points[sideJob.step]||workBoard;
    case 2:return garage;
    case 3:return market;
    case 4:return depotGate;
    case 5:return transitStops.filter(s=>s.kind==="train").sort((a,b)=>dist(a,player)-dist(b,player))[0];
    case 6:return transitStops.filter(s=>s.kind==="bus").sort((a,b)=>dist(a,player)-dist(b,player))[0];
    case 7:return bosses.filter(a=>a.hp).sort((a,b)=>dist(a,player)-dist(b,player))[0]||null;
    default:return target();
  }
}
function routePoints(goal){
  if(!goal) return [];
  if(player.plane||(player.floorY||0)>.6) return [[player.x,player.z],[goal.x,goal.z]];
  if(routeCache&&Math.hypot(routeCache.x-player.x,routeCache.z-player.z)<7&&routeCache.gx===goal.x&&routeCache.gz===goal.z)
    return [[player.x,player.z],...routeCache.path,[goal.x,goal.z]];
  const path=roadRoute(player,goal);
  routeCache={x:player.x,z:player.z,gx:goal.x,gz:goal.z,path};
  return [[player.x,player.z],...path,[goal.x,goal.z]];
}
function routeHint(){
  const goal=routeGoal();
  if(!goal) return "";
  const points=routePoints(goal);
  const next=points.slice(1).find(([x,z])=>Math.hypot(x-player.x,z-player.z)>4)||points.at(-1);
  const a=Math.atan2(next[0]-player.x,next[1]-player.z)-player.yaw;
  const relative=Math.atan2(Math.sin(a),Math.cos(a));
  const arrow=Math.abs(relative)>2.45?"↓":relative>.48?"→":relative<-.48?"←":"↑";
  return arrow+" "+(goal.label||routeMenu[routeMode])+" · "+Math.round(dist(goal,player))+" m";
}
function zoneHint(){
  if(transit) return transit.next.label+" yönünde yolculuk";
  if(player.plane||aboveTransitStops()) return "";
  if(!player.car){
    const property=homeProperties.find(p=>floorRoom(player.x,player.z)===p.room||dist(player,p.entrance)<6.2);
    if(property) return property.label+" · J · "+(ownedHomes.includes(property.id)?"Dinlen ve ikmal yap":"Satın al · "+property.price+" $");
  }
  const active=venues.find(v=>venueRoom(v,player));
  if(active){
    const action={hospital:"Tedavi ol",workshop:"Aracı tamir et veya modifiye et",garage:"Garaj işlemleri",
      market:"İkmal al",shop:"Mühimmat al",precinct:"Danışma ve bekleme salonu"}[active.kind];
    return active.label+" · "+(active===precinct?"":"J · ")+action;
  }
  const entrance=venues.find(v=>dist(v,player)<5);
  if(entrance) return entrance.label+" · Açık giriş";
  const s=nearestTransit(5);
  if(s&&!player.car) return "J · "+s.label;
  if(dist(depotGate,player)<14) return "Askeri üs girişi · bölgede 5 yıldız";
  if(dist(workBoard,player)<6) return "J · Yan görevler";
  const a=bosses.find(n=>n.hp&&dist(n,player)<13);
  if(a) return bossSites[a.bossId].title+" · Mini boss · "+a.hp+"/"+a.bossMax;
  return "";
}
function fleeTraffic(a,moving,dt){
  if(a.room) return false;
  let danger=null,best=Infinity,ax=0,az=0;
  for(const c of moving){
    if(Math.abs(streetHeight(a)-streetHeight(c))>1.6) continue;
    const dx=a.x-c.x,dz=a.z-c.z;
    if(dx*dx+dz*dz>171) continue;
    const sign=Math.sign(c.speed),vx=Math.sin(c.a)*sign,vz=Math.cos(c.a)*sign;
    const along=dx*vx+dz*vz,side=dx*vz-dz*vx;
    if(along>-.4&&along<Math.min(13,Math.abs(c.speed)*.84+2)&&Math.abs(side)<2.9&&along<best){
      const direction=side<0?-1:1;
      danger=c;best=along;ax=vz*direction;az=-vx*direction;
    }
  }
  if(!danger) return false;
  const ahead={x:a.x+ax*5,z:a.z+az*5};
  const back={x:a.x-ax*5,z:a.z-az*5};
  steer(a,clear(ahead.x,ahead.z)?ahead:back,6.2,dt);
  return true;
}
function searchLastPosition(a,dt){
  if(!a.lastSeen||a.lastSeen.until<simTime) return false;
  if(!a.searchRoute||a.searchAfter<simTime){
    a.searchRoute=roadRoute(a,a.lastSeen);
    a.searchAt=0;
    a.searchAfter=simTime+1.65;
  }
  let point=a.searchRoute[a.searchAt];
  if(point&&Math.hypot(point[0]-a.x,point[1]-a.z)<3.4){
    a.searchAt++;point=a.searchRoute[a.searchAt];
  }
  const goal=point?{x:point[0],z:point[1]}:a.lastSeen;
  steer(a,goal,4.4+stars*.18,dt);
  return true;
}
function bossStep(a,dt,d){
  if(player.plane||(player.floorY||0)>1.4||d>46) return;
  if(d<23) a.hit=true;
  if(!a.hit) return;
  const fast=a.style==="fast",pulse=a.style==="pulse";
  const visible=d<24&&sight(a,player);
  if(!visible||d>(pulse?13:9)){
    const s=fast?6.2:a.style==="heavy"?3.0:4.1;
    steer(a,player,s,dt);
  }else{
    const angle=Math.atan2(player.x-a.x,player.z-a.z);
    if(fast) slide(a,Math.cos(angle)*Math.sin(simTime*2)*dt*2.4,-Math.sin(angle)*Math.sin(simTime*2)*dt*2.4);
    a.a=angle;
    if(!a.wait){
      a.wait=fast?.82:pulse?1.20:a.style==="heavy"?1.36:1.08;
      shots.push({a:[a.x,1.42,a.z],b:[player.x,1.35,player.z],life:.19});
      if(!hurt){
        hurt=.39;
        const damage=fast?12:pulse?16:a.style==="heavy"?20:14;
        if(player.car) damageCar(player.car,damage+1);
        else player.hp=Math.max(0,player.hp-damage);
        sound(205,89,.16,.05);
      }
    }
  }
}
function tankPulse(){
  if(cooldown||ending||!player.car||!player.car.hp) return;
  cooldown=1.35;flash=.13;
  const aim=player.yaw,s=Math.sin(aim),c=Math.cos(aim);
  let end={x:player.x+s*29,z:player.z+c*29},best=29,hit=null;
  for(const a of [...people,...cars]){
    if(!a.hp||a===player.car||a.floorY>1.5) continue;
    const x=a.x-player.x,z=a.z-player.z,forward=x*s+z*c,side=Math.abs(x*c-z*s);
    if(forward>1&&forward<best&&side<(a.car?1.4:.85)&&sight(player,a)){
      best=forward;end=a;hit=a;
    }
  }
  shots.push({a:[player.x,2.05,player.z],b:[end.x,1,end.z],life:.22});
  sound(143,41,.33,.14);
  if(hit){
    if(hit.car) damageCar(hit,92);
    else{hit.hp=Math.max(0,hit.hp-69);hit.hit=true;}
  }
}


const carCatalog={
 supra:{name:"Toyota Supra",price:620,color:[.98,.35,.065],w:2,l:4.24,roof:.38},
 octavia:{name:"Škoda Octavia",price:445,color:[.26,.47,.62],w:1.86,l:4.41,roof:.57},
 astra:{name:"Opel Astra",price:365,color:[.73,.77,.78],w:1.83,l:3.91,roof:.54},
 insignia:{name:"Opel Insignia",price:590,color:[.72,.76,.80],w:1.94,l:4.86,roof:.56},
 motorcycle:{name:"Neon Street Motosiklet",price:310,color:[.94,.24,.12],w:.92,l:2.35,roof:.34}
};
for(const [i,kind] of ["supra","octavia","astra","insignia"].entries()){
  const c=vehicle(8+i*5.25,-78,Math.PI/2,i,null,0,kind);
  paintModel(c);cars.push(c);
}
const paintPalette=[rgb(30,116,177),rgb(190,43,43),rgb(203,151,48),rgb(45,120,76),rgb(27,31,40)];
function paintModel(c){
  if(!carCatalog[c.kind]) return;
  const selected=customPaints[c.registered||c.kind];
  c.color=selected===undefined?carCatalog[c.kind].color:paintPalette[clamp(Number(selected),0,4)];
}
function drawOpenableCarDetails(dst,c,part,p){
  const o=c.openables||{},doors=clamp(o.doors||0,0,1),hood=clamp(o.hood||0,0,1),trunk=clamp(o.trunk||0,0,1);
  if(hood>.02){
    const front=p.l*.29;
    // Exposed engine block, intake, radiator and coloured service caps.
    part(0,.58,front, p.w*.59,.25,p.l*.20,steel,2);
    part(0,.72,front, p.w*.36,.17,p.l*.14,rgb(47,55,61),2);
    part(-p.w*.20,.71,front+.22,.19,.16,.23,rgb(189,48,42),5);
    part(p.w*.20,.71,front+.22,.18,.16,.22,rgb(49,124,192),5);
    part(0,.91+hood*.27,front+.25*hood,p.w*.79,.075,p.l*.22,c.color||rgb(150,160,165),2);
    part(0,.88+hood*.27,front+.25*hood,p.w*.68,.035,.06,gold,5);
  }
  if(trunk>.02){
    part(0,.82+trunk*.36,-p.l*.39-trunk*.21,p.w*.76,.075,p.l*.20,c.color||rgb(150,160,165),2);
    part(0,.82+trunk*.36,-p.l*.34-trunk*.21,p.w*.62,.035,.05,gold,5);
  }
  if(doors>.02){
    for(const side of [-1,1]){
      const dx=side*(p.w*.50+doors*.35);
      part(dx,.57,.10,.075,.50,p.l*.34,c.color||rgb(150,160,165),2);
      part(dx,.85,.10,.045,.22,p.l*.29,glass,3);
      part(dx,.42,.12,.10,.06,p.l*.27,steel,2);
    }
  }
}
function customMesh(dst,c){
  const p=carCatalog[c.kind],body=c.color||p.color,yaw=c.a,s=Math.sin(yaw),v=Math.cos(yaw);
  const tuning=customCars[c.registered||c.kind]||0;
  const big=tuning&2,lift=big?.37:.04;
  const tinted=(tuning&16)!==0,underglow=(tuning&8)!==0;
  const piece=(x,y,z,w,h,d,paint,m=0)=>box(dst,c.x+x*v+z*s,y+lift+x*(c.roll||0),
    c.z-x*s+z*v,w,h,d,paint,m,yaw);
  piece(0,.31,0,p.w,.49,p.l,c.hp?body:steel);
  piece(0,.22,0,p.w*.97,.15,p.l+.07,steel);
  const rear=c.kind==="astra"?-.41:c.kind==="supra"?-.29:-.14;
  piece(0,.80,rear,p.w*.83,p.roof,p.l*(c.kind==="astra"?.52:.47),tinted?rgb(30,43,57):glass,3);
  piece(0,.78+p.roof,rear,p.w*.81,.09,p.l*.34,body);
  if(c.kind==="insignia"){
    piece(0,.40,p.l*.505,p.w*.54,.22,.11,steel,2);
    for(let bar=-2;bar<=2;bar++) piece(bar*.19,.40,p.l*.515,.055,.15,.025,paint,5);
    piece(0,.47,p.l*.512,.30,.10,.04,gold,5);
    piece(0,.32,-p.l*.505,p.w*.62,.10,.08,red,5);
  }
  if(c.kind==="supra"){
    piece(0,1.07,-1.89,1.64,.105,.31,body);
    for(const x of [-.57,.57]) piece(x,.69,-1.88,.16,.38,.17,steel);
  }
  if(underglow){
    const glow=rgb(53,196,245);
    for(const side of [-1,1]) piece(side*(p.w*.48),.15,0,.055,.055,p.l*.72,glow,5);
    piece(0,.14,p.l*.34,p.w*.62,.045,.055,glow,5);
    piece(0,.14,-p.l*.34,p.w*.62,.045,.055,glow,5);
  }
  for(const side of [-1,1]){
    for(const end of [-1,1]){
      const x=side*(p.w*.49+(big?.16:0)),z=end*p.l*.295,y=big?.55:.34;
      const wx=c.x+x*v+z*s,wz=c.z-x*s+z*v;
      oval(dst,wx,y,wz,big?.32:.22,y,big?.57:.36,steel,yaw);
      oval(dst,wx+side*.17*v,y,wz-side*.17*s,.035,y*.51,big?.30:.19,rgb(150,158,165),yaw);
    }
    piece(side*p.w*.32,.55,p.l*.499,.37,.13,.08,paint,5);
    piece(side*p.w*.34,.56,-p.l*.499,.34,.14,.07,red,c.braking?5:2);
  }
  drawOpenableCarDetails(dst,c,piece,p);
}
function makeJourney(from,next){
  let points=[{x:from.x,z:from.z}];
  if(from.kind==="train"){
    const a=railLines[from.line-1],b=railLines[next.line-1];
    if(a&&b){
      const bridge=bridges.at(-1),track=bridge-widthsX[xs.indexOf(bridge)]*.28;
      points.push({x:from.x,z:a.z});
      if(a!==b)points.push({x:track,z:a.z},{x:track,z:b.z});
      points.push({x:next.x,z:b.z});
    }
  }else points.push(...roadRoute(from,next).map(([x,z])=>({x,z})));
  points.push(next);
  const distances=[0];
  for(let i=1;i<points.length;i++) distances.push(distances[i-1]+dist(points[i-1],points[i]));
  const seconds=clamp(distances.at(-1)/(from.kind==="train"?47:34),4,14);
  return {time:seconds,total:seconds,next,kind:from.kind,points,distances,camera:null};
}
function updateJourney(){
  const t=transit,meters=clamp(1-t.time/t.total,0,1)*t.distances.at(-1);
  let i=t.distances.findIndex((d,j)=>j>0&&d>=meters);if(i<1)i=t.points.length-1;
  const a=t.points[i-1],b=t.points[i],f=(meters-t.distances[i-1])/Math.max(.01,t.distances[i]-t.distances[i-1]);
  t.camera={x:a.x+(b.x-a.x)*f,z:a.z+(b.z-a.z)*f,a:Math.atan2(b.x-a.x,b.z-a.z)};
}
function drawMetroScene(dst,t){
  if(!metroLevel&&!metroLiftRide&&dist(player,metroEntrance)>75) return;
  const x=metroEntrance.x,z=metroEntrance.z,floor=metroUnderground.floor;
  const accent=rgb(47,158,190);
  const liftY=metroLiftRide?metroLiftRide.fromY+(metroLiftRide.toY-metroLiftRide.fromY)*clamp(metroLiftRide.elapsed/metroLiftRide.total,0,1):metroLevel?floor:0;
  // Elevator cabin remains a separate lightweight dynamic mesh.
  box(dst,x,liftY,z,2.8,.16,2.8,steel,2);
  for(const side of [-1,1]) box(dst,x+side*1.24,liftY+.16,z,.10,2.25,2.45,glass,3);
  box(dst,x,liftY+2.41,z,2.65,.10,2.65,rgb(47,158,190),5);
  const trainX=x-5.6+Math.sin(t*.12)*.35,trainZ=z+5.2+Math.sin(t*.22)*.65;
  box(dst,trainX,floor+1.45,trainZ,3.5,2.55,10.2,rgb(55,92,115),2);
  box(dst,trainX,floor+1.95,trainZ,3.28,.85,8.7,glass,3);
  box(dst,trainX,floor+.22,trainZ,3.38,.14,9.9,steel,2);
  for(const side of [-1,1]){
    box(dst,trainX+side*1.78,floor+1.30,trainZ,.09,1.9,9.2,accent,5);
    for(const dz of [-3.5,0,3.5]) box(dst,trainX+side*1.82,floor+1.38,trainZ+dz,.08,1.25,.12,gold,5);
  }
}
function drawJourney(dst){
  if(!transit?.camera) return;
  const c=transit.camera;
  if(transit.kind==="bus"){groundCarMesh(dst,{...c,kind:"bus",color:rgb(40,128,96),hp:100});return;}
  if(transit.kind==="ferry"){
    box(dst,c.x,-.34,c.z,4.6,.72,10.8,rgb(48,69,82),0,c.a);
    box(dst,c.x,.18,c.z,4.0,.38,9.7,paint,0,c.a);
    box(dst,c.x,.48,c.z,3.65,.48,6.2,glass,3,c.a);
    box(dst,c.x,1.02,c.z-1.7,2.4,.22,2.7,steel,0,c.a);
    box(dst,c.x,1.26,c.z-1.7,1.5,.25,.14,gold,5,c.a);
    return;
  }
  for(let j=0;j<2;j++){
    const x=c.x-Math.sin(c.a)*j*6,z=c.z-Math.cos(c.a)*j*6;
    box(dst,x,.20,z,2.05,2.2,5.8,rgb(193,176,144),0,c.a);
    box(dst,x,1.54,z,2.09,.5,5.22,glass,3,c.a);
    box(dst,x,2.4,z,2.06,.18,5.75,rgb(77,101,125),0,c.a);
  }
}
let doorTransfer=null;
function startTransfer(c){
  const a=c.driver||npc(c.x,c.z,"civilian");
  if(c.driver){c.driver=null;wanted(1,"Polis aracı alındı");}
  c.route=null;c.speed=0;c.slip=0;
  const s=Math.sin(c.a),v=Math.cos(c.a);
  a.x=c.x-v*.9;a.z=c.z+s*.9;a.a=c.a;a.stationary=true;
  setStreet(a,c.roadId);people.push(a);
  doorTransfer={c,a,t:0};
  sound(155,72,.15);
}
function stepTransfer(dt){
  const step=doorTransfer,c=step.c,a=step.a;
  step.t+=dt;
  slide(a,-Math.cos(c.a)*dt*2.75,Math.sin(c.a)*dt*2.75,.29);
  a.ejected=clamp(step.t/.42,0,1);
  if(step.t<.67)return;
  setStreet(player,c.roadId);
  Object.assign(player,{x:c.x,z:c.z,yaw:c.a,car:c,y:0,vy:0,vx:0,vz:0});
  a.recoverAt=simTime+2.7;doorTransfer=null;
}
function supplyPanel(){
  const catalog=[{id:1,name:"Enerji tabancası",price:0},{id:2,name:"Seri atıcı",price:190},
    {id:3,name:"Dürbünlü nişancı tüfeği",price:320},{id:4,name:"Dağılım atıcı",price:220},{id:5,name:"Darbe karabinası",price:280}];
  const buttons=catalog.map(item=>"<p><b>"+item.name+"</b> · "+(item.price?item.price+" $":"Başlangıç ekipmanı")+
    " · "+(weaponUnlocked(item.id)?"Alındı":"<button data-kit='"+item.id+"'>Satın al</button>")+"</p>").join("");
  panel("Ekipman ve Enerji Dükkânı", "<p>Oyuna özel ekipman ve kurgusal enerji araçları.</p>"+buttons+
    "<p>Yedek enerji / mühimmat paketi · 65 $</p><button id='ammoBuy'>Yedek paket al</button>",true);
  for(const button of document.querySelectorAll("[data-kit]")) button.onclick=()=>{
    const id=Number(button.dataset.kit),item=catalog.find(k=>k.id===id);
    if(!item||weaponUnlocked(id)){say("Bu ekipman zaten sende");return;}
    if(player.cash<item.price){say("Bu ekipman için "+item.price+" $ gerekiyor");return;}
    player.cash-=item.price;cityFlags["weapon"+id]=true;weapon=id;ammo[id]=kit[id][4];saveProgress(true);
    closePanel();say(item.name+" satın alındı");
  };
  $("ammoBuy").onclick=()=>{
    if(player.cash>=65){player.cash-=65;stash=spareAmmo();saveProgress(true);closePanel();say("Yedek enerji paketi yenilendi");}
    else {closePanel();say("Paket için 65 $ gerekiyor");}
  };
}

const kit=[["Yumruk",2.0,30,.39,0],["Enerji tabancası",33,30,.33,10],["Seri atıcı",27,17,.13,24],
           ["Dürbünlü nişancı tüfeği",92,70,1.05,4],
           ["Dağılım atıcı",15,72,.73,6],["Darbe karabinası",54,43,.26,14]];
const readyAmmo=()=>kit.map(item=>item[4]);
const spareAmmo=()=>[0,70,140,28,36,84];
const weaponUnlocked=index=>index===0||index===1||cityFlags["weapon"+index]===true;
function marketPanel(){
  panel("Mahalle Marketi", "<p>Market rafları, soğutucular ve kasa hizmeti.</p>"+
    "<p>Atıştırmalık · 20 $ <button id='marketSnack'>Satın al</button></p>"+
    "<p>İlk yardım paketi · 55 $ <button id='marketMed'>Satın al</button></p>"+
    "<p>Yol paketi · 75 $ <button id='marketTravel'>Satın al</button></p>",true);
  const buy=(id,cost,action,label)=>$(id).onclick=()=>{
    if(player.cash<cost){closePanel();say("Yetersiz bakiye · "+cost+" $");return;}
    player.cash-=cost;action();saveProgress(true);closePanel();say(label+" satın alındı");
  };
  buy("marketSnack",20,()=>{player.hp=Math.min(healthLimit(),player.hp+18);},"Atıştırmalık");
  buy("marketMed",55,()=>{player.hp=healthLimit();},"İlk yardım paketi");
  buy("marketTravel",75,()=>{player.hp=healthLimit();ammo=readyAmmo();stash=spareAmmo();},"Yol paketi");
}
function groceryPanel(){
  panel("Esnaf Bakkalı", "<p>Mahalle bakkalından taze yiyecek ve günlük ihtiyaçlarını al.</p>"+
    "<p>Sandviç · 15 $ <button id='groceryFood'>Al</button></p>"+
    "<p>Sağlık paketi · 45 $ <button id='groceryHealth'>Al</button></p>",true);
  $("groceryFood").onclick=()=>{if(player.cash<15){say("15 $ gerekiyor");return;}player.cash-=15;player.hp=Math.min(healthLimit(),player.hp+13);saveProgress(true);closePanel();say("Sandviç aldın");};
  $("groceryHealth").onclick=()=>{if(player.cash<45){say("45 $ gerekiyor");return;}player.cash-=45;player.hp=healthLimit();saveProgress(true);closePanel();say("Sağlığın yenilendi");};
}
function barberPanel(){
  const cuts=["Kısa kesim","Yan tarama","Dikenli model","Kıvırcık model"];
  panel("Mahalle Berberi", "<p>Saç kesimini seç. Her kesim 35 $.</p>"+
    cuts.map((name,i)=>"<button data-haircut='"+i+"'>"+name+" · 35 $</button>").join(" ")+ 
    "<p>Saç rengi · 20 $</p><button data-haircolor='dark'>Koyu</button> <button data-haircolor='brown'>Kahve</button> <button data-haircolor='light'>Açık</button>",true);
  for(const button of document.querySelectorAll("[data-haircut]")) button.onclick=()=>{
    if(player.cash<35){say("35 $ gerekiyor");return;}
    player.cash-=35;playerHairStyle=Number(button.dataset.haircut);saveProgress(true);closePanel();say(cuts[playerHairStyle]+" saçın oldu");
  };
  const hairColors={dark:rgb(42,35,32),brown:rgb(105,66,43),light:rgb(194,151,88)};
  for(const button of document.querySelectorAll("[data-haircolor]")) button.onclick=()=>{
    if(player.cash<20){say("20 $ gerekiyor");return;}
    player.cash-=20;playerHairColor=hairColors[button.dataset.haircolor];saveProgress(true);closePanel();say("Saç rengin değişti");
  };
}
function clothingPanel(){
  const rows=outfitCatalog.filter(item=>item.id>0).map(item=>{
    const owned=ownedOutfits.includes(item.id);
    return "<p><b>"+item.name+"</b> · "+item.price+" $ "+(owned?"<span style='color:#8fe0b7'>Satın alındı</span>":"<button data-buy-outfit='"+item.id+"'>Satın al</button>")+"</p>";
  }).join("");
  panel("Neon Moda · Kıyafet Dükkânı", "<p>Beğendiğin kıyafeti paranla satın al. Satın aldıkların soyunma kabininde kalıcı olarak açılır.</p>"+rows+
    "<button id='openFittingRoom'>Soyunma kabinine gir</button>",true);
  for(const button of document.querySelectorAll("[data-buy-outfit]")) button.onclick=()=>{
    const item=outfitCatalog.find(o=>o.id===Number(button.dataset.buyOutfit));
    if(!item||ownedOutfits.includes(item.id)) return;
    if(player.cash<item.price){say("Bu kıyafet için "+item.price+" $ gerekiyor");return;}
    player.cash-=item.price;ownedOutfits.push(item.id);saveProgress(true);
    say(item.name+" satın alındı. Soyunma kabininde giyebilirsin.");
    clothingPanel();
  };
  $("openFittingRoom").onclick=fittingRoomPanel;
}
function fittingRoomPanel(){
  const owned=outfitCatalog.filter(item=>ownedOutfits.includes(item.id));
  panel("Soyunma Kabini", "<p>Yalnızca satın aldığın kıyafetleri burada giyebilirsin.</p>"+
    owned.map(item=>"<p><button data-wear-outfit='"+item.id+"'>"+(equippedOutfitId===item.id?"✓ ":"")+item.name+" · Giy</button></p>").join("")+
    "<p>Şu anki kıyafet: "+(outfitCatalog.find(o=>o.style===playerOutfitStyle&&o.color.every((v,i)=>Math.abs(v-playerOutfitColor[i])<.003))?.name||"Özel kombin")+"</p>",true);
  for(const button of document.querySelectorAll("[data-wear-outfit]")) button.onclick=()=>{
    const item=outfitCatalog.find(o=>o.id===Number(button.dataset.wearOutfit));
    if(!item||!ownedOutfits.includes(item.id)) return;
    playerOutfitStyle=item.style;playerOutfitColor=[...item.color];equippedOutfitId=item.id;saveProgress(true);
    closePanel();say(item.name+" giyildi");
  };
}

function mallPanel(){
  panel("Neon Mega AVM", "<p>Mağazaları gez, yemek katında mola ver veya sinema bileti al.</p>"+
    "<p><button id='mallFood'>Yemek katında yemek · 25 $</button> <button id='mallCinema'>Sinema bileti · 40 $</button></p>"+
    "<p><button id='mallFashion'>AVM özel kombini · 85 $</button> <button id='mallBook'>Kitapçıdan kitap · 30 $</button></p>"+
    "<p>Meslek ilerlemesi: "+jobsCompleted+" tamamlanan iş.</p>",true);
  $("mallFood").onclick=()=>{if(player.cash<25){say("Yemek için 25 $ gerekiyor");return;}player.cash-=25;player.hp=Math.min(healthLimit(),player.hp+18);saveProgress(true);closePanel();say("Yemek katında mola verdin");};
  $("mallCinema").onclick=()=>{if(player.cash<40){say("Sinema bileti için 40 $ gerekiyor");return;}player.cash-=40;cityFlags.mallCinema=true;saveProgress(true);closePanel();say("Sinema bileti aldın · İyi seyirler!");};
  $("mallFashion").onclick=()=>{const id=5,item=outfitCatalog[id];if(ownedOutfits.includes(id)){closePanel();fittingRoomPanel();return;}if(player.cash<85){say("AVM kombini için 85 $ gerekiyor");return;}player.cash-=85;ownedOutfits.push(id);saveProgress(true);closePanel();say("AVM özel kombini satın alındı. Kıyafet mağazasındaki kabinde giyebilirsin.");};
  $("mallBook").onclick=()=>{if(player.cash<30){say("Kitap için 30 $ gerekiyor");return;}player.cash-=30;cityFlags.mallBook=true;saveProgress(true);closePanel();say("Kitap aldın · Koleksiyonuna eklendi");};
}

function sportCareerPanel(kind){
  const meta={
    football:{name:"Futbol Kariyeri",venue:"Boğaz Şehir Stadyumu",skill:"Pas, şut ve kaleye gol",emoji:"⚽"},
    volleyball:{name:"Voleybol Kariyeri",venue:"Neon Kapalı Voleybol Salonu",skill:"Servis, manşet ve smaç",emoji:"🏐"},
    basketball:{name:"Basketbol Kariyeri",venue:"Neon Basketbol Kapalı Arena",skill:"Top sürme, pas ve potaya atış",emoji:"🏀"}
  }[kind];
  if(!meta)return;
  const progress=sportProgress[kind]||0,level=Math.min(10,Math.floor(progress/3)+1);
  panel(meta.name,"<p>"+meta.emoji+" "+meta.venue+"</p><p>Oynanış: "+meta.skill+".</p>"+
    "<p>Kariyer seviyesi: <b>"+level+"/10</b> · Gelişim puanı: "+progress+"</p>"+
    "<p>Maç doğrudan sahada oynanır. WASD ile hareket et, ok tuşlarıyla yönünü ayarla; P ile takım arkadaşına pas ver veya P ile geri pas iste. Boşluk'u basılı tutup bırakarak şut / servis yap.</p>"+
    "<p><button id='sportStartGame'>Sahaya çık / maça katıl</button> <button id='sportStartMiniGame'>Mini oyunu başlat</button></p>"+
    "<p>Üç branşta da serbestçe oynayabilir, maç ve kariyer puanı kazanabilirsin.</p>",true);
  $("sportStartGame").onclick=()=>beginPlayableSport(kind);
  $("sportStartMiniGame").onclick=()=>startSportsMiniGame(kind);
}

function beginPlayableSport(kind){
  const spots={football:stadiumSpot,volleyball:volleyballSpot,basketball:basketballSpot};
  const spot=spots[kind];if(!spot)return;
  const startZ=spot.z+(kind==="football"?-13:kind==="basketball"?-5.6:-5.6);
  const actors=[];
  for(let team=0;team<2;team++) for(let i=0;i<3;i++){
    const a=npc(spot.x+(i-1)*4.2,startZ+(team?8:-2.5),"civilian",team*3+i);
    a.sportAI=true;a.sportKind=kind;a.sportTeam=team;a.sportSlot=i;a.job=kind==="football"?"Futbolcu":kind==="basketball"?"Basketbolcu":"Voleybolcu";
    a.outfitColor=team?rgb(188,69,57):rgb(45,105,167);a.activity="run";a.sportJumpUntil=0;actors.push(a);
  }
  activeSportMatch={kind,spot,actors,score:0,attempts:0,charging:false,chargeAt:0,resetAt:0,
    lastResult:"Saha senin · P: pas · Boşluk: şut",userSide:-1,userTeam:0,ballHolder:"player",passTarget:null,
    ball:{x:player.x,y:kind==="football"?.32:1.18,z:startZ+.85,vx:0,vy:0,vz:0,moving:false,previousZ:startZ+.85},lastPointAt:0};
  Object.assign(player,{x:spot.x,z:startZ,yaw:0,pitch:0,y:0,vy:0,vx:0,vz:0,floorY:0,stair:null,car:null,plane:null});
  activeSportMatch.userSide=player.z<spot.z?-1:1;
  activeSportMatch.userTeam=activeSportMatch.userSide===-1?0:1;
  thirdPerson=true;keys.clear();aiming=false;coverActive=false;jumpRequested=false;setStreet(player,undefined);
  playing=true;$("menu").hidden=true;canvas.tabIndex=0;canvas.focus();
  $("cityPanel").hidden=true;$("sportsMiniGame").hidden=true;$("sportHUD").hidden=false;
  const names={football:"FUTBOL · 3v3 SAHA MAÇI",basketball:"BASKETBOL · 3v3 ARENA MAÇI",volleyball:"VOLEYBOL · 3v3 SALON MAÇI"};
  $("sportHudTitle").textContent=names[kind];
  $("sportHudHelp").textContent="WASD hareket · Ok tuşları yön · P: takım arkadaşına pas / geri pas · Boşluk basılı tut / bırak: şut veya servis · Esc: sahadan çık";
  updateSportHud();say(names[kind]+" başladı · Takım arkadaşların topa göre pozisyon alıyor");
}

function endPlayableSport(){
  if(!activeSportMatch)return;
  const g=activeSportMatch,score=g.score;activeSportMatch=null;$("sportHUD").hidden=true;keys.clear();saveProgress(true);
  say("Saha oyunu bitti · "+score+" sayı / gol · Kariyer puanın kaydedildi");
}
function updateSportHud(){
  const g=activeSportMatch;if(!g)return;
  const titles={football:"Gol",basketball:"Sayı",volleyball:"Set sayısı"};
  const power=g.charging?clamp((performance.now()-g.chargeAt)/1250,0,1):0;
  $("sportHudScore").textContent=titles[g.kind]+": "+g.score+" · Kariyer: "+(sportProgress[g.kind]||0)+" · Deneme: "+g.attempts+" · Güç: "+Math.round(power*100)+"% · "+g.lastResult;
}
function launchSportBall(){
  const g=activeSportMatch;if(!g||!g.charging||g.ball.moving)return;
  if(g.ballHolder&&g.ballHolder!=="player"){
    g.charging=false;g.lastResult="Top takım arkadaşında · P ile geri pas iste";updateSportHud();return;
  }
  const held=clamp((performance.now()-g.chargeAt)/1250,0,1),power=.25+held*.75;
  const b=g.ball,s=g.spot,angle=player.yaw;
  b.x=player.x+Math.sin(angle)*.82;
  b.z=player.z+Math.cos(angle)*.82;
  b.y=g.kind==="football"?.34:g.kind==="basketball"?1.18:1.55;
  let targetX,targetZ,targetY,flightTime;
  if(g.kind==="basketball"){
    const end=Math.cos(angle)>=0?1:-1;
    const hoopZ=s.z+end*7.38,idealPower=.70;
    targetX=s.x+clamp(Math.sin(angle)*.42,-.34,.34)+(power-idealPower)*1.7;
    targetZ=hoopZ+end*(1.25+(power-idealPower)*3.0);
    targetY=2.58;flightTime=1.34;
  }else if(g.kind==="volleyball"){
    const targetSide=-(g.userSide||(player.z<s.z?-1:1)),idealPower=.62;
    targetX=s.x+clamp(Math.sin(angle)*4.6,-4.8,4.8)+(power-idealPower)*2.0;
    targetZ=s.z+targetSide*(6.65+(power-idealPower)*3.1);
    targetY=.34;flightTime=1.22;
  }else{
    const end=Math.cos(angle)>=0?1:-1,idealPower=.65;
    targetX=s.x+clamp(Math.sin(angle)*3.0,-3.2,3.2)+(power-idealPower)*2.0;
    targetZ=s.z+end*(24.3+(power-idealPower)*5.5);
    targetY=.92;flightTime=1.45;
  }
  const dx=targetX-b.x,dz=targetZ-b.z;
  b.vx=dx/flightTime;b.vz=dz/flightTime;
  b.vy=(targetY-b.y+4.905*flightTime*flightTime)/flightTime;
  if(g.kind==="volleyball")b.vy=Math.max(5.1,b.vy);
  b.previousX=b.x;b.previousY=b.y;b.previousZ=b.z;b.moving=true;g.ballHolder=null;g.passTarget=null;g.attempts++;g.charging=false;g.lastResult="Şut / servis oyunda · takip et";
  sound(g.kind==="basketball"?320:g.kind==="volleyball"?430:220,g.kind==="basketball"?180:120,.12,.075);
  updateSportHud();
}

function sportPoint(points,message){
  const g=activeSportMatch;if(!g)return;
  g.score+=points;g.lastResult=message;g.lastPointAt=simTime;g.resetAt=simTime+1.15;
  const reward=points===2?38:30;player.cash+=reward;sportProgress[g.kind]=Math.min(99,(sportProgress[g.kind]||0)+1);jobsCompleted++;
  const b=g.ball;b.moving=false;b.vx=b.vy=b.vz=0;g.ballHolder="player";g.passTarget=null;
  sound(g.kind==="basketball"?760:660,g.kind==="basketball"?1080:920,.22,.09);
  saveProgress(true);say(message+" · +"+reward+" $ · Kariyer +1");updateSportHud();
}
function resetSportBall(){
  const g=activeSportMatch;if(!g)return;
  const b=g.ball;b.x=player.x+Math.sin(player.yaw)*.85;b.y=g.kind==="football"?.31:1.22;b.z=player.z+Math.cos(player.yaw)*.85;
  b.vx=b.vy=b.vz=0;b.moving=false;b.previousX=b.x;b.previousY=b.y;b.previousZ=b.z;
  g.ballHolder="player";g.passTarget=null;g.resetAt=0;g.lastResult="Top hazır · P pas · Boşluk şut / servis";updateSportHud();
}
function passSportBall(){
  const g=activeSportMatch;if(!g)return;
  const b=g.ball;
  if(b.moving){g.lastResult="Top hareket ediyor · pas için topu bekle";updateSportHud();return;}
  let fromX,fromZ,fromY,target=null,targetType="actor",targetX,targetZ,targetY;
  const holder=g.ballHolder;
  if(holder&&holder!=="player"&&Number.isFinite(holder.x)&&Number.isFinite(holder.z)){
    // Takım arkadaşındaki topu oyuncuya geri çağır.
    fromX=holder.x;fromZ=holder.z;fromY=g.kind==="football"?.42:g.kind==="basketball"?1.35:1.85;
    targetType="player";targetX=player.x+Math.sin(player.yaw)*.25;targetZ=player.z+Math.cos(player.yaw)*.25;
    targetY=g.kind==="football"?.42:g.kind==="basketball"?1.25:1.75;
  }else{
    const team=g.userTeam===1?1:0;
    const mates=(g.actors||[]).filter(a=>a&&a.sportTeam===team&&Number.isFinite(a.x)&&Number.isFinite(a.z));
    if(!mates.length){g.lastResult="Pas atacak takım arkadaşı bulunamadı";updateSportHud();return;}
    const fx=Math.sin(player.yaw),fz=Math.cos(player.yaw);
    mates.sort((a,b)=>{
      const ax=a.x-player.x,az=a.z-player.z,bx=b.x-player.x,bz=b.z-player.z;
      const da=Math.hypot(ax,az),db=Math.hypot(bx,bz);
      const pa=(ax*fx+az*fz)/Math.max(.01,da),pb=(bx*fx+bz*fz)/Math.max(.01,db);
      return da+(pa<-.25?7:0)- (db+(pb<-.25?7:0));
    });
    target=mates[0];fromX=player.x;fromZ=player.z;fromY=g.kind==="football"?.38:g.kind==="basketball"?1.2:1.35;
    targetX=target.x;targetZ=target.z;targetY=g.kind==="football"?.48:g.kind==="basketball"?1.35:1.95;
  }
  const dx=targetX-fromX,dz=targetZ-fromZ,distance=Math.hypot(dx,dz);
  const flightTime=clamp(distance/(g.kind==="football"?13.5:g.kind==="basketball"?11.5:9.5),.48,1.25);
  b.x=fromX;b.y=fromY;b.z=fromZ;b.vx=dx/flightTime;b.vz=dz/flightTime;
  b.vy=(targetY-fromY+4.905*flightTime*flightTime)/flightTime;
  b.previousX=b.x;b.previousY=b.y;b.previousZ=b.z;b.moving=true;
  g.ballHolder=null;g.passTarget={type:targetType,actor:target,x:targetX,z:targetZ,y:targetY,startedAt:simTime,duration:flightTime};
  g.charging=false;g.attempts++;g.lastResult=targetType==="player"?"Takım arkadaşın geri pas atıyor!":"Takım arkadaşına pas gidiyor!";
  sound(g.kind==="basketball"?380:g.kind==="volleyball"?510:290,g.kind==="volleyball"?720:520,.16,.065);
  updateSportHud();
}
function ensureSportActors(g,kind){
  if(!g||!g.spot) return [];
  const existing=Array.isArray(g.actors)?g.actors:[];
  const bySlot=new Map();
  for(const a of existing){
    if(!a||!Number.isFinite(a.x)||!Number.isFinite(a.z)) continue;
    if((a.sportTeam===0||a.sportTeam===1)&&Number.isInteger(a.sportSlot)&&a.sportSlot>=0&&a.sportSlot<3){
      bySlot.set(a.sportTeam+":"+a.sportSlot,a);
    }
  }
  const result=[];
  const spot=g.spot;
  const job=kind==="football"?"Futbolcu":kind==="basketball"?"Basketbolcu":"Voleybolcu";
  for(let team=0;team<2;team++) for(let slot=0;slot<3;slot++){
    let actor=bySlot.get(team+":"+slot);
    if(!actor){
      const x=spot.x+(slot-1)*(kind==="football"?5.0:4.7);
      const z=spot.z+(team?1:-1)*(kind==="football"?11.5:5.5)+(slot===1?0:slot===0?-2.0:2.0);
      actor=npc(x,z,"civilian",team*3+slot+spot.x*.01);
      actor.name=job+" "+(team*3+slot+1);
      actor.job=job;
      actor.sportAI=true;
      actor.sportKind=kind;
      actor.sportTeam=team;
      actor.sportSlot=slot;
      actor.stationary=true;
      actor.outfitColor=team?rgb(188,69,57):rgb(45,105,167);
      actor.hairColor=rgb(47,42,38);
      actor.activity="run";
      if(Array.isArray(people)&&!people.includes(actor)) people.push(actor);
    }
    actor.sportAI=true;
    actor.sportKind=kind;
    actor.sportTeam=team;
    actor.sportSlot=slot;
    if(!Number.isFinite(actor.walk)) actor.walk=0;
    if(!Number.isFinite(actor.a)) actor.a=0;
    result.push(actor);
  }
  g.actors=result;
  return result;
}
function updateSportActors(actors,spot,ball,kind,dt,teamBias=0){
  if(!Array.isArray(actors)||!spot||!ball||!Number.isFinite(ball.x)||!Number.isFinite(ball.z))return;
  for(const a of actors){
    if(!a||!Number.isFinite(a.x)||!Number.isFinite(a.z)) continue;
    const team=a.sportTeam===1?1:0,slot=Number.isInteger(a.sportSlot)?a.sportSlot:0;
    let fx=spot.x+(slot-1)*4.1+(team?1:-1)*.8;
    let fz=spot.z+(team?5.6:-5.6)+(slot===1?0:slot===0?-2.2:2.2);
    const chase=slot===1?.78:.34;
    fx+=clamp((ball.x-spot.x)*chase,-5.2,5.2);
    fz+=clamp((ball.z-spot.z)*chase,-7.2,7.2);
    fx=clamp(fx,spot.x-(kind==="football"?14.5:9.7),spot.x+(kind==="football"?14.5:9.7));
    fz=clamp(fz,spot.z-(kind==="football"?22.0:8.4),spot.z+(kind==="football"?22.0:8.4));
    const dx=fx-a.x,dz=fz-a.z,len=Math.hypot(dx,dz),speed=kind==="football"?4.2:3.9;
    if(len>.08){const step=Math.min(len,speed*dt);a.x+=dx/len*step;a.z+=dz/len*step;a.walk+=step*7;a.activity="run";a.a=Math.atan2(ball.x-a.x,ball.z-a.z);}
    else{a.walk+=dt*1.2;a.activity="";a.a=Math.atan2(ball.x-a.x,ball.z-a.z);}
    if(a.sportJumpUntil>simTime){
      a.activity="sportsJump";
      const remain=clamp((a.sportJumpUntil-simTime)/Math.max(.12,a.sportJumpDuration||.6),0,1);
      a.sportJumpHeight=Math.sin(remain*Math.PI)*.62;
    }else{a.sportJumpHeight=0;}
  }
}
function updateSports(dt){
  for(const kind of ["football","basketball","volleyball"]){
    const g=sportAISim[kind];
    if(!g||!g.spot)continue;
    if(activeSportMatch&&activeSportMatch.kind===kind)continue;
    if(!player||!Number.isFinite(player.x)||!Number.isFinite(player.z)||dist(player,g.spot)>145)continue;
    const actors=ensureSportActors(g,kind);
    if(!Array.isArray(g.score)||g.score.length!==2)g.score=[0,0];
    if(!Number.isInteger(g.owner))g.owner=0;
    // Possession is always 0 or 1. Never let a negative modulo create actor index -1/-2.
    g.owner=((g.owner%2)+2)%2;
    if(!g.ball||!Number.isFinite(g.ball.x)||!Number.isFinite(g.ball.y)||!Number.isFinite(g.ball.z)){
      g.ball={x:g.spot.x,y:kind==="football"?.36:kind==="basketball"?1.15:2.1,z:g.spot.z,vx:0,vy:0,vz:0};
    }
    const s=g.spot,b=g.ball;
    g.phase+=dt;
    if(g.flight&&(!g.flight.start||!g.flight.end||!Number.isFinite(g.flight.start.x)||!Number.isFinite(g.flight.end.x))){g.flight=null;g.nextAt=simTime;}
    if(!g.flight&&simTime>=g.nextAt){
      const team=g.owner;
      const teamActors=actors.filter(a=>a&&a.sportTeam===team&&Number.isFinite(a.x)&&Number.isFinite(a.z));
      const carrier=kind==="football"?teamActors[Math.floor(rand()*teamActors.length)]:teamActors.find(a=>a.sportSlot===1)||teamActors[0];
      if(!carrier){g.nextAt=simTime+.5;continue;}
      if(kind==="football"){
        const targetGoal=s.z+(team===0?22.8:-22.8);
        const goalShot=rand()<.32;
        const receiver=goalShot?null:(teamActors[Math.floor(rand()*teamActors.length)]||carrier);
        const tx=goalShot?s.x+(rand()-.5)*4.2:receiver.x+(rand()-.5)*1.8;
        const tz=goalShot?targetGoal:receiver.z+(rand()-.5)*1.6;
        g.flight={start:{x:carrier.x,z:carrier.z,y:.34},end:{x:tx,z:tz,y:goalShot?1.0:.38},startAt:simTime,duration:goalShot?1.35:.78,arc:goalShot?1.35:.42,team,goalShot,receiver};
        carrier.sportJumpUntil=goalShot?simTime+.45:simTime+.15;carrier.sportJumpDuration=goalShot?.45:.15;
      }else if(kind==="basketball"){
        const attackZ=s.z+(team===0?7.55:-7.55);
        const endX=s.x+(rand()-.5)*.85;
        g.flight={start:{x:carrier.x,z:carrier.z,y:1.2},end:{x:endX,z:attackZ,y:3.05},startAt:simTime,duration:1.02,arc:3.5,team,goalShot:true};
        carrier.sportJumpUntil=simTime+.72;carrier.sportJumpDuration=.72;
      }else{
        const targetTeam=1-team;
        const tx=s.x+(rand()-.5)*8.0,tz=s.z+(targetTeam===0?-5.4:5.4);
        g.flight={start:{x:carrier.x,z:carrier.z,y:2.05},end:{x:tx,z:tz,y:1.5},startAt:simTime,duration:1.18,arc:4.1,team,volley:true};
        carrier.sportJumpUntil=simTime+.62;carrier.sportJumpDuration=.62;
        g.hits=(Number.isInteger(g.hits)?g.hits:0)+1;
      }
      g.nextAt=simTime+2.0;
    }
    if(g.flight){
      const f=g.flight,p=clamp((simTime-f.startAt)/Math.max(.05,f.duration||1),0,1),e=p*p*(3-2*p);
      b.x=f.start.x+(f.end.x-f.start.x)*e;b.z=f.start.z+(f.end.z-f.start.z)*e;
      b.y=f.start.y+(f.end.y-f.start.y)*e+Math.sin(Math.PI*p)*(Number.isFinite(f.arc)?f.arc:0);
      if(p>=1){
        const scoringTeam=f.team===1?1:0;
        if(kind==="football"&&f.goalShot&&Math.abs(b.x-s.x)<3.7){g.score[scoringTeam]++;g.celebrateUntil=simTime+1.0;}
        if(kind==="basketball"&&f.goalShot&&Math.abs(b.x-s.x)<.95&&Math.abs(b.z-(s.z+(scoringTeam===0?7.55:-7.55)))<.85){g.score[scoringTeam]+=2;g.celebrateUntil=simTime+1.0;}
        if(kind==="volleyball"&&f.volley){
          if((g.hits||0)>=4){g.score[scoringTeam]++;g.celebrateUntil=simTime+.8;g.hits=0;}
        }
        // Change team once, only when the current flight has finished.
        g.flight=null;g.nextAt=simTime+.55;g.owner=1-scoringTeam;
      }
    }else{
      const team=g.owner===1?1:0;
      const carrier=actors.find(a=>a&&a.sportTeam===team&&a.sportSlot===1&&Number.isFinite(a.x)&&Number.isFinite(a.z));
      if(carrier){b.x=carrier.x;b.z=carrier.z+.38;b.y=kind==="football"?.34:kind==="basketball"?1.05+Math.abs(Math.sin(simTime*7))*.52:1.35+Math.abs(Math.sin(simTime*4))*.38;}
    }
    updateSportActors(actors,s,b,kind,dt);
  }
}
function updatePlayableSport(dt){
  const g=activeSportMatch;if(!g)return;
  const s=g.spot,b=g.ball;
  const halfX=g.kind==="football"?15.3:10.25,halfZ=g.kind==="football"?23.2:9.0;
  player.x=clamp(player.x,s.x-halfX,s.x+halfX);player.z=clamp(player.z,s.z-halfZ,s.z+halfZ);
  updateSportActors(g.actors,s,b,g.kind,dt);
  for(const a of g.actors){const dx=a.x-player.x,dz=a.z-player.z,d=Math.hypot(dx,dz);if(d<2.2){a.x=player.x+(d>.01?dx/d*2.2:2.2);a.z=player.z+(d>.01?dz/d*2.2:0);}}
  if(g.resetAt&&simTime>=g.resetAt){resetSportBall();return;}
  if(!b.moving){
    if(g.ballHolder&&g.ballHolder!=="player"&&Number.isFinite(g.ballHolder.x)&&Number.isFinite(g.ballHolder.z)){
      b.x=g.ballHolder.x;b.z=g.ballHolder.z+.34;
      b.y=g.kind==="football"?.38:g.kind==="basketball"?1.25+Math.abs(Math.sin(simTime*4))*.12:1.8+Math.abs(Math.sin(simTime*3))*.12;
    }else{
      g.ballHolder="player";
      const side=g.kind==="football"?.7:0;b.x=player.x+Math.sin(player.yaw)*.86+Math.cos(player.yaw)*side;b.z=player.z+Math.cos(player.yaw)*.86-Math.sin(player.yaw)*side;
      b.y=g.kind==="football"?.31:g.kind==="basketball"?1.10+Math.abs(Math.sin(simTime*7))*.25:1.22;
    }
    b.vx=b.vy=b.vz=0;updateSportHud();return;
  }
  b.previousX=b.x;b.previousY=b.y;b.previousZ=b.z;
  if(g.passTarget&&simTime-g.passTarget.startedAt>=g.passTarget.duration){
    const pass=g.passTarget;
    if(pass.type==="actor"&&pass.actor&&Number.isFinite(pass.actor.x)&&Number.isFinite(pass.actor.z)){
      g.ballHolder=pass.actor;b.x=pass.actor.x;b.z=pass.actor.z+.34;
      b.y=g.kind==="football"?.38:g.kind==="basketball"?1.25:1.8;
      g.lastResult="PAS TAMAM! Top takım arkadaşında · P ile geri iste";
    }else{
      g.ballHolder="player";b.x=player.x+Math.sin(player.yaw)*.55;b.z=player.z+Math.cos(player.yaw)*.55;
      b.y=g.kind==="football"?.38:g.kind==="basketball"?1.2:1.65;
      g.lastResult="Geri pas geldi! Boşluk ile devam et";
    }
    b.moving=false;b.vx=b.vy=b.vz=0;g.passTarget=null;updateSportHud();return;
  }
  b.x+=b.vx*dt;b.z+=b.vz*dt;b.y+=b.vy*dt;b.vy-=9.81*dt;
  if(g.kind==="basketball"){
    for(const end of [-1,1]){
      const hoopZ=s.z+end*7.38,rimY=3.155;
      if(b.previousY>=rimY&&b.y<rimY&&b.previousY!==b.y){
        const cross=(b.previousY-rimY)/(b.previousY-b.y);
        const crossX=b.previousX+(b.x-b.previousX)*cross;
        const crossZ=b.previousZ+(b.z-b.previousZ)*cross;
        if(Math.abs(crossX-s.x)<.48&&Math.abs(crossZ-hoopZ)<.42){sportPoint(2,"BASKET! Top çemberden yukarıdan aşağı geçti · +2 sayı");return;}
      }
      if(Math.abs(b.z-hoopZ)<.42&&Math.abs(b.x-s.x)<1.15&&b.y>3.15&&!(b.vy<0&&Math.abs(b.x-s.x)<.48)){b.vz=-b.vz*.42;b.vy=Math.max(1.0,b.vy*.38);g.lastResult="Top panyaya/çembere çarptı";}
    }
  }else if(g.kind==="volleyball"){
    if(Math.abs(b.z-s.z)<.18&&b.y<2.42){b.vz=-b.vz*.28;b.vy=Math.max(1.1,b.vy*.25);g.lastResult="Top fileye takıldı · yeniden dene";}
    if(b.y<=.31&&Math.abs(b.x-s.x)<10.0&&Math.abs(b.z-s.z)<8.8){
      if((b.z-s.z)*g.userSide<0){sportPoint(1,"VOLEYBOL SAYISI! Rakip sahaya düştü");return;}
      g.lastResult="Top kendi sahana düştü · tekrar dene";
    }
  }else{
    for(const end of [-1,1]){
      const goalZ=s.z+end*23.85;
      if((b.previousZ-goalZ)*(b.z-goalZ)<=0&&Math.abs(b.x-s.x)<3.66&&b.y>.12&&b.y<2.55){sportPoint(1,"GOOOL! Top ağlarda");return;}
    }
  }
  if(b.y<.31){b.y=.31;if(Math.abs(b.vy)>.8)b.vy=-b.vy*.22;else b.vy=0;b.vx*=Math.exp(-1.5*dt);b.vz*=Math.exp(-.38*dt);}
  if(Math.abs(b.x-s.x)>halfX+2||b.z>s.z+halfZ+4||b.z<s.z-halfZ-4||Math.hypot(b.vx,b.vz)<.62&&b.y<.36){
    b.moving=false;g.ballHolder="player";g.passTarget=null;g.resetAt=simTime+.72;g.lastResult="Top dışarı çıktı · yeni top geliyor";
  }
  updateSportHud();
}
function drawPlayableSport(dst,t){
  const g=activeSportMatch;if(!g)return;
  const b=g.ball;
  for(const actor of g.actors||[]) if(actor&&Number.isFinite(actor.x)&&Number.isFinite(actor.z)) personMesh(dst,actor,t);
  const ballColor=g.kind==="football"?rgb(245,244,232):g.kind==="basketball"?rgb(224,113,49):rgb(225,211,105);
  oval(dst,b.x,b.y,b.z,g.kind==="basketball"?.31:.37,g.kind==="basketball"?.31:.37,g.kind==="basketball"?.31:.37,ballColor,2);
  for(let i=0;i<5;i++){const a=i*Math.PI*2/5+t*.9;oval(dst,b.x+Math.cos(a)*.22,b.y+Math.sin(a)*.17,b.z+Math.sin(a)*.22,.065,.065,.065,steel,2);}
}

function startSportsMiniGame(kind){
  const names={football:"Penaltı Atışı",basketball:"Basketbol Serbest Atış",volleyball:"Voleybol Servisi"};
  sportsMiniGame={kind,attempts:5,score:0,aim:0,charging:false,chargeAt:0,lastPower:.62,lastResult:"",done:false,shot:null,startedAt:performance.now()/1000};
  $("sportsMiniTitle").textContent=names[kind]||"Spor Mini Oyunu";
  $("sportsMiniStatus").textContent=kind==="basketball"?"Basketbol: ← / → ile potayı hedefle. Boşluk veya ŞUT düğmesini basılı tutup bırak.":kind==="volleyball"?"Voleybol: hareketli hedef alanını yakala. Boşluk veya SERVİS düğmesini basılı tutup bırak.":"Penaltı: kalecinin hareketini izle. Boşluk tuşunu basılı tutup bırak.";
  $("sportsMiniReplay").hidden=true;
  $("sportsMiniGame").hidden=false;
  $("cityPanel").hidden=true;
  drawSportsMiniGame();
}
function closeSportsMiniGame(){
  sportsMiniGame=null;
  $("sportsMiniGame").hidden=true;
  $("cityPanel").hidden=false;
}
function replaySportsMiniGame(){if(sportsMiniGame) startSportsMiniGame(sportsMiniGame.kind);}
function adjustSportsAim(direction){
  if(!sportsMiniGame||sportsMiniGame.done) return;
  sportsMiniGame.aim=clamp(sportsMiniGame.aim+direction*.085,-1,1);
}
function resolveSportsMiniShot(g){
  const shot=g.shot;if(!shot)return;
  g.shot=null;g.attempts--;g.lastPower=shot.power;
  if(shot.success){
    g.score++;
    const reward=g.kind==="football"?58:g.kind==="basketball"?54:52;
    player.cash+=reward;sportProgress[g.kind]=Math.min(99,(sportProgress[g.kind]||0)+1);jobsCompleted++;
    g.lastResult=(g.kind==="football"?"GOL!":g.kind==="basketball"?"BASKET!":"SERVİS SAYISI!")+" +"+reward+" $ · +1 kariyer puanı";
    sound(g.kind==="basketball"?740:620,g.kind==="basketball"?1080:940,.20,.085);
    saveProgress(true);
  }else{
    g.lastResult=shot.netHit?"Top fileye takıldı!":"Iskaladın · Bir sonraki denemede hedefi ve gücü ayarla";
    sound(210,130,.16,.06);
  }
  if(g.attempts<=0){
    g.done=true;
    $("sportsMiniStatus").textContent="Oyun bitti · "+g.score+" / 5 başarılı vuruş. Kariyer puanı: "+(sportProgress[g.kind]||0)+".";
    $("sportsMiniReplay").hidden=false;
  }else $("sportsMiniStatus").textContent=g.lastResult+" · Kalan deneme: "+g.attempts;
}
function shootSportsMiniGame(powerOverride=null){
  const g=sportsMiniGame;if(!g||g.done||g.shot)return;
  const held=powerOverride===null?Math.max(0,(performance.now()-g.chargeAt)/1000):0;
  const power=powerOverride===null?clamp(.20+held*.67,.20,1.0):powerOverride;
  const time=performance.now()/1000-g.startedAt;
  const keeper=Math.sin(time*1.7+g.attempts*.61)*.37;
  const movingTarget=Math.sin(time*1.35+g.attempts)*.30;
  let success=false,netHit=false;
  if(g.kind==="football") success=Math.abs(g.aim-keeper)<.32&&power>.38&&power<.94;
  else if(g.kind==="basketball") success=Math.abs(g.aim)<.24&&power>.56&&power<.91;
  else {success=Math.abs(g.aim-movingTarget)<.29&&power>.38&&power<.89;netHit=power>.89||power<.28;}
  g.shot={started:performance.now(),duration:g.kind==="basketball"?1050:920,power,aim:g.aim,success,netHit,target:movingTarget,keeper};
  g.charging=false;g.lastPower=power;
  $("sportsMiniStatus").textContent=g.kind==="basketball"?"Top potaya doğru yükseliyor...":g.kind==="volleyball"?"Servis karşı sahaya ilerliyor...":"Top kaleye doğru gidiyor...";
}
function drawSportsMiniGame(){
  const g=sportsMiniGame;if(!g)return;
  const canvas2=$("sportsMiniCanvas"),ctx=canvas2.getContext("2d"),w=canvas2.width,h=canvas2.height;
  ctx.clearRect(0,0,w,h);
  const time=performance.now()/1000-g.startedAt;
  if(g.shot&&performance.now()-g.shot.started>=g.shot.duration) resolveSportsMiniShot(g);
  const shot=g.shot,flight=shot?clamp((performance.now()-shot.started)/shot.duration,0,1):0;
  const bg=ctx.createLinearGradient(0,0,0,h);bg.addColorStop(0,"#172b3d");bg.addColorStop(.55,"#294b57");bg.addColorStop(1,"#172a2a");ctx.fillStyle=bg;ctx.fillRect(0,0,w,h);
  // Stylized crowd and arena lights.
  for(let row=0;row<3;row++){
    ctx.fillStyle=["#243541","#30404b","#41505a"][row];ctx.fillRect(0,72+row*25,w,19);
    for(let i=0;i<38;i++){ctx.fillStyle=["#e6b76e","#89b8cb","#d88981","#d7d8c5"][(i+row*3)%4];ctx.beginPath();ctx.arc(14+i*25,80+row*25,4,0,Math.PI*2);ctx.fill();}
  }
  for(const lx of [70,890]){ctx.fillStyle="#fff4ca";ctx.shadowColor="#fff0bd";ctx.shadowBlur=24;ctx.fillRect(lx,24,8,72);ctx.shadowBlur=0;}
  const drawBall=(x,y,r,color,seam)=>{
    ctx.save();ctx.shadowColor="#0008";ctx.shadowBlur=12;ctx.shadowOffsetY=7;
    const grad=ctx.createRadialGradient(x-r*.35,y-r*.4,r*.1,x,y,r);grad.addColorStop(0,"#fff1cc");grad.addColorStop(.38,color);grad.addColorStop(1,seam);
    ctx.fillStyle=grad;ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2);ctx.fill();ctx.shadowBlur=0;ctx.shadowOffsetY=0;
    ctx.strokeStyle=seam;ctx.lineWidth=2.4;ctx.beginPath();ctx.arc(x,y,r*.82,-.95,.95);ctx.stroke();ctx.beginPath();ctx.arc(x,y,r*.82,Math.PI-.95,Math.PI+.95);ctx.stroke();ctx.beginPath();ctx.moveTo(x-r*.8,y);ctx.quadraticCurveTo(x,y-r*.42,x+r*.8,y);ctx.stroke();ctx.restore();
  };
  const person=(x,y,color,scale=1)=>{ctx.save();ctx.translate(x,y);ctx.scale(scale,scale);ctx.fillStyle=color;ctx.beginPath();ctx.arc(0,-38,12,0,Math.PI*2);ctx.fill();ctx.fillRect(-13,-26,26,38);ctx.strokeStyle=color;ctx.lineWidth=8;ctx.beginPath();ctx.moveTo(-8,8);ctx.lineTo(-15,34);ctx.moveTo(8,8);ctx.lineTo(16,34);ctx.moveTo(-9,-17);ctx.lineTo(-27,-2);ctx.moveTo(9,-17);ctx.lineTo(25,-4);ctx.stroke();ctx.restore();};
  if(g.kind==="football"){
    const turf=ctx.createLinearGradient(0,190,0,h);turf.addColorStop(0,"#368b50");turf.addColorStop(1,"#145b36");ctx.fillStyle=turf;ctx.fillRect(0,175,w,365);
    for(let i=0;i<10;i++){ctx.fillStyle=i%2?"#ffffff09":"#0a3d2810";ctx.fillRect(i*96,175,96,365);}
    ctx.strokeStyle="#eaf4e7";ctx.lineWidth=4;ctx.strokeRect(45,190,870,325);ctx.beginPath();ctx.moveTo(480,190);ctx.lineTo(480,515);ctx.stroke();ctx.beginPath();ctx.arc(480,352,68,0,Math.PI*2);ctx.stroke();
    ctx.strokeRect(310,190,340,115);ctx.strokeRect(385,190,190,55);ctx.strokeRect(395,180,170,10);
    ctx.fillStyle="#dbe7ea";ctx.fillRect(390,120,180,66);ctx.strokeStyle="#f5f5ed";ctx.strokeRect(390,120,180,66);
    ctx.strokeStyle="#fff";ctx.lineWidth=1;for(let x=400;x<570;x+=14){ctx.beginPath();ctx.moveTo(x,122);ctx.lineTo(x,184);ctx.stroke();}for(let y=132;y<185;y+=13){ctx.beginPath();ctx.moveTo(392,y);ctx.lineTo(568,y);ctx.stroke();}
    const kx=480+(shot?shot.keeper:Math.sin(time*1.7+g.attempts*.61)) * 110;
    person(480,310,"#f0c76f",.92);ctx.fillStyle="#f0c76f";ctx.fillRect(kx-31,148,62,26);
    person(480,455,"#f0eee1",1.12);
    let bx=480+(g.aim*110),by=438;
    if(shot){bx=bx+(535+shot.aim*180-bx)*flight;by=438+(179-438)*flight-Math.sin(Math.PI*flight)*(95+shot.power*85);}
    drawBall(bx,by,shot?15:18,"#f2f0e4","#26313a");
    ctx.fillStyle="#fff";ctx.font="bold 27px system-ui";ctx.fillText("PENALTI",34,47);
  }else if(g.kind==="basketball"){
    const floor=ctx.createLinearGradient(0,190,0,h);floor.addColorStop(0,"#d99a5f");floor.addColorStop(1,"#8b4e2e");ctx.fillStyle=floor;ctx.fillRect(0,170,w,370);
    for(let x=0;x<w;x+=80){ctx.strokeStyle="#693d2b55";ctx.lineWidth=2;ctx.beginPath();ctx.moveTo(x,170);ctx.lineTo(x,540);ctx.stroke();}
    ctx.strokeStyle="#f9e8c9";ctx.lineWidth=5;ctx.strokeRect(70,215,820,290);ctx.beginPath();ctx.moveTo(480,215);ctx.lineTo(480,505);ctx.stroke();ctx.beginPath();ctx.arc(480,360,90,0,Math.PI*2);ctx.stroke();
    ctx.beginPath();ctx.arc(770,360,170,Math.PI*.55,Math.PI*1.45);ctx.stroke();ctx.strokeRect(670,270,220,180);
    // Backboard, rim and net.
    ctx.fillStyle="#e7ecef";ctx.fillRect(772,105,15,112);ctx.strokeStyle="#fff";ctx.lineWidth=4;ctx.strokeRect(730,100,98,62);
    ctx.fillStyle="#ef7042";ctx.fillRect(766,140,25,6);ctx.strokeStyle="#ef7042";ctx.lineWidth=8;ctx.beginPath();ctx.ellipse(778,222,38,11,0,0,Math.PI*2);ctx.stroke();
    ctx.strokeStyle="#f5eee0";ctx.lineWidth=1.5;for(let i=-3;i<=3;i++){ctx.beginPath();ctx.moveTo(778+i*9,225);ctx.lineTo(778+i*6,280);ctx.stroke();}
    person(225,445,"#e9e8d6",1.35);person(795,365,"#547eaa",.95);
    let bx=240+g.aim*35,by=430;
    if(shot){bx=bx+(778+shot.aim*165-bx)*flight;by=430+(220-430)*flight-Math.sin(Math.PI*flight)*(115+shot.power*115);}
    // Aiming guide to the hoop.
    ctx.strokeStyle="#fff4c4aa";ctx.setLineDash([8,9]);ctx.lineWidth=3;ctx.beginPath();ctx.moveTo(240,410);ctx.lineTo(778+g.aim*165,220);ctx.stroke();ctx.setLineDash([]);
    drawBall(bx,by,shot?18:21,"#ed873c","#63351e");
    ctx.fillStyle="#fff";ctx.font="bold 27px system-ui";ctx.fillText("BASKETBOL · SERBEST ATIŞ",34,47);
  }else{
    const floor=ctx.createLinearGradient(0,190,0,h);floor.addColorStop(0,"#dca96c");floor.addColorStop(1,"#a8663e");ctx.fillStyle=floor;ctx.fillRect(0,175,w,365);
    ctx.strokeStyle="#fff4e5";ctx.lineWidth=5;ctx.strokeRect(50,190,860,330);ctx.beginPath();ctx.moveTo(480,190);ctx.lineTo(480,520);ctx.stroke();
    // Net, poles and antennae.
    ctx.fillStyle="#e8e8e4";ctx.fillRect(470,180,10,348);ctx.fillRect(462,180,26,9);ctx.fillRect(462,515,26,9);
    ctx.strokeStyle="#fff";ctx.lineWidth=2;for(let y=195;y<518;y+=16){ctx.beginPath();ctx.moveTo(470,y);ctx.lineTo(490,y);ctx.stroke();}for(let x=457;x<=495;x+=9){ctx.beginPath();ctx.moveTo(x,186);ctx.lineTo(x,520);ctx.stroke();}
    ctx.fillStyle="#e5e8e3";ctx.fillRect(465,165,30,7);
    person(205,440,"#286ca0",1.3);person(750,390,"#bb4e51",1.1);person(850,390,"#b84c50",1.1);
    const target=shot?shot.target:Math.sin(time*1.35+g.attempts)*.30;
    const targetX=755+target*300;
    ctx.strokeStyle="#f7e5a5";ctx.lineWidth=4;ctx.beginPath();ctx.ellipse(targetX,315,48,28,0,0,Math.PI*2);ctx.stroke();
    let bx=205+g.aim*45,by=420;
    if(shot){bx=bx+(755+shot.aim*230-bx)*flight;by=420+(315-420)*flight-Math.sin(Math.PI*flight)*(100+shot.power*105);}
    drawBall(bx,by,shot?17:20,"#e9d96e","#275f91");
    ctx.fillStyle="#fff";ctx.font="bold 27px system-ui";ctx.fillText("VOLEYBOL · SERVİS",34,47);
  }
  const power=g.charging?clamp((performance.now()-g.chargeAt)/1000/1.5,0,1):g.lastPower;
  ctx.fillStyle="rgba(8,16,24,.78)";ctx.fillRect(34,465,310,34);ctx.fillStyle=power>.82?"#e88961":"#f0d37b";ctx.fillRect(38,469,302*power,26);
  ctx.fillStyle="#fff";ctx.font="bold 18px system-ui";ctx.fillText("GÜÇ",354,490);
  ctx.fillText("Deneme: "+(5-g.attempts)+(shot?" · Top oyunda":"")+"     İsabet: "+g.score,34,530);
  ctx.fillText("Hedef: "+(g.aim<-.05?"Sol":g.aim>.05?"Sağ":"Orta"),640,490);
  if(shot&&flight>.82){ctx.fillStyle=shot.success?"#b7f4c8":"#ffd3a8";ctx.font="bold 22px system-ui";ctx.fillText(shot.success?"İSABET!":"SONUÇ BEKLENİYOR",660,90);}
}
$("sportsMiniBack").onclick=closeSportsMiniGame;
$("sportsMiniReplay").onclick=replaySportsMiniGame;
$("sportsAimLeft").onclick=()=>adjustSportsAim(-1);
$("sportsAimRight").onclick=()=>adjustSportsAim(1);
const sportsShootButton=$("sportsMiniShoot");
sportsShootButton.addEventListener("pointerdown",e=>{if(!sportsMiniGame||sportsMiniGame.done||sportsMiniGame.shot)return;sportsMiniGame.charging=true;sportsMiniGame.chargeAt=performance.now();sportsShootButton.setPointerCapture?.(e.pointerId);e.preventDefault();});
window.addEventListener("pointerup",()=>{if(sportsMiniGame&&sportsMiniGame.charging){sportsMiniGame.charging=false;shootSportsMiniGame();}});
sportsShootButton.addEventListener("pointercancel",()=>{if(sportsMiniGame)sportsMiniGame.charging=false;});

let storyAnimationFrame=0,storyAnimationStart=0,storyReturnToGame=false;
function startStoryCinematic(returnToGame=Boolean(playing)){
  storyReturnToGame=Boolean(returnToGame);
  $("cityPanel").hidden=true;
  if(storyReturnToGame){playing=false;keys.clear();}
  $("menu").hidden=true;$("careerSelect").hidden=true;$("storyCinematic").hidden=false;
  $("storySkip").hidden=false;$("storyContinue").hidden=true;
  storyAnimationStart=performance.now();
  if(storyAnimationFrame) cancelAnimationFrame(storyAnimationFrame);
  drawStoryCinematic();
}
function finishStoryCinematic(){
  if(storyAnimationFrame) cancelAnimationFrame(storyAnimationFrame);
  storyAnimationFrame=0;$("storyCinematic").hidden=true;
  cityFlags.storyCinematicSeen=true;saveProgress(true);
  if(storyReturnToGame){playing=true;}else{$("menu").hidden=false;$("start").focus();}
  say("Kayıp Işıklar · Hikâye başlangıcı tamamlandı");
}
function drawStoryCinematic(){
  const canvas=$("storyCanvas"),ctx=canvas.getContext("2d"),w=canvas.width,h=canvas.height;
  const elapsed=(performance.now()-storyAnimationStart)/1000,scene=Math.min(2,Math.floor(elapsed/6.0)),local=elapsed-scene*6.0;
  const lines=[
    ["KAYIP IŞIKLAR · FIRTINA","Büyük fırtına Boğaz'ın enerji ağını bozdu. Köprülerin ışıkları söndü, vapurlar iskelelere çekildi."],
    ["BAHADIR'IN BULDUĞU KART","Ertesi sabah Bahadır, sahil deposunda eski bir bakım kartı buldu. Kartta orman sinyal kulesine ait bir frekans vardı."],
    ["NEON CITY'NİN UMUDU","Kule yeniden çalışınca enerji dalgası iki yakaya yayıldı. Şimdi köprüleri, mahalleleri ve şehrin kalbini birlikte aydınlatma zamanı."]
  ];
  const sky=ctx.createLinearGradient(0,0,0,h);sky.addColorStop(0,scene===0?"#09172d":scene===1?"#142a40":"#17394a");sky.addColorStop(.65,scene===0?"#243a54":scene===1?"#3b5261":"#73a18f");sky.addColorStop(1,"#102d39");ctx.fillStyle=sky;ctx.fillRect(0,0,w,h);
  // Moon / storm glow.
  ctx.fillStyle=scene===0?"rgba(180,210,229,.45)":"rgba(255,218,151,.72)";ctx.beginPath();ctx.arc(scene===2?850:865,scene===0?115:105,scene===0?37:48,0,Math.PI*2);ctx.fill();
  // Distant skyline.
  for(let i=0;i<25;i++){
    const bx=i*48-8,bh=80+(i*37%125);
    ctx.fillStyle=scene===0?"#0b1b2b":scene===1?"#132b3a":"#254c50";
    ctx.fillRect(bx,350-bh,35,bh);
    for(let y=365-bh;y<342;y+=19)for(let x=bx+7;x<bx+30;x+=12){
      const lit=scene===2?((i+y)%3!==0):scene===0?((i+y)%5===0):((i+y)%9===0);
      ctx.fillStyle=lit?(scene===2?"#71f0ce":"#e7c57d"):"#172938";ctx.fillRect(x,y,4,6);
    }
  }
  // Bosphorus water and moving highlights.
  ctx.fillStyle=scene===0?"#102c43":"#174c5b";ctx.fillRect(0,365,w,255);
  for(let i=0;i<26;i++){
    const yy=390+i*8,shift=(elapsed*34+i*19)%w;
    ctx.strokeStyle=scene===2?"rgba(109,241,210,.38)":"rgba(168,211,229,.25)";ctx.lineWidth=1.5;
    ctx.beginPath();ctx.moveTo((shift+30)%w,yy);ctx.lineTo((shift+105)%w,yy);ctx.stroke();
  }
  // Suspension bridge silhouette, pylons and cables.
  ctx.strokeStyle=scene===2?"#70e8ce":"#9cb7c2";ctx.lineWidth=5;ctx.beginPath();ctx.moveTo(35,345);ctx.lineTo(1065,345);ctx.stroke();
  for(const px of [260,835]){
    ctx.fillStyle="#647f8d";ctx.fillRect(px-7,175,14,170);ctx.fillRect(px-30,190,60,9);
    ctx.strokeStyle=scene===2?"#8ef6d6":"#8ba9b7";ctx.lineWidth=2;
    ctx.beginPath();ctx.moveTo(px,194);ctx.quadraticCurveTo(px-90,280,35,345);ctx.moveTo(px,194);ctx.quadraticCurveTo(px+90,280,1065,345);ctx.stroke();
  }
  // Storm flashes in scene one; city blackout in scene two.
  if(scene===0){
    ctx.strokeStyle="rgba(225,239,248,.65)";ctx.lineWidth=3;ctx.beginPath();ctx.moveTo(740,15);ctx.lineTo(710,82);ctx.lineTo(739,82);ctx.lineTo(690,155);ctx.stroke();
    ctx.fillStyle="rgba(10,18,29,.30)";ctx.fillRect(0,0,w,h);
  }
  if(scene===1){
    // Bahadır silhouette and the glowing maintenance card.
    ctx.fillStyle="#101c27";ctx.beginPath();ctx.arc(345,320,27,0,Math.PI*2);ctx.fill();ctx.fillRect(322,346,46,112);
    ctx.fillStyle="#d0ad75";ctx.fillRect(370,382,24,34);ctx.shadowColor="#6ef1d0";ctx.shadowBlur=22;ctx.fillStyle="#8effdb";ctx.fillRect(373,384,17,25);ctx.shadowBlur=0;
    ctx.fillStyle="#d8e9e6";ctx.font="bold 20px system-ui";ctx.fillText("BAHADIR",295,490);
  }
  if(scene===2){
    // Forest silhouette and signal tower sending light to the bridge.
    for(let i=0;i<18;i++){
      const tx=25+i*58,th=80+(i*31%75);ctx.fillStyle="#123c36";ctx.beginPath();ctx.moveTo(tx,375-th);ctx.lineTo(tx-27,390);ctx.lineTo(tx+28,390);ctx.closePath();ctx.fill();
    }
    ctx.strokeStyle="#d6e6cf";ctx.lineWidth=5;ctx.beginPath();ctx.moveTo(135,365);ctx.lineTo(135,210);ctx.moveTo(105,270);ctx.lineTo(165,270);ctx.stroke();
    ctx.shadowColor="#79ffe0";ctx.shadowBlur=32;ctx.fillStyle="#8ffff0";ctx.beginPath();ctx.arc(135,205,13+Math.sin(elapsed*5)*3,0,Math.PI*2);ctx.fill();ctx.shadowBlur=0;
    const pulse=(elapsed*190)%980;ctx.strokeStyle="rgba(120,255,223,.7)";ctx.lineWidth=4;ctx.beginPath();ctx.moveTo(145,210);ctx.quadraticCurveTo(440,90,Math.min(1060,145+pulse),335);ctx.stroke();
    for(let i=0;i<24;i++){const lx=25+i*45;ctx.fillStyle=i%2?"#74f0d1":"#ffd88e";ctx.fillRect(lx,330-(i*17%85),5,7);}
  }
  const fade=Math.min(1,Math.max(0,local/.8))*Math.min(1,Math.max(0,(6-local)/.8));
  ctx.fillStyle=`rgba(2,8,15,${.25+(1-fade)*.28})`;ctx.fillRect(0,0,w,h);
  ctx.fillStyle="#fff";ctx.textAlign="left";ctx.shadowColor="#000";ctx.shadowBlur=8;ctx.font="700 36px system-ui";ctx.fillText(lines[scene][0],54,82);ctx.shadowBlur=0;
  $("storyChapter").textContent=lines[scene][0];$("storyCaption").textContent=lines[scene][1];
  if(elapsed<18){storyAnimationFrame=requestAnimationFrame(drawStoryCinematic);}
  else{$("storySkip").hidden=true;$("storyContinue").hidden=false;}
}
$("storySkip").onclick=finishStoryCinematic;
$("storyContinue").onclick=finishStoryCinematic;

function forestSignalPanel(){
  if(cityFlags.forestSignal){
    panel("Orman Sinyal Kulesi", "<p>Eski vericiyi yeniden çalıştırdın. Kayıp Işıklar ağının ilk frekansını buldun.</p><p>Ödül: 300 $ · Hikâye ipucu kaydedildi.</p>",true);return;
  }
  panel("Orman Sinyal Kulesi", "<p>Gözetleme kulesinin tepesindeki eski fener, Boğaz'ın enerji ağıyla aynı ritimde yanıp sönüyor.</p><p>Vericiyi güvenli biçimde yeniden başlatıp kayıp sinyalin ilk parçasını çözebilirsin.</p><button id='activateForestSignal'>Sinyali yeniden başlat</button>",true);
  $("activateForestSignal").onclick=()=>{
    cityFlags.forestSignal=true;player.cash+=300;jobsCompleted++;saveProgress(true);closePanel();say("Kayıp Işıklar · İlk sinyal bulundu · +300 $");
  };
}
function storyPanel(){
  const signalDone=Boolean(cityFlags.forestSignal);
  panel("Neon City: Kayıp Işıklar", "<p><b>Bölüm 1 · Yeni Başlangıç:</b> Şehre yeni taşındın. Bahadır, sahil deposunda bulduğu eski bakım kartını sana emanet ediyor. Boğaz’ın enerji ağı büyük fırtınadan beri arızalı.</p>"+
    "<p><b>Bölüm 2 · Kayıp Frekans:</b> Şehir ormanındaki gözetleme kulesine çık. Eski vericiyi çalıştırıp ağın ilk sinyalini bul. Durum: "+(signalDone?"<b>Tamamlandı</b>":"<b>Bekliyor</b>")+".</p>"+
    "<p><b>Bölüm 3 · İki Yakanın Sırrı:</b> Terk edilmiş tüneldeki kayıtları incele, vapur iskelelerindeki enerji kutularını kontrol et ve köprü aydınlatmalarını yeniden devreye al.</p>"+
    "<p><b>Bölüm 4 · Şehre Hayat:</b> Mesleklerde çalış, spor kulübünde yüksel, mahalle sakinlerinin güvenini kazan ve stadyumun ışıklarını yeniden yak.</p>"+
    "<p><b>Bölüm 5 · Bahadır ile Yol Arkadaşlığı:</b> Y tuşuyla Bahadır’a seni takip etmesini, beklemesini veya aracına binmesini söyle. Onun yardımıyla şehrin farklı mahallelerini keşfet.</p>"+
    "<p><b>Final · Neon City:</b> Şehrin enerji ağını tamamla; Orman Sinyal Kulesi çalıştığında Boğaz köprülerinin ışıkları turkuaza döner. Her kariyer ve keşif, şehrin geleceğine katkı sağlar.</p>"+
    "<p><i>Bahadır’ın notu:</i> 'Bu şehir sadece binalardan ibaret değil. Onu yaşatan insanlar. Önce onları dinle.'</p>"+
    "<p><button id='storyReplay' type='button'>Hikâyeyi animasyonla yeniden izle</button></p>",false);
  $("storyReplay").onclick=()=>startStoryCinematic(Boolean(playing));
}
$("storyButton").onclick=storyPanel;

function starterHomePanel(){
  panel("Başlangıç Evi", "<p>Evini düzenle, dinlen ve yeni güne başla.</p><button id='homeRest'>Dinlen ve ikmal yap</button>"+homeLivingButtons(),true);
  bindHomeLiving();
  $("homeRest").onclick=()=>{player.hp=healthLimit();ammo=readyAmmo();stash=spareAmmo();reload=0;saveProgress(true);closePanel();say("Evinde dinlendin");};
}
function fireStationPanel(){
  panel("İtfaiye Merkezi", "<p>İtfaiye ekibi şehirdeki acil durumlara hazır.</p><p>Karakter ve yakındaki aracın bakım paketi · 90 $</p><button id='fireService'>Bakım al</button>",true);
  $("fireService").onclick=()=>{if(player.cash<90){say("90 $ gerekiyor");return;}player.cash-=90;player.hp=healthLimit();const nearby=cars.filter(c=>c.hp&&dist(c,fireStation)<7).sort((a,b)=>dist(a,fireStation)-dist(b,fireStation))[0];if(nearby) nearby.hp=vehicleLimit(nearby);saveProgress(true);closePanel();say("Acil bakım tamamlandı");};
}
function cavePanel(){
  panel("Gizemli Mağara", "<p>Duvarlarda parlayan kristaller ve eski bir keşif işareti var. Burayı keşfetmek için güvenli bir dinlenme noktası kullanabilirsin.</p><button id='caveRest'>Dinlen</button>",true);
  $("caveRest").onclick=()=>{player.hp=healthLimit();closePanel();say("Mağarada dinlendin");};
}
let playerHairColor=rgb(66,49,42),playerOutfitColor=rgb(48,103,140),playerHairStyle=0,playerOutfitStyle=0;
let playerGender="male",genderChosen=false,jobsCompleted=0;
let careerTrack="explorer",careerChosen=false;
let ownedOutfits=[0],equippedOutfitId=0;
let sportProgress={football:0,volleyball:0,basketball:0};
const outfitCatalog=[
  {id:0,name:"Başlangıç kombini",price:0,color:rgb(48,103,140),style:0},
  {id:1,name:"Spor takım forması",price:90,color:rgb(55,137,91),style:1},
  {id:2,name:"Neon kapüşonlu",price:120,color:rgb(112,76,137),style:2},
  {id:3,name:"Şehir ceketi",price:150,color:rgb(54,61,72),style:3},
  {id:4,name:"Eşofman takımı",price:110,color:rgb(158,67,61),style:4},
  {id:5,name:"Pembe şehir kombini",price:135,color:rgb(231,91,158),style:2},
  {id:6,name:"Boğaz spor forması",price:160,color:rgb(52,125,166),style:1}
];
const aircraft={x:runway.x,z:28,a:0,alt:0,speed:0};
const helicopter={x:-28,z:34,a:0,alt:21,rotor:0};
let stars=0,quiet=0,reinforce=0,lastFine=-10,stage=0,gate=0,rally=0,drones=[],tech=null;
let noisePulse=null,coverActive=false;
let streetEvent=null,nextStreetEventAt=32,streetEventsCompleted=0,propertyIncomeCycle=0;
let weapon=1,ammo=readyAmmo(),stash=spareAmmo(),reload=0,cooldown=0,hurt=0,punch=0,flash=0;
let punchCombo=0,lastPunch=-Infinity,punchDuration=.22,punchHeavy=false;
let sparks=[],shots=[],notice=0,audio,muted=false,playing=false;
const keys=new Set();
let aiming=false,airGate=0,engine=0,ending=null,thirdPerson=false,carCameraMode=0;
let jumpRequested=false;
let sportsMiniGame=null,activeSportMatch=null;
let radioOn=false,radioTimer=null,radioStep=0,sirenNextAt=0;
let radioLabel="Radyo Boğaz";
function say(t){$("notice").textContent=t;notice=3;}
function sound(a,b,length,volume=.07){
  if(muted||!audio||audio.state!=="running") return;
  const t=audio.currentTime,o=audio.createOscillator(),g=audio.createGain();
  o.type="triangle";o.frequency.setValueAtTime(a,t);o.frequency.exponentialRampToValueAtTime(b,t+length);
  g.gain.setValueAtTime(volume,t);g.gain.exponentialRampToValueAtTime(.001,t+length);
  o.connect(g).connect(audio.destination);o.start();o.stop(t+length);
}
function radioTone(freq,duration=.20,volume=.025){
  if(muted||!audio||audio.state!=="running") return;
  const now=audio.currentTime,osc=audio.createOscillator(),gain=audio.createGain(),filter=audio.createBiquadFilter();
  osc.type="triangle";osc.frequency.setValueAtTime(freq,now);filter.type="lowpass";filter.frequency.setValueAtTime(1250,now);
  gain.gain.setValueAtTime(.0001,now);gain.gain.linearRampToValueAtTime(volume,now+.025);gain.gain.exponentialRampToValueAtTime(.0001,now+duration);
  osc.connect(filter).connect(gain).connect(audio.destination);osc.start(now);osc.stop(now+duration+.02);
}
function stopRadio(){
  radioOn=false;if(radioTimer!==null){clearInterval(radioTimer);radioTimer=null;}
}
const stations=[
  ["Synthwave",260,"triangle",[110,165,220,165,131,196,262,196]],
  ["Lo-Fi Boğaz",430,"sine",[220,0,262,330,0,294,196,0]],
  ["Haber Bülteni",190,"square",[660,660,0,0,520,0,0,0]]];
const headlines=["Köprü trafiği yoğun","Polis devriyeleri artırıldı","Boğaz'da hava değişken"];
let station=-1;
function toggleRadio(){
  if(!player.car){stopRadio();station=-1;say("Radyo yalnızca araçtayken çalışır");return;}
  const Audio=window.AudioContext||window.webkitAudioContext;
  if(Audio&&!audio) audio=new Audio();
  if(audio) audio.resume().catch(()=>{});
  if(!radioOn) station=-1;
  stopRadio();
  if(++station>=stations.length){station=-1;say("Radyo kapatıldı");return;}
  const [name,ms,,notes]=stations[station];radioOn=true;radioStep=0;
  radioTimer=setInterval(()=>{
    if(!player.car){stopRadio();return;}
    const n=notes[radioStep++%notes.length];if(n)radioTone(n,ms/1100,.025);
    if(station===2&&radioStep%32===1)say("Haber: "+headlines[(radioStep>>5)%headlines.length]);
  },ms);
  say("Radyo · "+name);
}
function policeSirenTick(){
  if(!audio||muted||!stars||simTime<sirenNextAt) return;
  let nearest=Infinity;
  for(const c of cars) if(c.patrol&&c.hp&&c.driver) nearest=Math.min(nearest,dist(c,player));
  for(const a of people) if(a.role==="police"&&a.hp) nearest=Math.min(nearest,dist(a,player));
  if(nearest<58){const volume=.014+.035*(1-nearest/58);sound(simTime%1.0<.5?620:850,simTime%1.0<.5?880:590,.25,volume);}
  sirenNextAt=simTime+.33;
}
function wanted(add,reason){
  stars=Math.min(5,stars+add);quiet=0;
  say(reason+"  •  Aranma "+stars+"/5");
}
function clear(x,z,r=.40,floorY=0){
  const citySide=x>=cityBounds.west+r&&x<=cityBounds.east-r&&z>=cityBounds.south+r&&z<=cityBounds.north-r;
  const islandSide=(Math.hypot(x-islandSpot.x,z-islandSpot.z)<29-r)||
                   (Math.hypot(x-coralSpot.x,z-coralSpot.z)<21-r);
  const airSide=x>=96&&x<=166-r&&z>=15+r&&z<=96-r;
  if(!citySide&&!islandSide&&!airSide) return false;
  if(!islandSide&&Math.abs(z)<20+r&&!bridges.some(b=>Math.abs(x-b)<widthsX[xs.indexOf(b)]/2-r)) return false;
  const wallsClear=nearbyWalls(x,z,r).every(b=>Math.hypot(Math.max(0,Math.abs(x-b.x)-b.w/2),
                                   Math.max(0,Math.abs(z-b.z)-b.d/2))>=r);
  if(!wallsClear) return false;
  return nearbySolids(x,z).every(b=>{
    const overlapsHeight=b.y<=floorY+1.95&&b.y+b.h>=floorY+.28;
    return !overlapsHeight||!solidOverlaps(x,z,r,b);
  });
}
function floorRoom(x,z){
  return buildingFloors.find(b=>Math.abs(x-b.x)<b.w/2+.018&&Math.abs(z-b.z)<b.d/2+.018);
}
function inShaft(room,x,z){
  return room.levels>1&&x>room.shaftLeft&&x<room.shaftRight&&z>room.zLow&&z<room.zHigh;
}

let stairAssist=null;
function requestStairs(direction){
  if(player.car||player.plane||ending) return;
  if(stairAssist) return;
  const room=floorRoom(player.x,player.z);
  if(!room||room.levels<2){say("Kat değiştirmek için merdivenli bir binaya gir");return;}
  const floor=Math.round((player.floorY||0)/room.floorHeight);
  if(player.stair){
    const flight=player.stair.flight;
    const sign=Math.sign(flight.end-flight.start);
    stairAssist={room,points:[
      {x:flight.lane,z:direction>0?flight.end+sign*.32:flight.start-sign*.32,
       y:(flight.index+(direction>0?1:0))*room.floorHeight}
    ]};
    return;
  }
  const flight=room.stairs[direction>0?floor:floor-1];
  if(!flight){say(direction>0?"En üst kattasın":"Zemin kattasın");return;}
  const sign=Math.sign(flight.end-flight.start)*direction;
  const entrance=(direction>0?flight.start:flight.end)-sign*.32;
  const exit=(direction>0?flight.end:flight.start)+sign*.32;
  const side=player.x<(room.shaftLeft+room.shaftRight)/2?room.shaftLeft-.25:room.shaftRight+.25;
  const y=floor*room.floorHeight;
  stairAssist={room,points:[
    {x:side,z:player.z,y},{x:side,z:entrance,y},{x:flight.lane,z:entrance,y},
    {x:flight.lane,z:exit,y:(floor+direction)*room.floorHeight}
  ]};
}
function walkAssistedStairs(dt){
  const point=stairAssist.points[0];
  const dx=point.x-player.x,dz=point.z-player.z,dy=point.y-(player.floorY||0);
  const distance=Math.hypot(dx,dz,dy),step=Math.min(distance,dt*6.2);
  if(distance<=.03){
    player.x=point.x;player.z=point.z;player.floorY=point.y;
    stairAssist.points.shift();
    if(!stairAssist.points.length){player.stair=null;stairAssist=null;}
    return;
  }
  if(Math.abs(dx)+Math.abs(dz)>.05){
    const direction=Math.atan2(dx,dz);
    const delta=Math.atan2(Math.sin(direction-player.yaw),Math.cos(direction-player.yaw));
    player.yaw+=clamp(delta,-3.5*dt,3.5*dt);
  }
  player.x+=dx*step/distance;player.z+=dz*step/distance;
  player.floorY=(player.floorY||0)+dy*step/distance;
  player.y=0;player.vy=0;player.walk+=step*7;
}

function floorFlight(room,p,x,z){
  const level=Math.round((p.floorY||0)/room.floorHeight);
  for(const index of [level,level-1]){
    const flight=room.stairs[index];
    if(!flight||Math.abs(x-flight.lane)>flight.width*.53) continue;
    const entry=index===level?flight.start:flight.end;
    if(Math.abs(p.z-entry)<.75&&Math.abs(z-entry)<.90) return flight;
  }
  return null;
}
function canWalkFloor(p,x,z){
  if(p!==player&&!(p.floorY>0)) return true;
  if(p===player&&(player.car||player.plane)) return true;
  if(p.stair){
    const {room,flight}=p.stair;
    if(z>room.zLow&&z<room.zHigh) return Math.abs(x-flight.lane)<flight.width*.53;
  }
  const room=floorRoom(x,z);
  if(p.floorY>0&&room!==floorRoom(p.x,p.z)) return false;
  if(!room||!inShaft(room,x,z)) return true;
  return p===player&&Boolean(floorFlight(room,p,x,z));
}
function adjustFloor(p,oldZ){
  if(p!==player||p.car||p.plane) return;
  if(!p.stair){
    const room=floorRoom(p.x,p.z);
    if(!room||!inShaft(room,p.x,p.z)) return;
    const flight=floorFlight(room,{floorY:p.floorY,z:oldZ},p.x,p.z);
    if(!flight) return;
    p.stair={room,flight};
  }
  const {room,flight}=p.stair;
  const raw=(p.z-flight.start)/(flight.end-flight.start);
  p.floorY=(flight.index+clamp(raw,0,1))*room.floorHeight;
  if(raw<=0||raw>=1) p.stair=null;
}

function roadClearance(p,radius){
  if(p.car===true) return Math.max(1.12,Math.abs(Math.cos(p.a))*1.05+Math.abs(Math.sin(p.a))*1.86);
  return radius;
}
function enterRaisedRoad(p,x,z,radius){
  const eligible=p===player?!p.car&&!p.plane&&!p.stair&&!p.floorY:p.car===true&&!p.route;
  if(!eligible||Math.abs(p.z-z)<1e-7) return -1;
  return raisedStreets.findIndex(road=>{
    const enterSouth=p.z<=road.start&&z>road.start;
    const enterNorth=p.z>=road.end&&z<road.end;
    return (enterSouth||enterNorth)&&Math.abs(x-road.x)<=road.width/2-roadClearance(p,radius)-.10;
  });
}
function transitDepth(px,pz,cx,cz,halfX,halfZ){
  return Math.min(halfX-Math.abs(px-cx),halfZ-Math.abs(pz-cz));
}
function transitWouldBlock(x,z,radius,p){
  if(p!==player||p.car||p.plane||(p.floorY||0)>.45||Math.abs(streetHeight(p))>2.1) return false;
  const oldX=p.x,oldZ=p.z;
  for(const bus of cars){
    if(!bus.hp||bus.kind!=="bus"||Math.abs(streetHeight(bus)-streetHeight(p))>2.2) continue;
    const s=Math.sin(bus.a),c=Math.cos(bus.a);
    const depth=(px,pz)=>Math.min(
      1.225+radius-Math.abs((px-bus.x)*c-(pz-bus.z)*s),
      3.15+radius-Math.abs((px-bus.x)*s+(pz-bus.z)*c)
    );
    const before=depth(oldX,oldZ),after=depth(x,z);
    if(after>0&&(before<=0||after>=before-.001)) return true;
  }
  // Hareket eden trenin üç vagonu da gerçek çarpışma alanı kaplar.
  for(const line of railLines){
    const phase=(trainRenderTime*.048+line.line*.147)%2;
    const direction=phase<=1?1:-1;
    const center=line.start+(line.end-line.start)*(phase<=1?phase:2-phase);
    for(let i=0;i<3;i++){
      const carX=center-i*7.4*direction;
      const before=transitDepth(oldX,oldZ,carX,line.z,3.415+radius,1.15+radius);
      const after=transitDepth(x,z,carX,line.z,3.415+radius,1.15+radius);
      if(after>0&&(before<=0||after>=before-.001)) return true;
    }
  }
  return false;
}
function resolveTransitOverlap(){
  if(player.car||player.plane||(player.floorY||0)>.45||Math.abs(streetHeight(player))>2.1) return;
  for(const car of cars){
    if(!car.hp||Math.abs(streetHeight(car)-streetHeight(player))>2.2) continue;
    const hit=playerVehicleDepth(car,player.x,player.z,.42);
    if(hit.sideDepth<=0||hit.frontDepth<=0) continue;
    if(hit.sideDepth<hit.frontDepth){
      const push=Math.sign(hit.lateral||1)*(hit.sideDepth+.045);
      player.x+=push*hit.co;player.z-=push*hit.s;
    }else{
      const push=Math.sign(hit.longitudinal||1)*(hit.frontDepth+.045);
      player.x+=push*hit.s;player.z+=push*hit.co;
    }
    const impactSpeed=Math.abs(car.speed||0);
    if(impactSpeed>4&&simTime>=(player.carHitAt||0)){
      const injury=clamp(Math.round(impactSpeed*1.15),5,18);
      player.hp=Math.max(0,player.hp-injury);hurt=Math.max(hurt,.30);player.carHitAt=simTime+1.05;
      player.vx=(player.vx||0)+Math.sin(car.a)*Math.sign(hit.longitudinal||1)*2.2;
      player.vz=(player.vz||0)+Math.cos(car.a)*Math.sign(hit.longitudinal||1)*2.2;
      car.speed*=.88;sound(128,58,.17,.09);say("Trafik çarptı · -"+injury+" can");
    }
    return;
  }
  for(const line of railLines){
    const phase=(trainRenderTime*.048+line.line*.147)%2;
    const direction=phase<=1?1:-1;
    const center=line.start+(line.end-line.start)*(phase<=1?phase:2-phase);
    for(let i=0;i<3;i++){
      const carX=center-i*7.4*direction,dx=player.x-carX,dz=player.z-line.z;
      const sideDepth=3.415+.42-Math.abs(dx),frontDepth=1.15+.42-Math.abs(dz);
      if(sideDepth<=0||frontDepth<=0) continue;
      if(sideDepth<frontDepth) slide(player,Math.sign(dx||1)*(sideDepth+.025),0,.40);
      else slide(player,0,Math.sign(dz||1)*(frontDepth+.025),.40);
      return;
    }
  }
}
function coverAvailable(){
  return nearbySolids(player.x,player.z).some(b=>b.y<=1.95&&b.y+b.h>.65&&solidOverlaps(player.x,player.z,1.28,b));
}
function actorWouldBlock(p,x,z,radius){
  if(p!==player) return false;
  for(const a of people){
    if(activeSportMatch&&(a.companion||a.sportAI)) continue;
    if(!a.hp||a===p||Math.abs(streetHeight(a)-streetHeight(p))>1.5) continue;
    const separation=radius+(a.role==="drone"?.58:.34);
    if(Math.hypot(x-a.x,z-a.z)<separation) return true;
  }
  return false;
}
function streetPropBlocks(p,x,z,radius){
  if(!p||p.car===true) return false;
  return nearbyStreetProps(x,z,8).some(prop=>!prop.broken&&Math.hypot(x-prop.x,z-prop.z)<prop.radius+radius);
}
function isIslandGround(x,z){
  return Math.hypot(x-islandSpot.x,z-islandSpot.z)<29||Math.hypot(x-coralSpot.x,z-coralSpot.z)<21;
}
function isSwimmableWater(x,z){
  if(isIslandGround(x,z)) return false;
  const channel=x>cityBounds.west+10&&x<cityBounds.east-10&&Math.abs(z)<11.8;
  const eastern=x>cityBounds.east-18&&x<620&&z>-18&&z<coastAccess.north+22;
  return channel||eastern;
}
function moveStreetAxis(p,x,z,radius){
  const playerOnFoot=p===player&&!p.car&&!p.plane;
  const leavingWater=playerOnFoot&&p.swimming&&!isSwimmableWater(x,z);
  if(playerOnFoot&&isSwimmableWater(x,z)){
    p.x=x;p.z=z;p.swimming=true;p.y=-.38+Math.sin(simTime*3.0)*.025;p.vy=0;p.stair=null;setStreet(p,undefined);return;
  }
  // Kıyıya çıkarken tam çarpışma yarıçapı kaldırım kenarında takılmaya yol açabilir.
  // Küçük tolerans yalnızca sudan karaya geçiş adımında kullanılır.
  const moveRadius=leavingWater?Math.min(.18,Math.max(.12,radius*.42)):radius;
  if(streetPropBlocks(p,x,z,moveRadius)||vehicleSportZoneWouldBlock(p,x,z,moveRadius)||transitWouldBlock(x,z,moveRadius,p)||vehicleWouldBlock(x,z,moveRadius,p)||actorWouldBlock(p,x,z,moveRadius)) return;
  const road=roadAt(p);
  if(road){
    if(Math.abs(x-road.x)>road.width/2-roadClearance(p,moveRadius)-.10) return;
    if(z<=road.start||z>=road.end){
      if(!clear(x,z,moveRadius,p.floorY||0)) return;
      setStreet(p,undefined);
    }else if(streetSurface(road,z)<2.5&&!clear(x,z,moveRadius,p.floorY||0)) return;
    p.x=x;p.z=z;
    if(leavingWater){p.swimming=false;p.y=0;p.vy=0;}
    return;
  }
  if(!clear(x,z,moveRadius,p.floorY||0)||(!leavingWater&&!canWalkFloor(p,x,z))) return;
  const entry=enterRaisedRoad(p,x,z,moveRadius);
  if(entry>=0){
    setStreet(p,entry);
  }else if((p===player||p.car===true)&&!(p.floorY>0)&&!p.plane&&raisedStreets.some(candidate=>{
    const h=streetSurface(candidate,z);
    const current=streetSurface(candidate,p.z);
    const limit=p.kind==="bus"?3.1:p.car===true?2.45:2.05;
    const edge=candidate.width/2+.13,lateral=Math.abs(x-candidate.x),before=Math.abs(p.x-candidate.x);
    const escaping=current>.13&&current<limit&&(before<edge&&(h<current||lateral>before));
    return h>.13&&h<limit&&lateral<edge&&!escaping;
  })){
    return;
  }
  const oldZ=p.z;
  p.x=x;p.z=z;
  if(entry<0) adjustFloor(p,oldZ);
  if(leavingWater){p.swimming=false;p.y=0;p.vy=0;p.stair=null;}
}
function slide(p,dx,dz,r=.40){
  if(dx) moveStreetAxis(p,p.x+dx,p.z,r);
  if(dz) moveStreetAxis(p,p.x,p.z+dz,r);
}
function deckExit(c,x,z,r=.40){
  const road=roadAt(c);
  if(!road) return clear(x,z,r);
  return Math.abs(x-road.x)<road.width/2-r-.15&&z>=road.start&&z<=road.end&&
    Math.abs(streetSurface(road,z)-streetHeight(c))<.9;
}
function elevatedHint(){
  const road=roadAt(player.car||player);
  if(road) return road.name+" · "+streetHeight(player.car||player).toFixed(1)+" m yükseklik";
  for(const candidate of raisedStreets){
    if(Math.min(Math.hypot(player.x-candidate.x,player.z-candidate.start),
                Math.hypot(player.x-candidate.x,player.z-candidate.end))<14){
      return candidate.name+" · Mavi panonun yanındaki rampadan çık";
    }
  }
  return "";
}
function sight(a,b){
  if(b===player&&coverActive&&!player.car&&dist(a,b)>8) return false;
  if((roadAt(a)||roadAt(b))&&Math.abs(streetHeight(a)-streetHeight(b))>2.2) return false;
  if(roadAt(a)&&roadAt(a)===roadAt(b)) return true;
  const n=Math.ceil(dist(a,b)/.18);
  for(let i=1;i<n;i++){
    const t=i/n;
    if(!clear(a.x+(b.x-a.x)*t,a.z+(b.z-a.z)*t,.018)) return false;
  }
  return true;
}
function steer(a,b,speed,dt){
  const x=a.x,z=a.z,step=Math.min(speed*dt,dist(a,b));
  if(step<.012) return;
  const angle=Math.atan2(b.x-x,b.z-z);
  for(const turn of [0,.85,-.85,1.5,-1.5]){
    a.a=angle+turn;
    slide(a,step*Math.sin(a.a),step*Math.cos(a.a));
    if(Math.hypot(a.x-x,a.z-z)>.35*step) break;
  }
  a.walk+=Math.hypot(a.x-x,a.z-z)*5;
}
function signalState(light,axis){
  const phase=(simTime+light.offset)%16;
  if(axis==="z") return phase<6.2?"green":phase<7.4?"amber":"red";
  return phase>=8.2&&phase<14.2?"green":phase>=14.2?"amber":"red";
}
function greenFor(light,axis){return signalState(light,axis)==="green";}
function lightCrossing(x,z,car){
  const dx=car.x-x,dz=car.z-z,axis=Math.abs(dx)>Math.abs(dz)?"x":"z";
  if(Math.abs(dx)+Math.abs(dz)<.03) return null;
  return signals.find(l=>{
    const along=axis==="x"?dx:dz;
    const before=axis==="x"?x-l.x:z-l.z;
    const after=axis==="x"?car.x-l.x:car.z-l.z;
    const lateral=axis==="x"?car.z-l.z:car.x-l.x;
    const line=(axis==="x"?l.wx:l.wz)/2+.7;
    return Math.abs(lateral)<(axis==="x"?l.wz:l.wx)/2&&
      ((along>0&&before<=-line&&after>-line)||(along<0&&before>=line&&after<line));
  })||null;
}
function redCrossing(x,z,car){
  const l=lightCrossing(x,z,car);
  return Boolean(l&&!greenFor(l,Math.abs(car.x-x)>Math.abs(car.z-z)?"x":"z"));
}
function recordSignal(x,z,car){
  const l=lightCrossing(x,z,car);
  if(!l||(car.lastLight===l&&simTime-car.lastLightAt<1.3)) return;
  car.lastLight=l;car.lastLightAt=simTime;
  if(greenFor(l,Math.abs(car.x-x)>Math.abs(car.z-z)?"x":"z")){
    redRun=0;return;
  }
  redRun++;
  if(redRun===5){redRun=0;cityFlags.fiveRed=true;wanted(1,"Arka arkaya 5 kırmızı ışık");saveProgress(true);}
  else say("Arka arkaya kırmızı ışık: "+redRun+"/5");
}
function waitingAtRed(car){
  const dx=Math.sin(car.a),dz=Math.cos(car.a),axis=Math.abs(dx)>Math.abs(dz)?"x":"z";
  return signals.some(l=>{
    const x=l.x-car.x,z=l.z-car.z,forward=x*dx+z*dz,lateral=Math.abs(x*dz-z*dx);
    const line=(axis==="x"?l.wx:l.wz)/2+.7;
    return !greenFor(l,axis)&&forward>=line-.6&&forward<line+3.9&&lateral<2.4;
  });
}
function leaveCar(){
  const c=player.car;
  if(c.watercraft){
    const dock=ferryDocks.reduce((best,point)=>dist(c,point)<dist(c,best)?point:best,ferryDocks[0]);
    if(dist(c,dock)>7.2){say("Tekneden inmek için iskeleye yaklaş");return;}
    Object.assign(player,{x:dock.x,z:dock.z,yaw:c.a,car:null,vx:0,vz:0});
    c.speed=0;return;
  }
  for(const angle of [c.a+Math.PI/2,c.a-Math.PI/2,c.a+Math.PI,c.a]){
    const x=c.x+3*Math.sin(angle),z=c.z+3*Math.cos(angle);
    if(deckExit(c,x,z)){
      c.speed=0;c.steering=0;c.slip=0;
      setStreet(player,c.roadId);
      Object.assign(player,{x,z,car:null,vx:0,vz:0});
      return;
    }
  }
  say("İnmek için açık bir yere sür");
}
function carSwitch(){
  if(doorTransfer) return;
  if(stairAssist||(player.floorY||0)>.45){say("Araca binmek için zemin kata in");return;}
  if(player.plane){
    if(aircraft.alt>.25||aircraft.speed>3){say("İnmeden önce uçağı piste indir ve durdur");return;}
    player.plane=null;
    player.x=aircraft.x-2.3*Math.cos(aircraft.a);
    player.z=aircraft.z+2.3*Math.sin(aircraft.a);
    player.vx=player.vz=0;
    return;
  }
  if(player.car){leaveCar();return;}
  if(!roadAt(player)&&dist(aircraft,player)<5&&aircraft.alt<.25){
    Object.assign(player,{x:aircraft.x,z:aircraft.z,yaw:aircraft.a,pitch:0,y:0,vy:0,vx:0,vz:0,plane:aircraft});
    say("W gaz · S fren · A/D dön · Boşluk yüksel · Ctrl alçal");sound(83,185,.33);
    return;
  }
  const c=cars.filter(c=>c.hp&&dist(c,player)<4&&Math.abs(streetHeight(c)-streetHeight(player))<1.3).sort((a,b)=>dist(a,player)-dist(b,player))[0];
  if(!c){say("Bir araca yaklaş ve E'ye bas");return;}
  say(drivingProfile(c).name+" · Boşluk el freni · C kamerayı ortala");
  if(c.route||c.driver){startTransfer(c);return;}
  c.route=null;
  setStreet(player,c.roadId);
  Object.assign(player,{x:c.x,z:c.z,yaw:c.a,car:c,y:0,vy:0,vx:0,vz:0});
  sound(91,192,.25);
}

function damageCar(c,amount){
  if(!c.hp) return;
  c.hp=Math.max(0,c.hp-amount*(c.kind==='tank'?.63:1));
  garageSync(c);
  if(c.hp) return;

  const blastRadius=8.2;
  function blastDamage(target,peak){
    const d=dist(c,target);
    if(d>=blastRadius||Math.abs(streetHeight(target)-streetHeight(c))>2.1||!sight(c,target)) return 0;
    return Math.round(peak*(1-d/blastRadius));
  }

  c.speed=0;
  if(dist(c,player)<35) shake=.07;
  sound(145,33,.47,.15);
  for(let i=0;i<30;i++){
    const a=rand()*Math.PI*2,s=2+rand()*9;
    sparks.push({x:c.x,y:.6,z:c.z,vx:Math.sin(a)*s,vz:Math.cos(a)*s,
                 vy:2+rand()*7,life:.4+rand()*.72});
  }

  const passenger=player.car===c;
  const injury=passenger?48:blastDamage(player,62);
  if(passenger){leaveCar();player.car=null;}
  if(injury){
    player.hp=Math.max(0,player.hp-injury);
    hurt=Math.max(hurt,.32);
    say("Yakındaki patlamadan hasar aldın  −"+injury+" can");
  }

  if(c.driver) dropOfficer(c);
  for(const a of people){
    if(!a.hp) continue;
    const injury=blastDamage(a,69);
    if(injury) a.hp=Math.max(0,a.hp-injury);
  }
  for(const other of cars){
    if(other===c||!other.hp) continue;
    const damage=blastDamage(other,78);
    if(damage) damageCar(other,damage);
  }
}

function carDimensions(c){
  if(c.watercraft) return c.kind==="jetski"?{length:3.0,width:1.15}:{length:5.1,width:2.15};
  if(c.kind==="motorcycle") return {length:2.35,width:.92};
  if(c.kind==="truck") return {length:8.0,width:2.45};
  if(c.kind==="bus") return {length:6.25,width:2.45};
  if(c.kind==="minibus") return {length:4.85,width:2.15};
  if(c.kind==="tank") return {length:4.45,width:2.55};
  if(c.kind==="sport"||c.kind==="supra") return {length:4.05,width:2.02};
  return {length:3.85,width:2.0};
}
function playerVehicleDepth(c,x,z,radius=.42){
  const dims=carDimensions(c),s=Math.sin(c.a),co=Math.cos(c.a),dx=x-c.x,dz=z-c.z;
  const lateral=dx*co-dz*s,longitudinal=dx*s+dz*co;
  const sideDepth=dims.width*.5+radius-Math.abs(lateral);
  const frontDepth=dims.length*.5+radius-Math.abs(longitudinal);
  return {sideDepth,frontDepth,lateral,longitudinal,s,co,penetration:Math.min(sideDepth,frontDepth)};
}
function vehicleWouldBlock(x,z,radius,p){
  if(p!==player||p.car||p.plane||(p.floorY||0)>.45||Math.abs(streetHeight(p))>2.1) return false;
  for(const c of cars){
    if(!c.hp||Math.abs(streetHeight(c)-streetHeight(p))>2.2) continue;
    const before=playerVehicleDepth(c,p.x,p.z,radius),after=playerVehicleDepth(c,x,z,radius);
    const wasInside=before.sideDepth>0&&before.frontDepth>0;
    const enters=after.sideDepth>0&&after.frontDepth>0;
    if(enters&&(!wasInside||after.penetration>=before.penetration-.001)) return true;
  }
  return false;
}
function carsOverlap(a,b){
  const da=carDimensions(a),db=carDimensions(b);
  if(dist(a,b)>(da.length+db.length)*.58+1.3||Math.abs(streetHeight(a)-streetHeight(b))>2.2) return false;
  const sa=Math.sin(a.a),ca=Math.cos(a.a),sb=Math.sin(b.a),cb=Math.cos(b.a);
  const dx=b.x-a.x,dz=b.z-a.z;
  const axes=[[sa,ca],[ca,-sa],[sb,cb],[cb,-sb]];
  return axes.every(([x,z])=>{
    const ra=da.length*.5*Math.abs(x*sa+z*ca)+da.width*.5*Math.abs(x*ca-z*sa);
    const rb=db.length*.5*Math.abs(x*sb+z*cb)+db.width*.5*Math.abs(x*cb-z*sb);
    return Math.abs(dx*x+dz*z)<ra+rb-.10;
  });
}

function hitPedestrians(car,x,z,speed){
  const span=Math.hypot(car.x-x,car.z-z);
  if(span<.025||speed<3.4) return;
  const dx=(car.x-x)/span,dz=(car.z-z)/span;

  for(const a of people){
    if(!a.hp||Math.abs(streetHeight(a)-streetHeight(car))>1.6||(a.roadHit||0)>simTime) continue;
    const ax=a.x-x,az=a.z-z;
    const forward=ax*dx+az*dz,side=ax*dz-az*dx;
    if(forward<0||forward>span+1.98||Math.abs(side)>1.24||!sight(car,a)) continue;

    a.roadHit=simTime+1.05;
    a.hp=Math.max(0,a.hp-Math.round(9+speed*2.8));
    const away=side<0?-1:1;
    slide(a,dx*.7+dz*away*.86,dz*.7-dx*away*.86);

    if(player.car===car){
      a.hit=true;
      a.wait=.65;
      if(a.role==="police"){
        wanted(a.hp?1:2,a.hp?"Polise araçla çarptın":"Polis etkisiz hâle getirildi");
      }else if(a.role==="civilian"||a.role==="guard"){
        wanted(1,a.hp?"Yayaya araçla çarptın":"Yaya etkisiz hâle getirildi");
      }
      sound(148,72,.11,.052);
    }
    car.speed*=.86;
  }
}

function drivePlayer(dt,forward,steer){
  const car=player.car,profile=drivingProfile(car);
  const speed=car.speed||0,handbrake=keys.has("Space");
  car.fuel=Number.isFinite(car.fuel)?clamp(car.fuel,0,100):100;
  if(car.watercraft){
    const throttle=car.fuel>0?forward:Math.min(0,forward);
    const drag=.55+Math.abs(speed)*.025;
    if(throttle>0) car.speed=Math.min(profile.top,speed+profile.acceleration*dt);
    else if(throttle<0) car.speed=Math.max(-profile.reverse,speed-profile.acceleration*.58*dt);
    else car.speed-=Math.sign(speed)*Math.min(Math.abs(speed),drag*dt);
    car.a+=steer*dt*(.45+Math.min(1,Math.abs(car.speed)/profile.top)*.95);
    const nx=car.x+Math.sin(car.a)*car.speed*dt,nz=car.z+Math.cos(car.a)*car.speed*dt;
    const bosphorusWater=nx>cityBounds.west+4&&nx<cityBounds.east-4&&Math.abs(nz)<11.65;
    const eastAccessWater=nx>cityBounds.east-16&&nx<620&&nz>-18&&nz<coastAccess.north+22;
    const easternSea=nx>coastAccess.shore+2&&nx<620&&nz>coastAccess.south-12&&nz<coastAccess.north+12;
    const inWater=bosphorusWater||eastAccessWater||easternSea;
    if(inWater){car.x=nx;car.z=nz;}else{car.speed*=.38;car.a+=Math.PI*.12;}
    car.fuel=clamp(car.fuel-dt*(.025+Math.abs(car.speed)*.0025),0,100);
    player.x=car.x;player.z=car.z;player.yaw=car.a;return;
  }
  const reversing=(forward<0&&speed>.55)||(forward>0&&speed<-.55);
  car.braking=Boolean(handbrake||reversing||forward<0);
  const tune=customCars[car.registered||car.kind]||0;
  const paved=Boolean(roadAt(car)||xs.some((x,i)=>Math.abs(car.x-x)<widthsX[i]/2)||zs.some((z,i)=>Math.abs(car.z-z)<widthsZ[i]/2));
  const wetGrip=1-weatherAt(simTime).rain*.24;
  const surfaceGrip=(paved?1:(tune&2)?.92:.76)*wetGrip;
  car.boostCharge=car.boostCharge??1;
  const burst=(tune&1)&&forward>0&&keys.has("KeyB")&&car.boostCharge>.02;
  car.boostCharge=clamp(car.boostCharge+(burst?-.44:.13)*dt,0,1);
  const engineUpgrade=(tune&4)?1:0;
  const fuelFactor=car.fuel>0?1:.14;
  const limit=((keys.has("ShiftLeft")?profile.boost:profile.top)+engineUpgrade*6+(burst?8:0))*fuelFactor;

  // Motor kuvveti, fren ve hava direnci ayrı uygulanır; gaz kesilince araç aniden durmaz.
  const aerodynamicDrag=profile.coast+Math.abs(speed)*Math.abs(speed)*.0016;
  if(handbrake||reversing){
    const braking=profile.brake*(handbrake?1.28:1);
    car.speed=speed-Math.sign(speed)*Math.min(Math.abs(speed),braking*dt);
  }else if(forward>0){
    const engineForce=(profile.acceleration+engineUpgrade*2.4+(burst?8:0))*surfaceGrip*fuelFactor;
    car.speed=speed+clamp(limit-speed,-aerodynamicDrag*dt,engineForce*dt);
  }else if(forward<0){
    car.speed=Math.max(-profile.reverse,speed-profile.acceleration*.64*dt);
  }else{
    car.speed=speed-Math.sign(speed)*Math.min(Math.abs(speed),aerodynamicDrag*dt);
  }

  const rollingSpeed=Math.max(Math.abs(speed),Math.abs(car.speed));
  const wheelResponse=1-Math.exp(-dt*profile.steering);
  car.steering=(car.steering||0)+(steer-(car.steering||0))*wheelResponse;

  // Hız yükseldikçe direksiyon açısı ve lastiğin üretebildiği yanal kuvvet sınırlanır.
  const speedRatio=clamp(rollingSpeed/Math.max(1,profile.top),0,1);
  const wheelAngle=car.steering*(.52-.30*speedRatio)*(profile.steering/8);
  const wheelbase=2.65;
  const desiredYawRate=(car.speed/wheelbase)*Math.tan(wheelAngle)*surfaceGrip;
  const maxYawRate=profile.grip*8.2*surfaceGrip/Math.max(2,rollingSpeed);
  const yawRate=clamp(desiredYawRate,-maxYawRate,maxYawRate)*(handbrake?1.05:1);
  const turn=yawRate*dt;

  // Yanal kayma lastik tutuşuna göre sönümlenir; el freniyle kontrollü drift yapılabilir.
  const driftFactor=handbrake?1.08:paved?.22:(tune&2)?.18:.46;
  const lateralDamping=handbrake?1.45:paved?7.2:3.5;
  car.slip=clamp(((car.slip||0)-yawRate*car.speed*driftFactor*dt)*Math.exp(-lateralDamping*dt),-9,9);
  const targetRoll=car.kind==="motorcycle"?clamp(-yawRate*.48,-.46,.46):clamp(-yawRate*.18,-.16,.16);
  car.roll=(car.roll||0)+(targetRoll-(car.roll||0))*(1-Math.exp(-dt*8));
  car.a+=turn;
  player.yaw=keys.has("KeyC")?car.a:player.yaw+turn;

  const before={x:car.x,z:car.z},travel=Math.abs(car.speed)*dt;
  car.fuel=clamp(car.fuel-dt*(.018+Math.abs(car.speed)*.0042),0,100);
  moveCar(car,dt);
  if(player.car===car){
    player.x=car.x;player.z=car.z;setStreet(player,car.roadId);
    if(travel>.025&&dist(before,car)<travel*.24){
      const impactSpeed=Math.abs(car.speed);
      car.speed*=Math.exp(-9.5*dt);
      car.slip*=.35;
      if(impactSpeed>7&&(car.nextWallDamage||0)<simTime){
        car.nextWallDamage=simTime+.55;
        damageCar(car,clamp((impactSpeed-5)*.34,1.2,7));
        for(let i=0;i<5;i++){
          const a=rand()*Math.PI*2,s=1.5+rand()*3.0;
          sparks.push({x:car.x,y:.45+rand()*.45,z:car.z,vx:Math.sin(a)*s,vz:Math.cos(a)*s,vy:1+rand()*2,life:.22+rand()*.30});
        }
        say("Çarpışma! Aracın hasar aldı.");sound(115,64,.13,.08);
      }
    }
  }
}

function moveCar(c,dt){
  const x=c.x,z=c.z,level=c.roadId;
  const dx=(Math.sin(c.a)*c.speed+Math.cos(c.a)*(c.slip||0))*dt;
  const dz=(Math.cos(c.a)*c.speed-Math.sin(c.a)*(c.slip||0))*dt;
  const nextX=c.x+dx,nextZ=c.z+dz;
  for(const prop of nearbyStreetProps(nextX,nextZ,8)){
    if(prop.broken) continue;
    const near=Math.hypot(nextX-prop.x,nextZ-prop.z);
    if(near<prop.radius+1.35&&Math.abs(c.speed)>5.2){
      c.speed*=.72;c.slip*=.40;
      if(prop.staticDrawn){
        if((c.staticPropHitAt||0)<simTime){
          c.staticPropHitAt=simTime+.75;
          if(c===player.car){damageCar(c,Math.min(5,Math.abs(c.speed)*.11));say(prop.kind==="lamp"?"Sokak lambasına çarptın":"Banka çarptın");sound(150,62,.12,.07);}
        }
        continue;
      }
      prop.broken=true;
      if(c===player.car){
        damageCar(c,Math.min(5,Math.abs(c.speed)*.11));
        say(prop.kind==="lamp"?"Sokak lambasına çarptın":"Bankı devirdin");
        sound(150,62,.12,.07);
      }
      for(let i=0;i<4;i++) sparks.push({x:prop.x,y:.65+rand()*.6,z:prop.z,vx:(rand()-.5)*3,vz:(rand()-.5)*3,vy:1+rand()*2,life:.25+rand()*.22});
    }
  }
  slide(c,dx,dz,1.65);
  for(const other of cars){
    if(other===c||!other.hp) continue;
    const old=Math.hypot(x-other.x,z-other.z),d=dist(c,other);
    if(d>=old||!carsOverlap(c,other)) continue;
    // Trafik NPC'leri birbirine çarptığında itişme zinciri başlatmasın; arkadaki araç yumuşakça dursun.
    if(player.car!==c&&player.car!==other&&!c.patrol&&!other.patrol){
      c.x=x;c.z=z;setStreet(c,level);c.speed=Math.min(c.speed,Math.max(0,other.speed));
      c.slip=0;c.routeBlocked=(c.routeBlocked||0)+dt;break;
    }
    const cVX=Math.sin(c.a)*c.speed+Math.cos(c.a)*(c.slip||0);
    const cVZ=Math.cos(c.a)*c.speed-Math.sin(c.a)*(c.slip||0);
    const oVX=Math.sin(other.a)*other.speed+Math.cos(other.a)*(other.slip||0);
    const oVZ=Math.cos(other.a)*other.speed-Math.sin(other.a)*(other.slip||0);
    const velocityX=cVX-oVX,velocityZ=cVZ-oVZ;
    const impact=Math.round(Math.min(35,Math.hypot(velocityX,velocityZ)*1.45));
    const massOf=v=>v.kind==="tank"?6.5:v.kind==="bus"?3.8:(v.kind==="sport"||v.kind==="supra")?1.3:1.6;
    const massC=massOf(c),massOther=massOf(other),massTotal=massC+massOther;
    if(impact>3){
      const bx=other.x,bz=other.z,deck=other.roadId;
      slide(other,(c.x-x)*.82,(c.z-z)*.82,1.65);
      if(cars.some(p=>p!==c&&p!==other&&p.hp&&carsOverlap(other,p))){other.x=bx;other.z=bz;setStreet(other,deck);}
      other.pushX+=velocityX*(massC/massTotal)*.42;
      other.pushZ+=velocityZ*(massC/massTotal)*.42;
      c.pushX-=velocityX*(massOther/massTotal)*.16;
      c.pushZ-=velocityZ*(massOther/massTotal)*.16;
    }
    if(carsOverlap(c,other)){c.x=x;c.z=z;setStreet(c,level);}
    if(impact>=5&&c.bump<=0&&other.bump<=0){
      c.bump=other.bump=.65;
      sound(140,68,.16,.11);
      damageCar(c,impact);damageCar(other,impact);
    }
    c.speed*=1-.50*(massOther/massTotal);
    other.speed*=1-.50*(massC/massTotal);
    c.slip*=.42;other.slip*=.55;
    break;
  }
  if(c.hp) hitPedestrians(c,x,z,Math.abs(c.speed));
  if(player.car===c&&streetHeight(c)<2.05) recordSignal(x,z,c);
}
function traffic(dt){
  for(const c of cars){
    c.bump=Math.max(0,c.bump-dt);
    if(Math.abs(c.pushX)+Math.abs(c.pushZ)>.08){
      const x=c.x,z=c.z,level=c.roadId;
      slide(c,c.pushX*dt,c.pushZ*dt,1.65);
      if(cars.some(p=>p!==c&&p.hp&&carsOverlap(c,p)&&dist(c,p)<Math.hypot(x-p.x,z-p.z))){c.x=x;c.z=z;setStreet(c,level);}
      const drag=Math.exp(-4.4*dt);
      c.pushX*=drag;c.pushZ*=drag;
    }
    if(!c.hp||!c.route||c===player.car) continue;
    if(!Array.isArray(c.route)||c.route.length<2){c.route=null;c.point=0;c.speed=0;continue;}
    if(!Number.isInteger(c.point)||c.point<0||c.point>=c.route.length)c.point=0;
    let q=c.route[c.point];
    if(!Array.isArray(q)||q.length<2||!Number.isFinite(q[0])||!Number.isFinite(q[1])){
      c.route=null;c.point=0;c.speed=0;continue;
    }
    if(Math.hypot(q[0]-c.x,q[1]-c.z)<1.0){
      if(c.patrol&&c.point===c.route.length-1){c.route=null;c.speed=0;continue;}
      c.point=(c.point+1)%c.route.length;q=c.route[c.point];
    }
    if(!Array.isArray(q)||q.length<2||!Number.isFinite(q[0])||!Number.isFinite(q[1])){
      c.route=null;c.point=0;c.speed=0;continue;
    }
    const desiredA=Math.atan2(q[0]-c.x,q[1]-c.z);
    const deltaA=Math.atan2(Math.sin(desiredA-c.a),Math.cos(desiredA-c.a));
    const turnRate=c.kind==="truck"?1.15:c.kind==="bus"?1.45:1.95;
    c.a+=clamp(deltaA,-turnRate*dt,turnRate*dt);
    let nearestGap=Infinity;
    for(const other of cars){
      if(other===c||!other.hp||Math.abs(other.x-c.x)>23||Math.abs(other.z-c.z)>23||Math.abs(streetHeight(other)-streetHeight(c))>2.2) continue;
      const dx=other.x-c.x,dz=other.z-c.z;
      const forward=dx*Math.sin(c.a)+dz*Math.cos(c.a);
      const lateral=Math.abs(dx*Math.cos(c.a)-dz*Math.sin(c.a));
      const size=carDimensions(c).length*.5+carDimensions(other).length*.36;
      if(forward>0&&forward<19&&lateral<2.15) nearestGap=Math.min(nearestGap,forward-size);
    }
    const weather=weatherAt(simTime);
    const weatherLimit=weather.rain>.1?.78:weather.fog>.2?.88:1;
    const profile=drivingProfile(c),safeGap=c.kind==="truck"?7.4:c.kind==="bus"?6.2:4.8;
    const following=nearestGap<safeGap?0:nearestGap<14?profile.npcCruise*clamp((nearestGap-safeGap)/7,.20,1):profile.npcCruise;
    let speed=(!c.patrol||!stars)&&waitingAtRed(c)?0:
      c.patrol&&stars?Math.min(profile.top,13+stars)*weatherLimit:following*weatherLimit;
    speed*=neonRoadworkFactor(c);
    if(neonPedestrianAhead(c))speed=0;
    if(c.kind==="bus"||c.kind==="truck"){
      const cornerFactor=clamp(1-Math.abs(deltaA)*.52,.42,1);
      speed*=cornerFactor;
    }
    if(nearestGap<safeGap&&c.speed>0) speed=0;
    c.speed+=clamp(speed-c.speed,-(nearestGap<safeGap?27:17)*dt,profile.acceleration*.75*dt);
    moveCar(c,dt);
  }
}
function attack(index,heavy=false){
  if(player.car?.kind==='tank'){tankPulse();return;}
  if(cooldown||reload||player.car||player.plane) return;
  if(!weaponUnlocked(index)){say("Bu ekipmanı Mühimmat Dükkânından satın al");return;}
  let [,range,damage,delay,capacity]=kit[index];
  if(!index){
    punchCombo=heavy?0:(simTime-lastPunch<.84?punchCombo%3+1:1);
    lastPunch=heavy?-Infinity:simTime;punchHeavy=heavy;
    damage+=fitness*6+(heavy?30:(punchCombo-1)*9);
    delay=heavy?.68:.32+(punchCombo===3?.08:0);
    range+=heavy?.25:0;
    punchDuration=heavy?.42:.29;
  }
  if(capacity&&!ammo[index]){startReload();return;}
  if(capacity){ammo[index]--;flash=.09;}else punch=punchDuration;
  cooldown=delay;
  if(index>0){noisePulse={x:player.x,z:player.z,until:simTime+5.5,radius:58};}
  if(index===4) sound(225,55,.18,.11);
  else if(index===5) sound(620,240,.10);
  else sound(index?760:175,heavy?43:index?150:69,index===2?.08:.14);
  const s=Math.sin(player.yaw),c=Math.cos(player.yaw);
  const hits=[];
  for(const a of [...people,...cars]){
    if(!a.hp) continue;
    const x=a.x-player.x,z=a.z-player.z,forward=x*s+z*c,side=Math.abs(x*c-z*s);
    if(Math.abs(streetHeight(player)-streetHeight(a))>1.62) continue;
    const h=1.66+player.y+streetHeight(player)-streetHeight(a)+(capacity?Math.tan(player.pitch)*forward:-.22);
    const width=a.car?1.3:index===4?.44+forward*.086:capacity?.46:heavy?1.03:.86;
    if(forward>0&&forward<range&&side<width&&
       h>.12&&h<(a.car?1.55:a.role==="drone"?2.45:1.88)&&sight(player,a)){
      hits.push({target:a,forward});
    }
  }
  hits.sort((a,b)=>a.forward-b.forward);
  for(const {target,forward} of hits.slice(0,index===4?3:1)){
    const damageAtRange=index===4?Math.round(damage*(1-.62*forward/range)):damage;
    applyAttack(target,capacity?damageAtRange:damage,Boolean(capacity),heavy);
    if(target.car) break;
  }
}
function applyAttack(hit,damage,armed,heavy){
  if(hit.companion)return;
  if(!hit.registered&&hit!==player.car)helpTarget={a:hit,until:simTime+24};
  if(hit.car){damageCar(hit,armed?damage:heavy?12:7);return;}
  const first=!hit.hit;
  hit.hp=Math.max(0,hit.hp-damage);hit.hit=true;
  if(first||heavy) hit.wait=heavy?.64:.46;
  if(heavy) hurt=Math.max(hurt,.10);
  if(hit.role==="police") wanted(hit.hp?1:2,hit.hp?"Polise saldırı":"Polis etkisiz hâle getirildi");
  else if(hit.role==="civilian"||hit.role==="guard"){
    if(!hit.hp) wanted(1,"Yaya etkisiz hâle getirildi");
    else if(first&&armed) wanted(1,"Silahlı saldırı bildirildi");
  }
}
function startReload(){
  if(!reload&&ammo[weapon]<kit[weapon][4]&&stash[weapon]){
    reload=.75;sound(265,540,.15);
  }
}
const roadNodes=xs.flatMap(x=>zs.map(z=>({x,z})));
function roadRoute(from,to){
  const nodeSafe=n=>!inPedestrianZone(n.x,n.z,1.5)&&!sportSpots.some(spot=>Math.abs(n.x-spot.x)<20.2&&Math.abs(n.z-spot.z)<18.8);
  const edgeSafe=(a,b)=>{
    const steps=Math.max(1,Math.ceil(dist(a,b)/2));
    for(let i=0;i<=steps;i++){
      const t=i/steps,x=a.x+(b.x-a.x)*t,z=a.z+(b.z-a.z)*t;
      if(inPedestrianZone(x,z,1.5)||sportSpots.some(spot=>Math.abs(x-spot.x)<20.2&&Math.abs(z-spot.z)<18.8)) return false;
    }
    return true;
  };
  const safeNodes=roadNodes.filter(nodeSafe);
  if(!safeNodes.length) return [];
  const nearest=p=>safeNodes.reduce((best,n)=>dist(p,n)<dist(p,best)?n:best);
  const start=nearest(from),goal=nearest(to);
  const todo=[start],parent=new Map([[start,null]]);
  for(let i=0;i<todo.length;i++){
    const a=todo[i];
    if(a===goal) break;
    const xi=xs.indexOf(a.x),zi=zs.indexOf(a.z);
    for(const [dx,dz] of [[1,0],[-1,0],[0,1],[0,-1]]){
      const x=xs[xi+dx],z=zs[zi+dz];
      if(x===undefined||z===undefined||(a.z*z<0&&!bridges.includes(x))) continue;
      const b=roadNodes[(xi+dx)*zs.length+zi+dz];
      if(!parent.has(b)&&nodeSafe(b)&&edgeSafe(a,b)){parent.set(b,a);todo.push(b);}
    }
  }
  if(!parent.has(goal)) return [];
  const path=[];
  for(let n=goal;n;n=parent.get(n)) path.unshift([n.x,n.z]);
  return path.length>1&&dist(from,start)<2?path.slice(1):path;
}
function cruiser(point){
  const c=vehicle(point.x,point.z,0,0);
  c.color=rgb(218,229,236);c.patrol=true;c.hp=vehicleLimits.police;
  c.driver=npc(point.x,point.z,"police");
  c.driver.hp=58+stars*13;
  cars.push(c);
  return c;
}
function dropOfficer(c){
  const a=c.driver;
  if(!a) return;
  for(const side of [-1,1]){
    const x=c.x+side*2.3*Math.cos(c.a),z=c.z-side*2.3*Math.sin(c.a);
    if(deckExit(c,x,z)){a.x=x;a.z=z;break;}
    a.x=c.x;a.z=c.z;
  }
  a.a=c.a;a.wait=.55;setStreet(a,c.roadId);
  people.push(a);c.driver=null;c.route=null;
}
cruiser({x:-54,z:-54});cruiser({x:27,z:54});
function patrols(dt){
  for(const c of cars){
    if(!c.patrol||!c.driver||!c.hp) continue;
    c.replan-=dt;
    if(stars&&dist(c,player)<11&&sight(c,player)){dropOfficer(c);continue;}
    if(c.replan<=0||!Array.isArray(c.route)||c.route.length<2){
      const goal=stars?player:roadNodes[Math.floor(rand()*roadNodes.length)];
      const path=roadRoute(c,goal);
      c.route=Array.isArray(path)&&path.length>=2?path:null;
      c.point=0;c.replan=stars?2.5:11;
    }
  }
  helicopter.rotor+=dt*29;
  helicopter.searchlight=stars>=4;
  helicopter.spotPhase=(helicopter.spotPhase||0)+dt*1.4;
  if(stars>=4){
    const gx=player.x+12*Math.sin(simTime*.25),gz=player.z+12*Math.cos(simTime*.25);
    const dx=gx-helicopter.x,dz=gz-helicopter.z,d=Math.max(1,Math.hypot(dx,dz));
    helicopter.x+=dx/d*Math.min(d,16*dt);helicopter.z+=dz/d*Math.min(d,16*dt);
    helicopter.a=Math.atan2(dx,dz);helicopter.alt=22+2*Math.sin(simTime);
  }
}
function police(dt){
  if(!stars) return;
  let nearby=0,active=0;
  for(const a of people) if(a.role==="police"&&a.hp){
    const d=dist(a,player);
    if(d<40) active++;
    if(d<23&&sight(a,player)) nearby++;
  }
  for(const c of cars) if(c.patrol&&c.driver&&c.hp&&dist(c,player)<55) active++;
  if(stars>=4&&dist(helicopter,player)<27) nearby++;
  quiet=nearby?0:quiet+dt;
  if(quiet>=15){
    stars--;quiet=0;say(stars?"Aranma seviyesi düştü":"Polis takibi sona erdi");
  }
  reinforce+=dt;
  if(stars&&active<1+2*stars&&reinforce>Math.max(2,6-stars*.74)){
    const points=signals.filter(p=>dist(p,player)>20&&dist(p,player)<50);
    points.sort((a,b)=>dist(a,player)-dist(b,player));
    if(points.length){
      const p=points[Math.min(points.length-1,Math.floor(rand()*4))];
      if(stars>=2&&!cars.some(c=>c.hp&&dist(c,p)<4)&&cars.filter(c=>c.patrol&&c.driver&&c.hp).length<4){
        cruiser(p);
      }else{
        const a=npc(p.x,p.z,"police");
        a.hp=58+stars*13;
        people.push(a);
      }
      sound(435,690,.22,.05);
    }
    reinforce=0;
  }
}
function makeRoutine(person,points,index=0){
  person.routine={points,index,until:null};
}
function placePoint(x,z,action="",duration=0){
  return {x,z,action,duration};
}
function hospitalRoute(v,doctor=false){
  const checkIn=placePoint(v.x+(doctor?-3.4:.15),v.front+5.3,doctor?"desk":"waiting",4.5);
  const hall=placePoint(v.x,v.front+7.15);
  const aisle=placePoint(v.x,v.back-4.72);
  const room=placePoint(v.x+(doctor?4.87:3.86),v.back-4.72);
  const bed=placePoint(v.x+(doctor?4.87:3.86),v.back-(doctor?3.2:4.34),doctor?"exam":"treatment",7.5);
  if(doctor) return [checkIn,hall,aisle,room,bed,room,aisle,hall];
  const outside=placePoint(v.x+.8,v.z-1.2);
  const door=placePoint(v.x+.52,v.front-.48);
  return [outside,door,placePoint(v.x+.35,v.front+2),checkIn,hall,aisle,room,
    bed,room,aisle,hall,placePoint(v.x+.35,v.front+2),door];
}
function addVenueResidents(){
  for(const v of venues){
    const x=v.x-3.25,z=v.front+5.5;if(!clear(x,z))continue;
    const employee=npc(x,z,"civilian",venues.indexOf(v)+.4);employee.job=jobsByVenue[v.kind];
    if(v===hospital)makeRoutine(employee,hospitalRoute(v,true));
    else makeRoutine(employee,[placePoint(x,z,"desk",7),placePoint(v.x,v.front+5),placePoint(v.x,v.front+2.25,"inspect",4),placePoint(v.x,v.front+5)]);
    people.push(employee);
  }
  const patients=hospitalRoute(hospital);
  for(const [i,index] of [0,3,7].entries()){
    const start=patients[index],patient=npc(start.x,start.z,"civilian",i+.91);
    patient.job=["Kurye","Temizlik görevlisi","Kasiyer"][i];patient.hp=43+i*4;makeRoutine(patient,patients,index);people.push(patient);
  }
  for(let i=0;i<32;i++){
    const side=i%2===0?1:-1,row=Math.floor(i/16),seat=i%16;
    const spectator=npc(stadiumSpot.x+side*(19.4+row*1.05),stadiumSpot.z-16.8+(seat%12)*2.85,"civilian",i*.43);
    spectator.stationary=true;spectator.activity="treatment";spectator.job="Seyirci";
    spectator.outfitColor=[rgb(55,111,155),rgb(171,72,62),rgb(211,181,93),rgb(75,132,91)][i%4];people.push(spectator);
  }
  // Three independent 3v3 matches; athletes are driven by sportAISim, not random walking routines.
  for(const kind of ["football","volleyball","basketball"]){
    const sim=sportAISim[kind],spot=sim.spot,job=kind==="football"?"Futbolcu":kind==="volleyball"?"Voleybolcu":"Basketbolcu";
    sim.actors.length=0;
    for(let team=0;team<2;team++) for(let slot=0;slot<3;slot++){
      const x=spot.x+(slot-1)*(kind==="football"?5.0:4.7);
      const z=spot.z+(team?1:-1)*(kind==="football"?11.5:5.5)+(slot===1?0:slot===0?-2.0:2.0);
      const athlete=npc(x,z,"civilian",team*3+slot+spot.x*.01);
      athlete.name=job+" "+(team*3+slot+1);athlete.job=job;athlete.sportAI=true;athlete.sportKind=kind;athlete.sportTeam=team;athlete.sportSlot=slot;
      athlete.stationary=true;athlete.outfitColor=team?rgb(188,69,57):rgb(45,105,167);athlete.hairColor=rgb(47,42,38);athlete.activity="run";
      sim.actors.push(athlete);people.push(athlete);
    }
    sim.ball.x=spot.x;sim.ball.z=spot.z+(kind==="volleyball"?-3:0);sim.ball.y=kind==="football"?.36:kind==="basketball"?1.15:2.1;
    sim.nextAt=1+rand()*1.5;
  }
  // Kalabalıkları tek meydanda yığmak yerine 12 ayrı mahalle/etkinlik bölgesine dağıt.
  // Toplam hedef nüfus eski dağılıma yakındır; her NPC kendi küçük rotasında dolaşır.
  const crowdSpots=[
    {x:-54,z:-54,n:7},{x:27,z:108,n:6},{x:-144,z:27,n:6},{x:15,z:39,n:6},
    {x:118,z:27,n:6},{x:-319,z:67,n:6},{x:-157,z:202,n:6},{x:67,z:-148,n:6},
    {x:-67,z:-202,n:6},{x:-400,z:148,n:6},{x:294,z:286,n:6},{x:316,z:211,n:7}
  ];
  for(const [si,q] of crowdSpots.entries()) for(let i=0;i<q.n;i++){
    let spot=null;
    for(let attempt=0;attempt<22&&!spot;attempt++){
      const candidate={x:q.x+(rand()-.5)*13.0,z:q.z+(rand()-.5)*11.0};
      if(!clear(candidate.x,candidate.z,.38)||roadAt(candidate))continue;
      if(people.some(p=>p.hp>0&&Math.hypot(p.x-candidate.x,p.z-candidate.z)<1.85))continue;
      spot=candidate;
    }
    if(!spot)continue;
    const a=npc(spot.x,spot.z,"civilian",si*10+i*.31);
    a.socialAt=simTime+rand()*8;a.home={x:spot.x,z:spot.z};a.stationary=false;
    // Eight wider waypoints make each neighborhood group visibly circulate.
    const route=[
      placePoint(spot.x-4.0,spot.z-2.5,"",.35),
      placePoint(spot.x-1.6,spot.z-4.1,"",.25),
      placePoint(spot.x+2.8,spot.z-3.7,"",.40),
      placePoint(spot.x+4.2,spot.z-.8,"",.30),
      placePoint(spot.x+3.4,spot.z+2.9,"",.35),
      placePoint(spot.x+.7,spot.z+4.0,"",.25),
      placePoint(spot.x-3.0,spot.z+3.1,"",.40),
      placePoint(spot.x-4.1,spot.z+.6,"",.30)
    ];
    if(route.every(p=>clear(p.x,p.z,.32)&&!roadAt(p)))makeRoutine(a,route,i%route.length);
    people.push(a);
  }
  for(let i=0;i<6;i++){
    const x=forestSpot.x+7+(i%2?1.2:-1.2),z=forestSpot.z-27+i*10.2;
    const walker=npc(x,z,"civilian",i*1.13+4.2);walker.job="Doğa yürüyüşçüsü";
    walker.outfitColor=[rgb(74,128,86),rgb(174,132,79),rgb(65,112,148)][i%3];
    makeRoutine(walker,[placePoint(x,z,"run",1.0),placePoint(x,forestSpot.z+28,"run",1.0),placePoint(x+1.0,forestSpot.z+29),placePoint(x,z)]);people.push(walker);
  }
  for(const [i,station] of gymStations.entries()){
    const main=placePoint(station.x+(i===0?.58:-.36),station.z,["run","lift","bag"][i],9+i),lane=placePoint(gym.x-.1,station.z);
    const door=placePoint(gym.x,222.9),hall=placePoint(gym.x,226.8),outside=placePoint(gym.x-.12,220.1,"waiting",5+i*2);
    const visitor=npc(i?outside.x+i*.69:main.x,i?outside.z-.22*i:main.z,"civilian",2.8+i);
    visitor.job=["Kurye","Kasiyer","Temizlik görevlisi"][i];visitor.treadmillRun=i===0;makeRoutine(visitor,[outside,door,hall,lane,main,lane,hall,door],i?1:4);people.push(visitor);
  }
}

function walkRoutine(a,dt){
  const r=a.routine;
  if(!r||!Array.isArray(r.points)||!r.points.length){a.routine=null;a.activity="";return;}
  if(!Number.isInteger(r.index)||r.index<0||r.index>=r.points.length)r.index=0;
  const target=r.points[r.index];
  if(!target||!Number.isFinite(target.x)||!Number.isFinite(target.z)){
    r.index=(r.index+1)%r.points.length;r.until=null;return;
  }
  if(dist(a,target)>.18){
    a.activity="";r.until=null;
    steer(a,target,1.6,dt);
    return;
  }
  if(r.until===null){
    a.activity=target.action;a.activityStart=simTime;
    r.until=simTime+target.duration;
    if(["lift","bag","exam"].includes(a.activity)) a.a=Math.PI/2;
    else if(a.activity==="run") a.a=0;
    else if(a.activity==="treatment") a.a=0;
    else if(a.activity==="desk") a.a=Math.PI;
  }
  if(a.activity==="treatment"&&a.hp<65){
    a.hp=Math.min(65,a.hp+4.8*dt);
    a.hit=false;
  }
  if(simTime>=r.until){
    a.activity="";r.index=(r.index+1)%r.points.length;r.until=null;
  }
}
function crowd(dt){
  const movingCars=cars.filter(c=>c.hp&&Math.abs(c.speed)>3);
  const wrecks=cars.filter(c=>c.hp===0);
  for(const a of people){
    if(!a.hp) continue;
    a.wait=Math.max(0,a.wait-dt);
    const d=dist(a,player),room=a.room,floorGap=Math.abs(streetHeight(a)-streetHeight(player));
    if(a.sportAI) continue; // Sports actors are updated by updateSports() and must not wander randomly.
    // Distant ambient citizens sleep until the player approaches; named, police and companion AI stay active.
    if(d>120&&!a.companion&&a.role!=="police"&&a.bossId===undefined&&(!a.routine||d>165)) continue;
    const intrusion=room&&floorGap<1.65&&Math.abs(player.x-room.x)<room.w/2-.3&&Math.abs(player.z-room.z)<room.d/2-.3;
    const alert=a.hit||intrusion||(a.role==="police"&&stars>0);
    if(a.bossId!==undefined){bossStep(a,dt,d);continue;}
    if(a.companion){
      if(helperAttack(a,dt))continue;
      const mode=a.companionMode||"follow";
      if(mode==="wait"){
        const target=a.waitPoint||{x:a.home.x,z:a.home.z};
        if(dist(a,target)>.55) steer(a,target,2.8,dt);
        else {a.x=target.x;a.z=target.z;a.walk=0;}
        continue;
      }
      if(mode==="support"){
        const nearbyThreat=people.find(b=>b!==a&&(b.role==="hostile"||b.role==="guard")&&b.hp>0&&dist(b,player)<16);
        if(nearbyThreat){const tx=(player.x+nearbyThreat.x)/2,tz=(player.z+nearbyThreat.z)/2; if(dist(a,{x:tx,z:tz})>1.3)steer(a,{x:tx,z:tz},3.1,dt);a.a=Math.atan2(nearbyThreat.x-a.x,nearbyThreat.z-a.z);a.activity="guard";continue;}
        const angle=player.yaw+Math.PI*.72;
        const target={x:player.x+Math.sin(angle)*2.2,z:player.z+Math.cos(angle)*2.2};
        if(d>2.7) steer(a,target,d>9?4.2:2.7,dt);
        if(d<3.8&&player.hp<healthLimit()&&simTime>=(a.supportHealAt||0)){
          player.hp=Math.min(healthLimit(),player.hp+7);a.supportHealAt=simTime+18;
          say((a.name||"Yoldaş")+" yardım etti · +7 can");
        }
        continue;
      }
      if(mode==="ride"&&player.car){
        const c=player.car,seats=[{side:.82,forward:.28},{side:-.82,forward:.28},{side:.82,forward:-.72},{side:-.82,forward:-.72}],seat=seats[clamp(a.companionSlot||0,0,3)];
        a.x=c.x+Math.cos(c.a)*seat.side+Math.sin(c.a)*seat.forward;
        a.z=c.z-Math.sin(c.a)*seat.side+Math.cos(c.a)*seat.forward;
        a.a=c.a;a.walk=0;a.activity="passenger";
        continue;
      }
      if(mode==="ride"&&!player.car){a.companionMode="follow";a.activity="";}
      const followAngles=[.84,.55,1.13,1.40],angle=player.yaw+Math.PI*followAngles[clamp(a.companionSlot||0,0,3)];
      const target={x:player.x+Math.sin(angle)*1.9,z:player.z+Math.cos(angle)*1.9};
      if(!player.car&&!player.plane&&d>2.8) steer(a,target,d>10?4.6:2.6,dt);
      else if(player.car||player.plane){const follow={x:player.x-Math.sin(player.yaw)*3.5,z:player.z-Math.cos(player.yaw)*3.5};if(d>5) steer(a,follow,4.2,dt);}
      if(d<18) a.a=Math.atan2(player.x-a.x,player.z-a.z);
      continue;
    }
    if(a.role==="civilian"){
      if(d>120&&!a.routine) continue;
      const heardNoise=Boolean(noisePulse&&simTime<noisePulse.until&&Math.hypot(a.x-noisePulse.x,a.z-noisePulse.z)<noisePulse.radius);
      const nearWreck=wrecks.find(c=>dist(a,c)<7)||null;
      const wx=weatherAt(simTime);
      if((wx.rain>.48||wx.snow)&&!a.stationary){
        a.activity="run";const shelter={x:a.home.x+Math.sign(a.home.x-player.x)*3.2,z:a.home.z+Math.sign(a.home.z-player.z)*3.2};
        steer(a,shelter,4.6,dt);a.shelterUntil=simTime+2.4;continue;
      }
      if(a.shelterUntil&&simTime<a.shelterUntil){a.activity="";continue;}
      if(a.socialAt&&simTime>=a.socialAt&&d<70&&!a.socialUntil){
        const mate=people.find(b=>b!==a&&b.role==="civilian"&&!b.sportAI&&dist(a,b)<2.2);
        if(mate){a.socialUntil=simTime+3.8;a.socialMate=mate;mate.socialUntil=simTime+3.8;mate.socialMate=a;}
      }
      if(a.socialUntil&&simTime<a.socialUntil&&a.socialMate){a.activity="chat";a.a=Math.atan2(a.socialMate.x-a.x,a.socialMate.z-a.z);continue;}
      if(a.socialUntil&&simTime>=a.socialUntil){a.socialUntil=0;a.socialMate=null;a.activity="";a.socialAt=simTime+12;}
      const src=heardNoise?noisePulse:nearWreck;
      if(src&&!a.stationary){
        a.activity="";a.panicUntil=simTime+3.6;
        const dx=a.x-src.x,dz=a.z-src.z,len=Math.max(.1,Math.hypot(dx,dz));
        steer(a,{x:a.x+dx/len*12,z:a.z+dz/len*12},5.1,dt);
      }
      else if((a.hit||stars>=3)&&d<12){a.activity="";steer(a,{x:2*a.x-player.x,z:2*a.z-player.z},4.2,dt);}
      else if(a.routine) walkRoutine(a,dt);
      else if(fleeTraffic(a,movingCars,dt)) continue;
      else if(a.parkWalk) walkPark(a,dt);
      else if(!a.stationary) steer(a,{x:a.home.x+3.2*Math.sin(simTime*.30+a.phase),
                    z:a.home.z+5.0*Math.cos(simTime*.34+a.phase)},1.65,dt);
      continue;
    }
    if(!alert||d>47||floorGap>1.65) continue;
    const cop=a.role==="police",armed=!cop||stars>=2||a.hit;
    const range=armed?(cop?13+stars*1.7:15):1.8;
    const see=(!player.plane||aircraft.alt<6)&&d<range&&sight(a,player);
    if(cop&&see){a.lastSeen={x:player.x,z:player.z,until:simTime+7};a.searchRoute=null;}
    if(cop&&!see) searchLastPosition(a,dt);
    else if(!see||d>range*.78) steer(a,player,cop?3.9+stars*.34:3.85,dt);
    if(see&&!a.wait){
      a.a=Math.atan2(player.x-a.x,player.z-a.z);
      a.wait=cop?Math.max(.36,1.20-stars*.14):1.06;
      if(armed) shots.push({a:[a.x,1.36+streetHeight(a),a.z],b:[player.x,1.34+streetHeight(player),player.z],life:.13});
      if(!hurt){
        hurt=stage===19?.65:stage===18?.48:.31;
        const damage=stage===19?(cop?4:5):stage===18?(cop?6:5):(cop?4+stars*2:7);
        if(player.car) damageCar(player.car,stage===19?4:damage+3);
        else player.hp=Math.max(0,player.hp-Math.max(1,Math.round(coverActive&&coverAvailable()?damage*.38:damage)));
        sound(206,80,.10,.04);
      }
    }
  }
}

let towerGuards=[], escapePhase=0, escapeCar=null;
const towerStreet={x:54,z:67};
const escapeLot={x:118,z:27};

function clearTowerGuards(){
  for(let i=people.length-1;i>=0;i--){
    if(towerGuards.includes(people[i])) people.splice(i,1);
  }
  towerGuards=[];
}
function spawnTowerGuards(){
  if(towerGuards.length) return;
  const room=skyTower;
  const point=room.topPoint;
  const spots=[[-room.w*.12,-room.d*.22],[room.w*.09,-room.d*.22],
               [-room.w*.12,room.d*.23],[room.w*.09,room.d*.23]];
  towerGuards=spots.map(([x,z],i)=>{
    const guard=npc(point.x+x,point.z+z,"hostile",i);
    guard.hp=42;
    guard.floorY=room.topY;
    guard.room=room;
    guard.wait=.55+i*.25;
    return guard;
  });
  people.push(...towerGuards);
}
function getEscapeCar(){
  if(escapeCar&&escapeCar.hp>0) return escapeCar;
  const parking=[[54,67],[54,63],[54,72],[52,69],[54,77],[54,80]];
  for(const [x,z] of parking){
    if(!clear(x,z,1.65)||cars.some(c=>c.hp&&Math.hypot(c.x-x,c.z-z)<4.1)) continue;
    escapeCar=vehicle(x,z,Math.PI,1,null,0,"sport");
    escapeCar.color=rgb(189,65,49);
    cars.push(escapeCar);
    return escapeCar;
  }
  return null;
}
function triggerEscape(){
  const hadChase=stars>=2;
  escapePhase=0;
  getEscapeCar();
  wanted(Math.max(0,2-stars),"Gökdelen alarmı! Sokağa in ve araca bin");
  if(!hadChase){
    for(const p of [{x:54,z:54},{x:54,z:81}]){
      if(!cars.some(c=>c.hp&&dist(c,p)<3.6)) cruiser(p);
    }
  }
}
function towerObjective(){
  const room=skyTower;
  const here=Math.abs(player.x-room.x)<room.w/2&&Math.abs(player.z-room.z)<room.d/2;
  const up=(player.floorY||0)>=room.topY-.45;
  if(!here) return {x:room.x,z:room.door-1.5,indoor:true};
  if(!up) {
    const progress=Math.floor(((player.floorY||0)+.12)/room.floorHeight);
    const next=room.stairs[Math.min(room.stairs.length-1,progress)];
    return next?{x:next.lane,z:next.start,y:Math.round((player.floorY||0)*10)/10,indoor:true}:
      {x:room.topPoint.x,z:room.topPoint.z,y:room.topY,indoor:true};
  }
  const guard=towerGuards.find(a=>a.hp>0);
  return guard?{x:guard.x,z:guard.z,y:room.topY,indoor:true}:
    {x:room.topPoint.x,z:room.topPoint.z,y:room.topY,indoor:true};
}
function lastObjective(){
  if(escapePhase===0) return getEscapeCar()||towerStreet;
  if(escapePhase===1) return escapeLot;
  if(escapePhase===2) return aircraft;
  return extraction[Math.min(extraction.length-1,airGate)];
}
function playTower(){
  const room=skyTower;
  if(Math.hypot(player.x-room.x,player.z-room.z)<45) spawnTowerGuards();
  const inside=Math.abs(player.x-room.x)<room.w/2&&Math.abs(player.z-room.z)<room.d/2;
  if(inside&&(player.floorY||0)>=room.topY-.45&&towerGuards.length&&towerGuards.every(a=>a.hp<=0)){
    advance();
    triggerEscape();
    saveProgress(true);
  }
}

let autoEscape=true,finalCheckpoint=0,autoTaxi=false;
const practiceParam=new URLSearchParams(location.search).get("practice");
const practiceMission=/^(?:[1-9]|1[0-9]|20)$/.test(practiceParam||"")?Number(practiceParam)-1:null;
const practice=practiceMission!==null;

function assistedFlight(dt){
  const a=aircraft;
  if(!autoTaxi){
    autoTaxi=true;
    if(a.alt<.05&&(Math.abs(a.x-runway.x)>3||a.z>64||Math.cos(a.a)<.75)){
      parkPlaneAtStart("");
    }
  }
  const q=extraction[Math.min(extraction.length-1,airGate)];
  const air=a.alt>.05;
  const desired=air?Math.atan2(q.x-a.x,q.z-a.z):0;
  const diff=Math.atan2(Math.sin(desired-a.a),Math.cos(desired-a.a));
  a.a+=clamp(diff,-dt*1.65,dt*1.65);
  const speed=air?(Math.abs(diff)>.7?12:21):15.5;
  a.speed+=clamp(speed-a.speed,-15*dt,9.6*dt);
  if(a.speed>=7.2||air) a.alt+=clamp(Math.max(7,q.y)-a.alt,-4.5*dt,6.8*dt);
  const step=Math.min(a.speed*dt,air?Math.hypot(q.x-a.x,q.z-a.z):a.speed*dt);
  if(air||a.alt>0){a.x+=Math.sin(a.a)*step;a.z+=Math.cos(a.a)*step;}
  else slide(a,Math.sin(a.a)*step,Math.cos(a.a)*step,1.65);
  player.yaw=a.a;player.pitch+=clamp(-player.pitch,-dt,dt);
  player.x=a.x;player.z=a.z;
  engine-=dt;
  if(a.speed>2&&engine<=0){sound(76+a.speed*2.1,65+a.speed*2.1,.22,.022);engine=.23;}
}

function playEscape(q,d){
  if(escapePhase<2) stars=clamp(stars,2,3);
  if(escapePhase===0&&player.car&&(player.floorY||0)<.4){
    escapePhase=1;say("Polis peşinde. Aracı havaalanına sür");
  }else if(escapePhase===1&&player.car&&dist(player,escapeLot)<12){
    escapePhase=2;finalCheckpoint=2;stars=0;saveProgress(true);say("Kontrol noktası kaydedildi. Arabadan in ve uçağa bin");
  }else if(escapePhase===2&&player.plane===aircraft){
    escapePhase=3;airGate=0;autoEscape=true;autoTaxi=false;say("Otomatik uçuş başladı. P ile manuel kontrole geçebilirsin");
  }else if(escapePhase===3&&player.plane===aircraft&&d<(autoEscape?10:17)&&aircraft.alt>=2.6){
    airGate++;
    if(airGate===extraction.length) advance();
    else{sound(540,880,.13);say("Uçuş kontrol noktası "+airGate+"/3");}
  }
}
function finaleStatus(){
  if(stage===18){
    const floor=1+Math.floor(((player.floorY||0)+.15)/skyTower.floorHeight);
    if((player.floorY||0)<skyTower.topY-.45) return " · Kat "+floor+"/"+skyTower.levels+" · Merdiveni kullan";
    return " · Kalan muhafız "+towerGuards.filter(a=>a.hp>0).length;
  }
  if(stage===19){
    return [" · Sokağa in ve araca bin"," · Havaalanına sür"," · Uçağa bin"," · Hava noktası "+airGate+"/3"][escapePhase];
  }
  return "";
}

function target(){
  if(stage>=missions.length) return null;
  if(stage===3) return {x:gates[gate][0],z:gates[gate][1]};
  if(stage===18) return towerObjective();
  if(stage===19) return lastObjective();
  if(stage===4){
    const living=drones.filter(a=>a.hp).sort((a,b)=>dist(a,player)-dist(b,player));
    if(living.length) return living[0];
  }
  return missions[stage][1];
}
function advance(){
  const reward=missions[stage][2];
  stage++;player.cash+=reward;sound(370,930,.25);
  missionStart={x:player.x,z:player.z,yaw:player.yaw};
  if(reward) say("Görev tamamlandı  +"+reward+" $");
  if(stage===missions.length) beginEnding();
  saveProgress(true);
}
function mission(dt){
  if(!player.plane&&roadAt(player)&&streetHeight(player)>2.15) return;
  const q=target();
  if(!q) return;
  const d=dist(player,q);

  if(stage===2){
    if(d<13&&!player.car&&!player.plane&&!cars.some(c=>c.hp&&dist(c,q)<12)){
      for(const [x,z] of [[31,24],[23,24],[31,31]]){
        if(clear(x,z,1.65)&&!cars.some(c=>c.hp&&Math.hypot(c.x-x,c.z-z)<4.2)){
          cars.push(vehicle(x,z,0,2));say("Ralli için başlangıca bir araç geldi");break;
        }
      }
    }
    if(player.car&&d<7){
      gate=0;rally=90;advance();
      say("Ralli başladı. Dört altın kapıdan araçla geç");
    }
  }else if(stage===3){
    const before=rally;
    rally=Math.max(0,rally-dt);
    if(before>0&&rally===0) say("Bonus süresi doldu. Kalan kapılardan geçerek görevi bitirebilirsin");
    if(player.car&&d<7.5){
      gate++;
      if(gate===gates.length){
        if(rally>0) player.cash+=100;
        advance();
        say("Ralli tamamlandı. Sıradaki görev: güvenlik dronları");
      }else{
        sound(480,740,.12);say("Kontrol noktası "+gate+"/4");
      }
    }
  }else if(stage===4){
    if(!drones.length&&d<23){
      drones=[[22,60],[31,54],[27,46]].map(([x,z])=>npc(x,z,"drone"));
      people.push(...drones);
    }else if(drones.length&&drones.every(a=>!a.hp)) advance();
  }else if(stage===5){
    if(d<4){tech=npc(q.x,q.z,"tech");advance();}
  }else if(stage===6){
    if(!player.car&&dist(tech,player)>2) steer(tech,player,6,dt);
    if(d<5&&dist(tech,q)<6){tech=null;advance();}
  }else if(stage===10||stage===11){
    if(player.car&&d<5) advance();
  }else if(stage===12){
    if(d<4){tech=npc(q.x,q.z,"tech");advance();}
  }else if(stage===13){
    if(!player.car&&!player.plane&&dist(tech,player)>2) steer(tech,player,6,dt);
    if(d<5&&dist(tech,q)<6){tech=null;advance();}
  }else if(stage===14){
    if(d<12&&!people.some(a=>a.room===missionDepots[1]&&a.hp)) advance();

  }else if(stage===18){
    playTower();
  }else if(stage===19){
    playEscape(q,d);
  }else if(d<4&&!player.plane) advance();
}


function fly(dt,turn,throttle){
  const a=aircraft;
  const airborne=a.alt>.025;
  const onStrip=()=>Math.abs(a.x-runway.x)<10&&a.z>=23&&a.z<=95;
  const down=keys.has("ControlLeft")||keys.has("ControlRight");

  if(throttle>0) a.speed+=8.5*dt;
  else if(throttle<0) a.speed-=(airborne?5.5:15)*dt;
  else if(!airborne) a.speed-=1.5*dt;
  a.speed=clamp(a.speed,airborne?10:0,airborne?24:19);

  const torque=airborne?.66:.37+Math.min(.78,a.speed/6);
  const delta=turn*dt*torque;
  a.a+=delta;
  player.yaw+=delta;

  if(keys.has("Space")&&!down){
    if(airborne||(onStrip()&&a.speed>=7.2)){
      a.alt=Math.min(50,a.alt+5.4*dt);
    }else{
      say(onStrip()?"Kalkış için W ile hızlan":"Kalkış için piste dön. T ile uçağı pist başına alabilirsin");
    }
  }
  if(down&&airborne){
    const floor=onStrip()?0:Math.min(6,a.alt);
    a.alt=Math.max(floor,a.alt-4.5*dt);
    if(onStrip()&&a.alt===0){
      a.speed=Math.min(a.speed,8);
      say("Piste indin. S ile fren yap");
    }
  }

  const dx=Math.sin(a.a)*a.speed*dt,dz=Math.cos(a.a)*a.speed*dt;
  if(a.alt>0){
    a.x=clamp(a.x+dx,cityBounds.west-18,cityBounds.east-8);
    a.z=clamp(a.z+dz,cityBounds.south-15,cityBounds.north+18);
  }else{
    const x=a.x,z=a.z;
    slide(a,dx,dz,1.72);
    if(Math.hypot(a.x-x,a.z-z)<.001&&a.speed>1){
      a.speed=Math.max(0,a.speed-10*dt);
    }
  }
  player.x=a.x;
  player.z=a.z;
  engine-=dt;
  if(a.speed>2&&engine<=0){
    sound(74+a.speed*2.1,66+a.speed*2.1,.23,.023);
    engine=.25;
  }
}
function beginEnding(){
  ending={time:0,done:false};
  const a=aircraft;
  a.a=Math.atan2(Math.sin(a.a),Math.cos(a.a));
  a.alt=Math.max(a.alt,14);a.speed=30;
  player.plane=a;player.car=null;
  keys.clear();aiming=false;
  if(document.pointerLockElement===canvas) document.exitPointerLock();
  $("subtitle").style.display="block";
}
const finaleSites=xs.flatMap((x,i)=>zs.map((z,j)=>({
  x:x+6*Math.sin(i*4+j),z:z+4*Math.cos(j*2+i),at:3.8+((i*17+j*11)%67)*.102
})));
function endingFrame(dt){
  if(ending.done) return;
  const before=ending.time,t=ending.time+=dt;
  const a=aircraft;
  a.a+=(-1.94-a.a)*dt*.74;
  a.x+=Math.sin(a.a)*22*dt;
  a.z+=Math.cos(a.a)*22*dt;
  a.alt=Math.min(58,a.alt+3.8*dt);
  player.x=a.x;player.z=a.z;player.yaw=a.a;player.pitch=0;
  if(finaleSites.some(s=>s.at>before&&s.at<=t)) sound(114,35,.31,.09);
  $("subtitle").textContent=t<3?"Kalkış izni onaylandı. Şehirden ayrılıyoruz.":
    t<10?"Neon City’nin ışıkları arkada kalıyor.":"20 görev tamamlandı • Şehirden kaçtın";
  if(t>=13.5){
    ending.done=true;playing=false;
    $("menu").hidden=false;$("start").textContent="Serbest dolaşıma dön";$("restart").hidden=true;
    $("info").textContent="20 görevin tamamını bitirdin.";
  }
}
let healAt=0;
let crowdAccumulator=0;
function update(dt){
  if(ending){endingFrame(dt);return;}
  if(doorTransfer){stepTransfer(dt);return;}
  if(metroLiftRide){
    const ride=metroLiftRide;ride.elapsed+=dt;
    const p=clamp(ride.elapsed/ride.total,0,1),ease=p*p*(3-2*p);
    player.floorY=ride.fromY+(ride.toY-ride.fromY)*ease;
    if(p>=1){
      player.floorY=ride.toY;metroLevel=ride.entering;metroLiftRide=null;
      say(metroLevel?"Neon Metro · Yeraltı peronuna indin":"Neon Metro · Asansörle şehir seviyesine çıktın");
    }
    return;
  }
  if(specialTick(dt)) return;
  const hpBefore=player.hp;
  simTime+=dt;extras(dt);updatePassiveIncome();tickStreetEvents();patrols(dt);traffic(dt);updateCats(dt);
  const forward=Number(keys.has("KeyW"))-Number(keys.has("KeyS"));
  const strafe=Number(keys.has("KeyD"))-Number(keys.has("KeyA"));
  player.yaw+=(Number(keys.has("ArrowRight"))-Number(keys.has("ArrowLeft")))*1.6*dt;
  player.pitch=clamp(player.pitch+(Number(keys.has("ArrowUp"))-Number(keys.has("ArrowDown")))*dt,-1.2,1.2);
  if(player.plane){
    jumpRequested=false;
    if(stage===19&&escapePhase===3&&autoEscape) assistedFlight(dt);
    else fly(dt,strafe,forward);
  }else if(player.car){
    jumpRequested=false;
    drivePlayer(dt,forward,strafe);
  }else if(stairAssist){
    player.vx=player.vz=0;
    walkAssistedStairs(dt);
  }else{
    // Karakter hareketinde ivmelenme ve sürtünme: tuş bırakılınca hareket yumuşakça kesilir.
    const inputLength=Math.hypot(strafe,forward);
    const running=keys.has("ShiftLeft")||keys.has("ShiftRight");
    const maxSpeed=player.swimming?2.55:(running?9:5.8)*(1+fitness*.055);
    const s=Math.sin(player.yaw),c=Math.cos(player.yaw);
    const inputX=inputLength?(strafe*c+forward*s)/inputLength:0;
    const inputZ=inputLength?(forward*c-strafe*s)/inputLength:0;
    const targetVX=inputX*maxSpeed,targetVZ=inputZ*maxSpeed;
    const response=1-Math.exp(-dt*(inputLength?(running?10.5:12.5):6.8));
    player.vx=(player.vx||0)+(targetVX-(player.vx||0))*response;
    player.vz=(player.vz||0)+(targetVZ-(player.vz||0))*response;

    const intendedX=player.vx*dt,intendedZ=player.vz*dt;
    const beforeX=player.x,beforeZ=player.z;
    slide(player,intendedX,intendedZ);
    const movedX=player.x-beforeX,movedZ=player.z-beforeZ;
    if(Math.abs(movedX-intendedX)>Math.max(.015,Math.abs(intendedX)*.35)) player.vx=0;
    if(Math.abs(movedZ-intendedZ)>Math.max(.015,Math.abs(intendedZ)*.35)) player.vz=0;
    player.walk+=Math.hypot(movedX,movedZ)*7;

    // Space zıplaması kamera modundan bağımsızdır. Küçük kayan nokta
    // farkları yere basma kontrolünü bozmasın diye tolerans kullanılır.
    if(player.swimming){
      jumpRequested=false;player.y=-.38+Math.sin(simTime*3.0)*.025;player.vy=0;
    }else if(jumpRequested){
      jumpRequested=false;
      if(player.y<=.06&&(player.vy||0)<=0&&!player.stair&&!stairAssist){
        player.y=0;
        player.vy=6.4;
      }
    }
    if(!player.swimming&&(player.y||player.vy)){
      player.y=Math.max(0,player.y+player.vy*dt);player.vy=player.y?player.vy-17*dt:0;
    }
  }
  if(activeSportMatch) updatePlayableSport(dt);
  updateSports(dt);
  // Hareket eden otobüs veya tren oyuncuya yaklaşırsa oyuncuyu gövdenin dışına iter.
  resolveTransitOverlap();
  cooldown=Math.max(0,cooldown-dt);hurt=Math.max(0,hurt-dt);
  punch=Math.max(0,punch-dt);flash=Math.max(0,flash-dt);
  if(reload){
    reload=Math.max(0,reload-dt);
    if(!reload){
      const n=Math.min(kit[weapon][4]-ammo[weapon],stash[weapon]);
      ammo[weapon]+=n;stash[weapon]-=n;
    }
  }
  if(!activeSportMatch){
    if(keys.has("KeyQ")) attack(0,keys.has("ShiftLeft")||keys.has("ShiftRight"));else if(keys.has("Fire")||keys.has("KeyF")) attack(weapon);
  }
  police(dt);policeSirenTick();
  crowdAccumulator+=dt;
  if(crowdAccumulator>=.04){const crowdStep=crowdAccumulator;crowdAccumulator=crowdStep%.04;crowd(crowdStep);}
  if(radioOn&&!player.car) stopRadio();
  if(player.hp<hpBefore) healAt=simTime+7;
  if(player.hp>0&&simTime>=healAt) player.hp=Math.min(healthLimit(),player.hp+4.5*dt);
  if(coverActive&&!coverAvailable()) coverActive=false;
  if(noisePulse&&simTime>noisePulse.until) noisePulse=null;
  if(!player.hp){
    const lostHeist=heist.loot>0;
    if(lostHeist)endHeist("Hastaneye kaldırıldın, soygun parası kayboldu");
    stairAssist=null;
    setStreet(player,undefined);
    // Şehir Hastanesi, buildCity() içinde gerçek bir bina olarak oluşturuluyor.
    Object.assign(player,{x:hospital.x,z:hospital.front-2.7,yaw:0,pitch:0,walk:0,
      hp:healthLimit(),car:null,plane:null,y:0,vy:0,vx:0,vz:0,floorY:0,stair:null});
    player.cash=Math.max(0,player.cash-100);stars=0;quiet=0;hurt=0;transit=null;
    for(const a of people) a.hit=false;
    say(lostHeist?"Hastanede yeniden doğdun  −100 $ · Soygun parası kayboldu":"Hastanede yeniden doğdun  −100 $");
  }
  mission(dt);
  notice=Math.max(0,notice-dt);$("notice").style.opacity=String(Math.min(1,notice*2));
  sparks=sparks.filter(p=>p.life>dt);shots=shots.filter(s=>s.life>dt);
  for(const p of sparks){
    p.x+=p.vx*dt;p.z+=p.vz*dt;p.y=Math.max(.07,p.y+p.vy*dt);p.vy-=(p.smoke?-.5:14)*dt;p.life-=dt;
  }
  for(const s of shots) s.life-=dt;
}

function groundCarMesh(dst,c){
  const rubber=rgb(35,40,44),leather=rgb(52,38,31);
  if(c&&!c.watercraft&&Number.isFinite(c.x)&&Number.isFinite(c.z)){
    const motorcycle=c.kind==="motorcycle",bus=c.kind==="bus",truck=c.kind==="truck";
    contactShadow(dst,c.x,c.z,motorcycle?1.05:bus?2.75:truck?2.55:2.05,motorcycle?2.25:bus?6.1:truck?6.2:4.35,streetHeight(c)+.018,motorcycle?.30:.32);
  }
  if(c.kind==="motorcycle"){
    const a=c.a,s=Math.sin(a),co=Math.cos(a),lean=c.roll||0;
    const part=(lat,y,long,w,h,d,color,mat=0)=>box(dst,c.x+lat*co+long*s,y+lat*lean,c.z-lat*s+long*co,w,h,d,color,mat,a);
    oval(dst,c.x,.34,c.z+co*1.02,.36,.34,.16,rubber,2,a);
    oval(dst,c.x,.34,c.z-co*1.02,.36,.34,.16,rubber,2,a);
    part(0,.69,0,.32,.36,.98,rgb(208,44,39),2);
    part(0,.91+lean*.18,-.16,.54,.22,.51,c.color||rgb(220,55,35),2);
    part(-.20,.73-.20*lean,-.20,.10,.27,.48,c.color||rgb(220,55,35),2);
    part(.20,.73+.20*lean,-.20,.10,.27,.48,c.color||rgb(220,55,35),2);
    part(0,.72+lean*.10,-.67,.34,.20,.55,leather,2);
    part(0,1.08+lean*.25,.60,.19,.30,.27,steel,2);
    part(-.25,1.16-.25*lean,.72,.16,.08,.22,steel,2);
    part(.25,1.16+.25*lean,.72,.16,.08,.22,steel,2);
    part(0,1.23+lean*.28,.79,.45,.08,.15,steel,2);
    part(0,1.05+lean*.28,.99,.30,.20,.10,gold,5);
    part(0,.48,-.02,.22,.12,.27,steel,2);
    part(0,.80,-1.15,.25,.10,.09,red,c.braking?5:0);
    part(0,.42,-.15,.50,.09,.16,steel,2);
    return;
  }
  if(c.watercraft){
    const a=c.a,jetski=c.kind==="jetski",w=jetski?.72:1.72,l=jetski?2.55:4.65;
    box(dst,c.x,.06,c.z,w,.36,l,c.color,2,a);
    box(dst,c.x,.24,c.z-Math.cos(a)*.35,w*.72,.30,l*.62,paint,3,a);
    box(dst,c.x,.48,c.z-Math.cos(a)*.35,w*.44,.42,l*.30,glass,3,a);
    box(dst,c.x,.78,c.z-Math.cos(a)*.42,w*.50,.10,l*.28,steel,2,a);
    box(dst,c.x,.32,c.z+Math.cos(a)*l*.39,w*.65,.16,.28,red,5,a);
    if(c.coastGuard){
      box(dst,c.x,.92,c.z,1.05,.14,.28,steel,2,a);
      box(dst,c.x-.30,1.02,c.z,.28,.12,.25,red,5,a);
      box(dst,c.x+.30,1.02,c.z,.28,.12,.25,blue,5,a);
    }
    return;
  }
  if(carCatalog[c.kind]){customMesh(dst,c);return;}
  if(c.kind==='tank'){armoredMesh(dst,c);return;}
  if(c.kind==='bus'){
    box(dst,c.x,.34,c.z,2.45,2.48,6.3,c.color,0,c.a);
    box(dst,c.x,1.75,c.z,2.50,.66,5.77,glass,3,c.a);
    for(const j of [-1,1])for(const q of [-2.2,-.7,.7,2.2]){
      const s=Math.sin(c.a),v=Math.cos(c.a);
      box(dst,c.x+j*1.10*v+q*s,.05,c.z-j*1.10*s+q*v,.41,.68,.72,steel,0,c.a);
    }
    return;
  }
  if(c.kind==='minibus'){
    box(dst,c.x,.36,c.z,2.15,.72,4.65,c.color,0,c.a);
    box(dst,c.x,1.12,c.z-.20,1.92,1.18,3.25,glass,3,c.a);
    box(dst,c.x,1.76,c.z-.20,1.91,.12,3.15,c.color,0,c.a);
    for(const side of [-1,1]) for(const q of [-1.35,.05,1.35])
      box(dst,c.x+side*1.04*Math.cos(c.a)+q*Math.sin(c.a),.05,
        c.z-side*1.04*Math.sin(c.a)+q*Math.cos(c.a),.34,.62,.61,steel,0,c.a);
    return;
  }
  if(c.kind==='truck'){
    const s=Math.sin(c.a),co=Math.cos(c.a);
    box(dst,c.x,.36,c.z-1.3*s,2.42,1.15,5.35,c.color,0,c.a);
    box(dst,c.x,1.15,c.z+1.75*co,2.26,1.60,1.85,c.color,0,c.a);
    box(dst,c.x,1.35,c.z+1.85*co,2.18,.75,1.72,glass,3,c.a);
    box(dst,c.x,.99,c.z-1.3*co,2.34,.10,5.1,steel,0,c.a);
    if(c.armored){
      box(dst,c.x,.93,c.z-.82*co,2.50,.18,3.95,steel,2,c.a);
      box(dst,c.x,1.62,c.z-.85*co,2.36,.14,3.88,steel,2,c.a);
      box(dst,c.x,1.70,c.z-.85*co,1.10,.06,.18,gold,5,c.a);
      box(dst,c.x-.72,1.28,c.z-.86*co,.08,.38,.08,red,5,c.a);
      box(dst,c.x+.72,1.28,c.z-.86*co,.08,.38,.08,go,5,c.a);
    }
    for(const side of [-1,1]) for(const q of [-3.0,-1.1,1.55])
      box(dst,c.x+side*1.19*co+q*s,.05,c.z-side*1.19*s+q*co,.43,.72,.75,steel,0,c.a);
    return;
  }
  const a=c.a,s=Math.sin(a),k=Math.cos(a),color=c.hp?c.color:steel;
  box(dst,c.x,.34,c.z,2,.58,3.85,color,0,a);
  const isSport=drivingProfile(c)===ROAD_CARS.sport;
  const cabinHeight=isSport?.38:.55,roofDepth=isSport?1.37:1.55;
  box(dst,c.x-s*.32,.92,c.z-k*.32,1.59,cabinHeight,roofDepth+.30,c.hp?glass:steel,3,a);
  box(dst,c.x-s*.32,.91+cabinHeight,c.z-k*.32,1.54,.11,roofDepth,color,0,a);
  for(const j of [-.95,.95]){
    for(const q of [-1.25,1.25]) box(dst,c.x+j*k+q*s,.04,c.z-j*s+q*k,.35,.65,.66,steel,0,a);
    if(c.hp){
      box(dst,c.x+j*k+1.92*s,.57,c.z-j*s+1.92*k,.27,.16,.07,paint,5,a);
      box(dst,c.x+j*k-1.92*s,.58,c.z-j*s-1.92*k,.26,.15,.06,red,0,a);
    }
  }
  const genericPart=(x,y,z,w,h,d,color,m=0)=>box(dst,c.x+x*k+z*s,y,c.z-x*s+z*k,w,h,d,color,m,a);
  drawOpenableCarDetails(dst,c,genericPart,{w:2,l:3.85});
  if(c.patrol&&c.hp){
    box(dst,c.x,1.55,c.z,1.16,.12,.32,steel,0,a);
    box(dst,c.x-.37*k,1.67,c.z+.37*s,.34,.16,.30,red,stars&&Math.sin(simTime*19)>0?5:0,a);
    box(dst,c.x+.37*k,1.67,c.z-.37*s,.34,.16,.30,blue,stars&&Math.sin(simTime*19)<=0?5:0,a);
  }
}
function carMesh(dst,c){
  const first=dst.length;
  groundCarMesh(dst,c);
  const road=roadAt(c);
  if(road){
    for(let i=first+1;i<dst.length;i+=10) dst[i]+=streetSurface(road,dst[i+1]);
  }
}
// Low-poly traffic representation used from 45 to 88 metres.
// It keeps the vehicle silhouette and lights while skipping detailed panels and trim.
function carLodMesh(dst,c){
  const first=dst.length;
  const a=Number.isFinite(c.a)?c.a:0,s=Math.sin(a),co=Math.cos(a);
  const spec=carCatalog[c.kind],watercraft=Boolean(c.watercraft);
  const w=spec?spec.w:(c.kind==="motorcycle"?.92:c.kind==="bus"?2.45:c.kind==="truck"?2.42:c.kind==="minibus"?2.15:1.92);
  const l=spec?spec.l:(c.kind==="motorcycle"?2.35:c.kind==="bus"?6.3:c.kind==="truck"?6.1:c.kind==="minibus"?4.65:3.95);
  const body=c.hp===0?steel:(c.color||rgb(105,125,139));
  const part=(x,y,z,pw,ph,pd,color,m=0)=>box(dst,c.x+x*co+z*s,y+(c.kind==="motorcycle"?x*(c.roll||0):0),c.z-x*s+z*co,pw,ph,pd,color,m,a);
  if(c.kind==="motorcycle"){
    part(0,.34,.36,.42,.25,.35,steel,2);part(0,.34,-.36,.42,.25,.35,steel,2);
    part(0,.68,0,.30,.30,.76,body,2);part(0,.91+((c.roll||0)*.18),-.16,.48,.18,.42,body,2);
    part(-.20,.73,-.20,.10,.27,.42,body,2);part(.20,.73,-.20,.10,.27,.42,body,2);
    part(0,1.08+((c.roll||0)*.25),.68,.36,.09,.15,gold,5);
    part(0,.80,-1.10,.25,.10,.09,red,c.braking?5:0);
  }else if(watercraft){
    part(0,.07,0,w*.90,.34,l*.94,body,2);
    part(0,.28,-l*.08,w*.65,.28,l*.48,glass,3);
    part(0,.47,-l*.12,w*.38,.08,l*.28,steel,2);
    part(0,.27,l*.39,w*.54,.12,.22,red,5);
  }else if(c.kind==="bus"){
    part(0,.36,0,w,1.12,l,body);
    part(0,1.32,-.05,w*.91,.70,l*.86,glass,3);
    part(0,1.82,-.05,w*.91,.10,l*.84,body);
  }else if(c.kind==="truck"){
    part(0,.38,-l*.16,w,1.02,l*.68,body);
    part(0,1.14,l*.29,w*.94,1.50,l*.29,body);
    part(0,1.35,l*.30,w*.88,.67,l*.26,glass,3);
  }else{
    part(0,.34,0,w,.58,l,body);
    const roof=spec?spec.roof:.54;
    part(0,.91,-l*.045,w*.82,roof,l*.49,glass,3);
    part(0,.91+roof,-l*.045,w*.78,.09,l*.43,body);
  }
  if(!watercraft){
    for(const side of [-1,1]) for(const end of [-1,1]){
      part(side*(w*.48),.055,end*(l*.31),.30,.52,.56,steel);
      part(side*(w*.47),.57,end*(l*.505),.28,.12,.055,end>0?paint:red,(end>0||c.braking)?5:2);
    }
  }
  if(c.patrol&&c.hp){
    part(0,c.kind==="bus"?2.02:1.48,0,1.0,.12,.30,blue,5);
    part(-.28,c.kind==="bus"?2.10:1.56,0,.25,.13,.28,red,5);
    part(.28,c.kind==="bus"?2.10:1.56,0,.25,.13,.28,blue,5);
  }
  const road=watercraft?null:roadAt(c);
  if(road){for(let i=first+1;i<dst.length;i+=10)dst[i]+=streetSurface(road,dst[i+1]);}
}
function aircraftMesh(dst,a){
  const color=rgb(213,224,226),accent=rgb(62,114,164),x=a.x,z=a.z,h=a.alt;
  const s=Math.sin(a.a),c=Math.cos(a.a);
  box(dst,x,h+.45,z,1.51,1.15,6.2,color,0,a.a);
  box(dst,x+s*1.25,h+1.21,z+c*1.25,1.40,.70,1.84,glass,3,a.a);
  box(dst,x,h+.77,z,9.9,.22,1.84,color,0,a.a);
  box(dst,x-s*2.51,h+1.14,z-c*2.51,.28,1.49,1.24,accent,0,a.a);
  box(dst,x-s*2.45,h+1.40,z-c*2.45,3.59,.16,.93,color,0,a.a);
  box(dst,x+s*3.09,h+.68,z+c*3.09,1.31,.92,.65,accent,0,a.a);
  box(dst,x+s*3.45,h+1.09,z+c*3.45,2.41,.10,.13,steel,0,a.a+simTime*27);
  for(const side of [-1,1]){
    box(dst,x+c*side*.71,h+.04,z-s*side*.71,.29,.48,.43,steel,0,a.a);
    box(dst,x+c*side*4.88,h+.90,z-s*side*4.88,.25,.15,.33,side>0?go:red,5,a.a);
  }
}
function rotorMesh(dst,h){
  const s=Math.sin(h.a),c=Math.cos(h.a),color=rgb(56,94,151);
  box(dst,h.x,h.alt,h.z,2.03,1.49,4.38,color,0,h.a);
  box(dst,h.x+s*1.56,h.alt+.38,h.z+c*1.56,1.86,.94,1.06,glass,3,h.a);
  box(dst,h.x-s*3.05,h.alt+.66,h.z-c*3.05,.45,.44,3.19,color,0,h.a);
  box(dst,h.x,h.alt+1.57,h.z,.23,.44,.24,steel,0,h.a);
  box(dst,h.x,h.alt+1.96,h.z,9.38,.06,.25,steel,0,h.rotor);
  box(dst,h.x,h.alt+1.96,h.z,9.38,.06,.25,steel,0,h.rotor+Math.PI/2);
  for(const side of [-1,1]) box(dst,h.x+c*side*1.1,h.alt-.28,h.z-s*side*1.1,.15,.14,3.89,steel,0,h.a);
  box(dst,h.x,h.alt-.17,h.z+s*.01,.41,.22,.44,simTime%.4<.2?red:blue,5,h.a);
}
const coats={civilian:rgb(140,119,155),guard:rgb(124,105,73),hostile:rgb(153,84,65),police:rgb(48,65,102),tech:rgb(76,141,105)};
function groundPersonMesh(dst,a,t){
  if(!a.hp){box(dst,a.x,.035,a.z,.65,.23,1.5,steel,0,a.a);return;}
  if(a.role==="drone"){
    const y=1.64+Math.sin(t*4)*.17;
    box(dst,a.x,y,a.z,1.25,.30,.93,steel);
    box(dst,a.x,y+.27,a.z,.49,.15,.48,gold,5);
    return;
  }
  const c=Math.cos(a.a),s=Math.sin(a.a),stride=Math.sin(a.walk)*.16,coat=a.outfitColor||coats[a.role];
  const female=Boolean(a.isFemale);
  for(const j of [-1,1]){
    box(dst,a.x+j*(.14*c+stride*s),.04,a.z+j*(-.14*s+stride*c),.23,.75,.25,steel,0,a.a);
    box(dst,a.x+j*.30*c,.87,a.z-j*.30*s,.17,.54,.23,coat,0,a.a);
  }
  box(dst,a.x,.76,a.z,female?.45:.49,.71,.33,coat,0,a.a);
  box(dst,a.x,1.47,a.z,.30,.31,.28,rgb(189,147,111),0,a.a);
  if(a.hairColor){
    box(dst,a.x,1.64,a.z-.012,.31,.11,.30,a.hairColor,0,a.a);
    if(female){
      box(dst,a.x-.145,1.43,a.z-.005,.085,.34,.12,a.hairColor,0,a.a);
      box(dst,a.x+.145,1.43,a.z-.005,.085,.34,.12,a.hairColor,0,a.a);
    }
  }
  if(a.role==="police") box(dst,a.x,1.76,a.z,.35,.085,.32,blue,0,a.a);
  if(a.role==="hostile"||a.role==="police"||(a.role==="guard"&&a.hit))
    box(dst,a.x+s*.39,1.11,a.z+c*.39,.12,.13,.50,steel,0,a.a);
}

function oval(dst,x,y,z,rx,ry,rz,color,angle){
  const c=Math.cos(angle),s=Math.sin(angle),segments=7;
  function point(p,t){
    const a=Math.cos(p)*Math.cos(t),b=Math.sin(p),d=Math.cos(p)*Math.sin(t);
    return [x+rx*a*c+rz*d*s,y+ry*b,z-rx*a*s+rz*d*c];
  }
  for(let ring=0;ring<4;ring++){
    const p=(ring/4-.5)*Math.PI,q=((ring+1)/4-.5)*Math.PI;
    for(let j=0;j<segments;j++){
      const a=j/segments*Math.PI*2,b=(j+1)/segments*Math.PI*2;
      const mid=(p+q)/2,end=(a+b)/2;
      const n=[Math.cos(mid)*Math.cos(end),Math.sin(mid),Math.cos(mid)*Math.sin(end)];
      quad(dst,point(p,a),point(p,b),point(q,b),point(q,a),
           [n[0]*c+n[2]*s,n[1],-n[0]*s+n[2]*c],color,0);
    }
  }
}
function muscleSegment(dst,a,b,width,depth,color){
  const dy=b[1]-a[1],dx=b[0]-a[0],dz=b[2]-a[2],length=Math.hypot(dx,dy,dz);
  if(length<.01) return;
  const uy=dy/length,ux=dx/length,uz=dz/length;
  const scale=Math.hypot(uy,uz)||1;
  const right=scale>.01&&Math.abs(ux)<.99?[scale,-ux*uy/scale,-ux*uz/scale]:[0,1,0];
  const forward=[right[1]*uz-right[2]*uy,right[2]*ux-right[0]*uz,right[0]*uy-right[1]*ux];
  const tmp=[];
  box(tmp,0,0,0,width,length,depth,color);
  for(let i=0;i<tmp.length;i+=10){
    for(const offset of [0,3]){
      const j=i+offset,x=tmp[j],y=tmp[j+1],z=tmp[j+2];
      tmp[j]=(offset?0:a[0])+right[0]*x+ux*y+forward[0]*z;
      tmp[j+1]=(offset?0:a[1])+right[1]*x+uy*y+forward[1]*z;
      tmp[j+2]=(offset?0:a[2])+right[2]*x+uz*y+forward[2]*z;
    }
  }
  dst.push(...tmp);
}
const pulse=(time,period)=>.5-.5*Math.cos(time*Math.PI*2/period);
function workoutMotion(kind,time,side){
  if(kind==="lift"){
    const level=pulse(time,1.52);
    return {elbow:[side*.28,-.38,.45],hand:[side*.27,-.49+level*.40,.67+Math.sin(level*Math.PI)*.15],strength:level};
  }
  if(kind==="bag"){
    const phase=(time+(side===-1?.42:0))%.84;
    const p=Math.max(0,Math.sin(Math.PI*clamp((phase-.075)/.31,0,1)))**2;
    return {elbow:[side*(.32-p*.13),-.26+p*.04,.46+p*.23],
      hand:[side*(.23-p*.135),-.08+p*.041,.58+p*.52],strength:p};
  }
  const stride=Math.sin(time*10.7+side*Math.PI/2);
  return {elbow:[side*.28,-.44,.45+stride*.13],hand:[side*.23,-.28+stride*.11,.57+stride*.21],strength:stride};
}
function exerciseWeights(dst,hand,side){
  for(const collar of [-1,1]) box(dst,hand[0]+collar*.094,hand[1]-.054,hand[2],.057,.165,.16,steel,0,side*.12);
  box(dst,hand[0],hand[1]-.020,hand[2],.18,.042,.045,paint);
}
function workoutView(dst,work){
  const kind=["run","lift","bag"][gymStations.indexOf(work.station)];
  const skin=rgb(183,137,107),cloth=rgb(67,100,102),glove=rgb(158,55,53);
  for(const side of [-1,1]){
    const {elbow,hand,strength}=workoutMotion(kind,work.elapsed,side);
    const shoulder=[side*.33,-.41,.19];
    muscleSegment(dst,shoulder,elbow,.13,.14,cloth);
    muscleSegment(dst,elbow,hand,.105,.115,skin);
    box(dst,hand[0],hand[1]-.035,hand[2],kind==="bag"?.135:.111,.106,kind==="bag"?.173:.139,kind==="bag"?glove:skin,0,side*.08+strength*.11);
    if(kind==="lift") exerciseWeights(dst,hand,side);
  }
}
function drawGymEquipment(dst,t){
  const bag=gymStations[2];
  const boxer=people.find(a=>a.activity==="bag");
  const age=training?.station===bag?training.elapsed:boxer?simTime-boxer.activityStart:0;
  const swing=age?Math.sin(age*14)*.13:0;
  const x=bag.x+.58;
  muscleSegment(dst,[x,2.18,bag.z],[x+swing,2.01,bag.z],.037,.036,steel);
  box(dst,x+swing,1.0,bag.z,.55,1.04,.59,rgb(169,55,52));
  box(dst,x+swing,1.91,bag.z,.53,.09,.55,steel);
  const tread=gymStations[0],active=training?.station===tread||people.some(a=>a.activity==="run");
  for(let i=0;i<7;i++){
    const move=(i*.19+(active?t*1.1:0))%1.30;
    plane(dst,tread.x+.58,tread.z+.65-move,.70,.024,.55,steel);
  }
}
function detailedHuman(dst,a,t){
  if(!a.hp||a.role==="drone"||dist(a,player)>40){groundPersonMesh(dst,a,t);return;}
  const s=Math.sin(a.a),c=Math.cos(a.a);
  const shade=a.skinColor||[rgb(202,153,123),rgb(159,108,83),rgb(225,177,140)][Math.abs(Math.floor((a.phase||0)*5))%3];
  const base=jobColors[a.job]||coats[a.role]||coats.hostile;
  const coat=a.outfitColor||(a.bossId===undefined?base:[rgb(46,113,152),rgb(58,103,79),rgb(166,104,46),rgb(125,71,131)][a.bossId]);
  const trim=coat.map(v=>Math.min(1,v*.7+.15));
  const playerBuild=a.isPlayer?clamp(fitness/5,0,1):0;
  const isFemale=Boolean(a.isFemale||(a.isPlayer&&playerGender==="female"));
  const hairStyle=a.isPlayer?playerHairStyle:(Number.isInteger(a.hairStyle)?clamp(a.hairStyle,0,3):0);
  const buildWidth=playerBuild*.105;
  function part(x,y,z,w,h,d,color,m=0){
    box(dst,a.x+x*c+z*s,y,a.z-x*s+z*c,w,h,d,color,m,a.a);
  }
  const activity=a.activity,age=Math.max(0,simTime-(a.activityStart||simTime));
  const workout=activity==="run"||activity==="lift"||activity==="bag";
  const seated=activity==="treatment",step=a.routine?Math.sin(a.walk)*.16*(activity?0:1):Math.sin(a.walk)*.164;
  const world=(x,y,z)=>[a.x+x*c+z*s,y,a.z-x*s+z*c];
  for(const side of [-1,1]){
    const z=activity==="run"?Math.sin(age*10.7+side*Math.PI/2)*.31:step*side;
    if(seated||a.routine){
      const ankle=world(side*.13,.12+(activity==="run"?Math.max(0,z)*.63:0),seated?.38:z);
      const knee=world(side*.13,seated?.51:.46,seated?.34:z*.48+.055);
      muscleSegment(dst,world(side*.125,seated?.65:.79,0),knee,.20,.22,steel);
      muscleSegment(dst,knee,ankle,.155,.175,steel);
      part(side*.13,ankle[1]-.072,(seated?.38:z)+.065,.175,.095,.29,steel);
    }else{
      part(side*.126,.39,z*.45,.225,.39,.26,steel);
      part(side*.133,.10,z,.17,.38,.22,steel);
      part(side*.132,.047,z+.065,.185,.096,.32,rgb(43,45,49));
    }
    if(workout||seated||activity==="exam"||activity==="sportsJump"){
      const pose=activity==="sportsJump"?{elbow:[side*.31,-.08,.10],hand:[side*.34,.34,.17]}:workoutMotion(workout?activity:"lift",age,side);
      const {elbow,hand}=pose;
      const e=world(elbow[0],elbow[1]+1.51-(seated?.25:0),elbow[2]-.29);
      const handY=hand[1]+1.43-(seated?.31:0);
      const h=world(hand[0],handY,hand[2]-.28);
      muscleSegment(dst,world(side*.261,1.40-(seated?.25:0),0),e,.144,.164,coat);
      muscleSegment(dst,e,h,.119,.127,trim);
      part(hand[0],handY-.035,hand[2]-.28,.119,.105,.148,activity==="bag"?red:shade);
      if(activity==="lift") exerciseWeights(dst,h,side);
    }else if(!(a.isPlayer&&weapon>0)){
      const arm=playerBuild*.035;
      part(side*(.285+playerBuild*.025),1.02,-z*.45,.162+arm,.33,.21+arm*.45,coat);
      part(side*.32,.80,-z*.78,.129+arm*.45,.255,.164+arm*.35,trim);
      part(side*.32,.76,-z*.78,.131+arm*.45,.116,.153+arm*.3,shade);
      if(a.isPlayer&&playerBuild>.08){
        oval(dst,a.x+side*(.30*c)*1+(-.01*s),1.05,a.z-side*.30*s,.115+arm*.5,.15+arm,.125+arm*.45,coat,a.a);
      }
    }
  }
  const upperStart=dst.length;
  part(0,.72,0,(isFemale?.405:.455)+buildWidth*.7,.18,.33+buildWidth*.35,steel);
  part(0,.87,0,(isFemale?.43:.45)+buildWidth,.37,.305+buildWidth*.48,coat);
  part(0,1.21,-.005,(isFemale?.475:.531)+buildWidth*1.15,.275+buildWidth*.22,.323+buildWidth*.38,coat);
  if(isFemale) part(0,.59,0,.405+buildWidth,.20,.35+buildWidth*.28,coat);
  if(isFemale&&!a.isPlayer&&a.accentColor){
    const accent=a.accentColor;
    if(a.accessoryStyle===0) part(0,1.37,.17,.22,.065,.035,accent);
    else if(a.accessoryStyle===1){part(-.22,1.02,.105,.055,.34,.045,accent);part(-.27,.78,.16,.17,.22,.075,accent);}
    else if(a.accessoryStyle===2){part(.15,1.12,.17,.075,.31,.04,accent);part(.15,.92,.195,.11,.10,.045,accent);}
    else{part(0,1.38,.17,.27,.09,.045,accent);part(0,1.30,.19,.18,.055,.035,gold);}
  }
  part(0,.91,.166,.022,.44,.016,trim);
  part(-.14,1.19,.159,.095,.11,.021,trim);
  part(0,1.45,0,.14,.135,.146,shade);
  // Companion names are written on the chest using small mesh-built seven-segment labels.
  if(a.name==="Bahadır"||a.name==="Ömer"||a.name==="Yaman"){
    const glyph={
      B:["f","e","g","c","d"],A:["a","b","c","e","f","g"],H:["b","c","e","f","g"],
      D:["b","c","d","e","g"],I:["f","e"],R:["a","b","e","f","g"],O:["a","b","c","d","e","f"],
      M:["f","b","e","c","g"],E:["a","f","g","e","d"],Y:["f","b","g","c","d"],N:["f","e","b","c","g"]
    };
    const chars=a.name==="Bahadır"?["B","A","H","A","D","I","R"]:a.name==="Ömer"?["Ö","M","E","R"]:["Y","A","M","A","N"];
    const pitch=chars.length===7?.052:chars.length===5?.066:.072,startX=-(chars.length-1)*pitch/2;
    for(let i=0;i<chars.length;i++){
      const cx=startX+i*pitch,ch=chars[i],segments=glyph[ch==="Ö"?"O":ch]||[];
      if(segments.includes("a"))part(cx,1.315,.184,.031,.008,.018,rgb(250,250,239),5);
      if(segments.includes("g"))part(cx,1.215,.184,.031,.008,.018,rgb(250,250,239),5);
      if(segments.includes("d"))part(cx,1.115,.184,.031,.008,.018,rgb(250,250,239),5);
      if(segments.includes("f"))part(cx-.019,1.265,.184,.008,.039,.018,rgb(250,250,239),5);
      if(segments.includes("b"))part(cx+.019,1.265,.184,.008,.039,.018,rgb(250,250,239),5);
      if(segments.includes("e"))part(cx-.019,1.165,.184,.008,.039,.018,rgb(250,250,239),5);
      if(segments.includes("c"))part(cx+.019,1.165,.184,.008,.039,.018,rgb(250,250,239),5);
      if(ch==="Ö"){
        part(cx-.012,1.365,.184,.012,.012,.018,rgb(250,250,239),5);
        part(cx+.012,1.365,.184,.012,.012,.018,rgb(250,250,239),5);
      }
    }
  }
  if(a.isPlayer&&playerOutfitStyle===1){
    part(-.19,1.20,.172,.065,.30,.035,gold);
    part(.19,1.20,.172,.065,.30,.035,gold);
  }else if(a.isPlayer&&playerOutfitStyle===2){
    part(0,1.39,.125,.28,.10,.075,trim);
    part(0,.92,.18,.24,.08,.035,steel);
  }else if(a.isPlayer&&playerOutfitStyle===3){
    part(0,1.18,.176,.37,.30,.045,trim);
    part(0,1.35,.194,.18,.055,.025,steel);
  }else if(a.isPlayer&&playerOutfitStyle===4){
    part(-.19,.61,.12,.055,.34,.05,trim);
    part(.19,.61,.12,.055,.34,.05,trim);
  }else if(a.isPlayer&&playerOutfitStyle===5){
    part(0,1.38,.13,.29,.10,.08,trim);
    part(-.21,1.15,.17,.07,.22,.04,gold);
    part(.21,1.15,.17,.07,.22,.04,gold);
  }else if(a.isPlayer&&playerOutfitStyle===6){
    part(0,1.35,.16,.32,.08,.06,gold);
    part(0,.63,.15,.39,.075,.055,trim);
  }
  oval(dst,a.x,1.66,a.z,.15,.195,.136,shade,a.a);
  if(a.hairColor){
    part(0,1.79,-.008,.31,.075,.29,a.hairColor);
    if(a.name==="Yaman"){
      // Neat side-swept hair and a clean layered jacket make Yaman visually distinct.
      part(-.055,1.835,.015,.235,.105,.245,a.hairColor);
      part(.075,1.855,.045,.18,.082,.19,a.hairColor);
      part(0,1.79,.115,.285,.065,.075,a.hairColor);
      part(0,1.16,.188,.115,.285,.022,rgb(235,239,242));
      part(-.105,1.245,.194,.045,.20,.026,rgb(66,155,177));
      part(.105,1.245,.194,.045,.20,.026,rgb(66,155,177));
      part(.205,1.30,.172,.045,.09,.025,gold);
    }
    if(isFemale){
      part(0,1.57,-.105,.34,.34,.18,a.hairColor);
      if(hairStyle===0){
        // Uzun ve açık saç.
        part(-.145,1.55,.015,.105,.42,.13,a.hairColor);
        part(.145,1.55,.015,.105,.42,.13,a.hairColor);
      }else if(hairStyle===1){
        // Omuz hizasında kısa saç.
        part(-.145,1.56,-.005,.105,.28,.13,a.hairColor);
        part(.145,1.56,-.005,.105,.28,.13,a.hairColor);
      }else if(hairStyle===2){
        // Topuz.
        part(0,1.84,-.075,.20,.16,.18,a.hairColor);
        part(0,1.71,-.16,.18,.20,.12,a.hairColor);
      }else{
        // Arkaya toplanmış at kuyruğu.
        part(-.145,1.55,.015,.105,.32,.13,a.hairColor);
        part(.145,1.55,.015,.105,.32,.13,a.hairColor);
        part(0,1.48,-.235,.13,.34,.13,a.hairColor);
      }
    }
    if(a.isPlayer){
      if(playerHairStyle===1) part(.045,1.82,.065,.24,.09,.22,a.hairColor);
      else if(playerHairStyle===2){
        for(const dx of [-.105,0,.105]) part(dx,1.86,-.015,.11,.15,.12,a.hairColor);
      }else if(playerHairStyle===3){
        for(const dx of [-.12,-.04,.04,.12]) part(dx,1.82,-.005,.12,.11,.15,a.hairColor);
        part(0,1.87,-.015,.19,.08,.18,a.hairColor);
      }
    }
  }
  part(-.061,1.67,.118,.039,.027,.012,steel);
  part(.061,1.67,.118,.039,.027,.012,steel);
  part(0,1.60,.125,.05,.071,.039,shade);
  if(a.role==="police"||a.bossId!==undefined){
    part(0,1.76,.037,.324,.071,.346,a.role==="police"?blue:coat);
    part(0,1.74,.154,.251,.041,.194,steel);
  }else{
    oval(dst,a.x-s*.025,1.755,a.z-c*.025,.157,.108,.137,rgb(66,49,42),a.a);
  }
  if(a.isPlayer&&weapon>0&&!player.car&&!player.plane&&!training){
    const lift=aiming?.10:0;
    const rs=world(.27,1.34,0),re=world(.34,1.19,.32),rh=world(.20,1.16+lift,.61);
    muscleSegment(dst,rs,re,.145+playerBuild*.025,.145+playerBuild*.02,coat);
    muscleSegment(dst,re,rh,.112+playerBuild*.02,.12+playerBuild*.02,shade);
    part(.20,1.17+lift,.82,.145,.135,weapon===3||weapon===5?.72:.48,steel);
    part(.20,1.055+lift,.70,.115,.19,.14,steel);
    part(.20,1.175+lift,weapon===3||weapon===5?1.19:1.04,.055,.055,.12,gold,5);
    if(weapon===4) part(.20,1.12+lift,.88,.19,.065,.29,rgb(155,103,70));
    if(weapon===5) part(.20,1.25+lift,.90,.095,.055,.34,go,5);
    if(aiming){
      const ls=world(-.27,1.34,0),le=world(-.22,1.18,.38),lh=world(.08,1.16+lift,.77);
      muscleSegment(dst,ls,le,.145+playerBuild*.025,.145+playerBuild*.02,coat);
      muscleSegment(dst,le,lh,.108+playerBuild*.02,.115+playerBuild*.02,shade);
    }
  }
  if(a.job==="Doktor") part(-.14,1.19,.174,.078,.096,.026,tealBadge);
  if(seated) for(let i=upperStart+1;i<dst.length;i+=10) dst[i]-=.25;
  if(a.role==="hostile"||a.role==="police"||(a.role==="guard"&&a.hit)) part(.24,1.105,.46,.11,.114,.53,steel);
}
function armoredMesh(dst,c){
  const s=Math.sin(c.a),t=Math.cos(c.a),olive=rgb(107,114,76);
  const block=(x,y,z,w,h,d,color)=>box(dst,c.x+x*t+z*s,y,c.z-x*s+z*t,w,h,d,color,0,c.a);
  block(0,.30,0,2.55,.78,4.45,olive);
  block(0,1.07,-.22,1.76,.57,1.82,rgb(127,133,91));
  block(0,1.27,1.17,.30,.29,1.81,rgb(74,83,66));
  for(const side of [-1,1]){
    block(side*1.21,.055,0,.47,.65,4.18,steel);
    for(let i=-1.65;i<1.85;i+=.52) block(side*1.23,.105,i,.49,.46,.33,olive);
  }
}

function drawTrain(dst,t){
  for(const line of railLines){
    if(Math.abs(player.z-line.z)>105) continue;
    const length=line.end-line.start;
    const phase=(t*.048+line.line*.147)%2;
    const x=line.start+length*(phase<=1?phase:2-phase),z=line.z;
    if(Math.hypot(player.x-x,player.z-z)>133) continue;
    for(let i=0;i<3;i++){
      const front=x-i*7.4*(phase<=1?1:-1);
      if(front<line.start-2||front>line.end+2) continue;
      const body=line.line%2?rgb(115,149,168):rgb(173,189,184);
      box(dst,front,.39,z,6.83,2.82,2.30,body);
      box(dst,front,3.13,z,6.50,.20,2.16,steel);
      box(dst,front,1.34,z+1.16,6.55,.15,.035,rgb(63,155,196));
      box(dst,front,1.34,z-1.16,6.55,.15,.035,rgb(63,155,196));
      for(const j of [-2.04,0,2.04]){
        box(dst,front+j,1.76,z+1.16,1.22,.72,.05,glass,3);
        box(dst,front+j,1.76,z-1.16,1.22,.72,.05,glass,3);
      }
      box(dst,front,.19,z,4.8,.31,2.16,steel);
    }
  }
}

function personMesh(dst,a,t){
  if(a&&Number.isFinite(a.x)&&Number.isFinite(a.z)&&dist(a,player)<54&&!a.hidden&&!a.ejected) contactShadow(dst,a.x,a.z,.86,.62,streetHeight(a)+.018,.25);
  const start=dst.length;
  if(a.recoverAt&&simTime>=a.recoverAt){a.ejected=0;a.stationary=false;a.recoverAt=0;}
  detailedHuman(dst,a,t);
  const visualScale=Number.isFinite(a.visualScale)?clamp(a.visualScale,1,1.12):1;
  if(visualScale!==1){
    for(let i=start;i<dst.length;i+=10){
      dst[i]=a.x+(dst[i]-a.x)*visualScale;
      dst[i+1]*=visualScale;
      dst[i+2]=a.z+(dst[i+2]-a.z)*visualScale;
    }
  }
  if(a.ejected){
    const angle=a.ejected*1.33,c=Math.cos(angle),s=Math.sin(angle),u=Math.cos(a.a),v=Math.sin(a.a);
    for(let i=start;i<dst.length;i+=10){
      const y=dst[i+1],side=(dst[i]-a.x)*u-(dst[i+2]-a.z)*v;
      const shift=side*c+y*s-side;
      dst[i]+=u*shift;dst[i+2]-=v*shift;dst[i+1]=Math.max(.025,y*c-side*s);
    }
  }
  const height=streetHeight(a)+(a.treadmillRun&&a.activity==="run"?.41:(a.sportJumpHeight||0));
  if(height) for(let i=start+1;i<dst.length;i+=10) dst[i]+=height;
}
function batch(buffer,count){
  gl.bindBuffer(gl.ARRAY_BUFFER,buffer);
  attrs.forEach((id,i)=>{
    gl.enableVertexAttribArray(id);gl.vertexAttribPointer(id,i===3?1:3,gl.FLOAT,false,40,i*12);
  });
  gl.drawArrays(gl.TRIANGLES,0,count);
}
let dynamicUpload=new Float32Array(65536);
let dynamicGpuCapacity=dynamicUpload.length;
gl.bindBuffer(gl.ARRAY_BUFFER,dynamicBuffer);
gl.bufferData(gl.ARRAY_BUFFER,dynamicGpuCapacity*4,gl.DYNAMIC_DRAW);
function dynamic(mesh){
  if(mesh.length>dynamicUpload.length){
    let capacity=dynamicUpload.length;
    while(capacity<mesh.length) capacity*=2;
    dynamicUpload=new Float32Array(capacity);
    dynamicGpuCapacity=capacity;
    gl.bindBuffer(gl.ARRAY_BUFFER,dynamicBuffer);
    gl.bufferData(gl.ARRAY_BUFFER,dynamicGpuCapacity*4,gl.DYNAMIC_DRAW);
  }else{
    gl.bindBuffer(gl.ARRAY_BUFFER,dynamicBuffer);
  }
  dynamicUpload.set(mesh,0);
  gl.bufferSubData(gl.ARRAY_BUFFER,0,dynamicUpload.subarray(0,mesh.length));
  batch(dynamicBuffer,mesh.length/10);
}
function view(x,y,z,yaw,pitch,zoom=1.39){
  if(shake>0){yaw+=(Math.random()-.5)*shake;pitch+=(Math.random()-.5)*shake;}
  recordSectorView(x,y,z,yaw,pitch,zoom);cam={x,y,z,yaw,pitch,zoom};
  const s=Math.sin(yaw),c=Math.cos(yaw),u=Math.sin(pitch),v=Math.cos(pitch);
  gl.uniform3f(uni.eye,x,y,z);gl.uniform3f(uni.right,c,0,-s);
  gl.uniform3f(uni.up,-s*u,v,-c*u);gl.uniform3f(uni.forward,s*v,u,c*v);
  gl.uniform2f(uni.lens,zoom*canvas.height/canvas.width,zoom);
}
const map=$("map").getContext("2d");
function mini(q){
  const x=a=>6+(a-cityBounds.west)*142/(cityBounds.east-cityBounds.west),z=a=>77-a*70/cityBounds.north;
  const waterTop=z(20),waterBottom=z(-20);
  map.fillStyle="#294754";map.fillRect(0,0,154,154);
  map.fillStyle="#1c2a31";map.fillRect(0,0,154,waterTop);map.fillRect(0,waterBottom,154,154-waterBottom);map.fillStyle="#2f7897";map.fillRect(0,waterTop,154,waterBottom-waterTop);
  map.fillStyle="#28583d";map.fillRect(x(forestSpot.x-56),z(forestSpot.z+50),112*142/(cityBounds.east-cityBounds.west),100*70/cityBounds.north);
  map.fillStyle="#3a8ba8";map.fillRect(x(marinaSpot.x-12),z(marinaSpot.z+13),24*142/(cityBounds.east-cityBounds.west),26*70/cityBounds.north);
  map.fillStyle="#8b6c54";map.fillRect(x(stadiumSpot.x-23.5),z(stadiumSpot.z+25),47*142/(cityBounds.east-cityBounds.west),50*70/cityBounds.north);
  map.strokeStyle="#62747d";map.lineWidth=1.5;
  for(const i of xs){
    map.beginPath();
    if(bridges.includes(i)){map.moveTo(x(i),0);map.lineTo(x(i),154);}
    else{map.moveTo(x(i),0);map.lineTo(x(i),waterTop);map.moveTo(x(i),waterBottom);map.lineTo(x(i),154);}
    map.stroke();
  }
  for(const i of zs){map.beginPath();map.moveTo(0,z(i));map.lineTo(154,z(i));map.stroke();}
  for(const road of raisedStreets){
    map.strokeStyle="#8bbaff";map.lineWidth=2.3;map.beginPath();
    map.moveTo(x(road.x),z(road.start));map.lineTo(x(road.x),z(road.end));map.stroke();
    map.fillStyle="#b9d9ff";
    for(const end of [road.start,road.end]) map.fillRect(x(road.x)-2,z(end)-2,4,4);
  }
  function dot(a,color,r){map.fillStyle=color;map.beginPath();map.arc(x(a.x),z(a.z),r,0,Math.PI*2);map.fill();}
  for(const district of cityDistricts) dot(district,district.mark,1.75);
  dot(home,"#97edbb",3);dot(depot,"#97edbb",3);dot(hospital,"#72e7bd",3);dot(precinct,"#ff9a91",3);dot(airport,"#ffda7f",3);
  for(const property of homeProperties) dot(property,ownedHomes.includes(property.id)?"#8bf0bf":"#e9c47b",2.2);
  dot(park,"#6ef17f",3);dot(runway,"#8ae9f7",3);dot(aircraft,"#d9f6fa",2);
  for(const stop of stops) dot(stop,"#6eaff0",1.3);
  for(const room of interiors) dot(room,"#c4a3ed",2.5);
  dot(garage,"#66d7ad",3);dot(workBoard,"#79c1fa",2.5);
  for(const v of [starterHome,barber,clothing,grocer,fireStation,mosque,parking]) dot(v,"#dfc18b",2.1);
  dot(caveSpot,"#74dce8",2.5);
  dot(marinaSpot,"#6fd7ee",3.0);dot(universitySpot,"#ffc77a",2.8);
  dot(stadiumSpot,"#ffc77a",3.0);for(const g of grid)dot(g,cityFlags["grid"+g.n]?"#4ff":"#ff4",3);dot(wash,"#fff",2.5);dot(ramazan,"#f55",3);dot(bahadir,"#4bf",3);dot(omer,"#5d7",3);dot(volleyballSpot,"#ed8ce3",2.6);dot(basketballSpot,"#ff9b62",2.6);dot(aquariumSpot,"#6fd7ee",2.8);
  dot(botanicalSpot,"#8de28d",2.8);dot(forestSpot,"#8de28d",3.3);dot(mall,"#ffc77a",3.1);dot(appleStoreSpot,"#e9edf2",2.7);dot(picnicSpot,"#83d68b",3.0);dot(metroEntrance,"#53d7ee",3.0);for(const dock of ferryDocks) dot(dock,"#6fd7ee",2.1);
  for(const spot of transitStops) dot(spot,spot.kind==="train"?"#63cfff":"#93dd94",spot.kind==="train"?1.65:1.25);
  for(const a of bosses) if(a.hp) dot(a,"#fa9b77",2.3);
  const guide=routePoints(q);
  if(guide.length>1){map.strokeStyle="#51cbdc";map.lineWidth=1.4;map.beginPath();
    guide.forEach(([a,b],i)=>i?map.lineTo(x(a),z(b)):map.moveTo(x(a),z(b)));map.stroke();}
  if(q) dot(q,"#ffd26c",3.1);
  const baseX=x(depotGate.x),baseY=z(depotGate.z);
  map.fillStyle="#422821";map.fillRect(baseX-4,baseY-3,8,7);
  map.strokeStyle="#ffc987";map.lineWidth=1.0;map.strokeRect(baseX-4,baseY-3,8,7);
  map.fillStyle="#fff0d5";map.font="bold 9px system-ui";
  map.fillText("ÜS",Math.min(140,baseX+6),Math.max(10,baseY+3));
  if(stars) for(const a of people) if(a.hp&&a.role==="police") dot(a,"#a4baff",2);
  if(stars) for(const c of cars) if(c.hp&&c.patrol&&c.driver) dot(c,"#679eff",3);
  if(stars>=4) dot(helicopter,"#92cfff",3);
  dot(player,"#fff",3.6);
  map.strokeStyle="#fff";map.lineWidth=1.7;map.beginPath();map.moveTo(x(player.x),z(player.z));
  map.lineTo(x(player.x+8*Math.sin(player.yaw)),z(player.z+8*Math.cos(player.yaw)));map.stroke();
}

function weatherAt(seconds){
  const period=210,elapsed=Math.max(0,seconds),segment=Math.floor(elapsed/period)%5;
  const patterns=[
    {name:"Güneşli",icon:"☀️",rain:0,fog:0,snow:false},
    {name:"Yağmurlu",icon:"🌧️",rain:.86,fog:.16,snow:false},
    {name:"Sisli",icon:"🌫️",rain:0,fog:.92,snow:false},
    {name:"Fırtınalı",icon:"⛈️",rain:1,fog:.42,snow:false},
    {name:"Karlı",icon:"❄️",rain:0,fog:.28,snow:true}
  ];
  const seasons=["İlkbahar","Yaz","Sonbahar","Kış"];
  const season=seasons[Math.floor(elapsed/(period*5))%seasons.length];
  return {...patterns[segment],season,remaining:Math.ceil(period-(elapsed%period))};
}
function lightCycle(seconds){
  const elapsed=Math.max(0,seconds);
  const segment=Math.floor(elapsed/300),within=elapsed%300;
  const night=segment%2===1;
  const t=clamp(within/16,0,1);
  const transition=t*t*(3-2*t);
  const darkness=segment===0?0:night?transition:1-transition;
  return {night,darkness,remaining:Math.ceil(300-within)};
}
let nextSkyUpdate=-Infinity;
function updateDaylight(t){
  const cycle=lightCycle(simTime),weather=weatherAt(simTime);
  gl.uniform1f(uni.nightAmount,cycle.darkness);
  gl.uniform1f(uni.weatherFog,weather.fog);
  gl.uniform1f(uni.rainAmount,weather.rain);
  // Güneş, gökyüzü ve zeminden gelen ayrı ışık katkıları.
  gl.uniform3f(uni.sunDirection,-.60,.80,-.45);
  const sunMix=cycle.darkness;
  gl.uniform3f(uni.sunColor,
    1.00-.70*sunMix,
    .93-.52*sunMix,
    .82-.24*sunMix);
  gl.uniform3f(uni.skyAmbient,
    .37-.32*sunMix,
    .48-.40*sunMix,
    .62-.49*sunMix);
  gl.uniform3f(uni.groundAmbient,
    .19-.16*sunMix,
    .18-.15*sunMix,
    .16-.12*sunMix);
  gl.uniform1f(uni.sunStrength,(1.48*(1.0-sunMix)+.12*sunMix)*(1.0-weather.fog*.38));
  const rainLayer=$("weatherLayer");
  rainLayer.className=weather.snow?"snow":weather.rain>.95?"storm":weather.rain>.1?"rain":weather.fog>.2?"fog":"";
  const weatherMin=String(Math.floor(weather.remaining/60)).padStart(2,"0");
  const weatherSec=String(weather.remaining%60).padStart(2,"0");
  $("weatherStatus").textContent=weather.icon+" "+weather.name+" · "+weather.season+" · "+weatherMin+":"+weatherSec;
  if(t<nextSkyUpdate) return;
  nextSkyUpdate=t+1/30;
  const blend=(a,b)=>a.map((value,i)=>Math.round(value+(b[i]-value)*cycle.darkness));
  const sky=blend([61,119,171],[8,14,35]).join(","),horizon=blend([213,220,224],[49,59,90]).join(","),
    middle=blend([130,178,214],[24,37,67]).join(",");
  // Tek, sabit gökyüzü gradyanı: kamera döndükçe kayan beyaz parıltı/dot katmanları yok.
  canvas.style.backgroundImage="linear-gradient(to bottom,rgb("+sky+"),rgb("+middle+") 63%,rgb("+horizon+"))";
  canvas.style.backgroundColor="rgb("+sky+")";
  const min=String(Math.floor(cycle.remaining/60)).padStart(2,"0");
  const sec=String(cycle.remaining%60).padStart(2,"0");
  $("clock").textContent=(cycle.night?"Akşam":"Gündüz")+"  ·  "+min+":"+sec;
}


let roadMotor=null;
function updateRoadMotor(car){
  if(!audio||audio.state!=="running") return;
  const audible=!!car&&playing&&!ending&&!muted;
  if(!roadMotor&&!audible) return;
  if(!roadMotor){
    const main=audio.createOscillator(),bass=audio.createOscillator(),gain=audio.createGain();
    main.type="triangle";
    bass.type="sine";
    gain.gain.value=0;
    main.connect(gain);
    bass.connect(gain);
    gain.connect(audio.destination);
    main.start();bass.start();
    roadMotor={main,bass,gain,updated:-1};
  }
  const now=audio.currentTime;
  if(now-roadMotor.updated<.045) return;
  roadMotor.updated=now;
  if(!audible){
    roadMotor.gain.gain.setTargetAtTime(0,now,.10);
    return;
  }
  const profile=drivingProfile(car),speed=Math.abs(car.speed);
  // keydown/keyup map remapped physical keys to the canonical forward action (KeyW).
  const accelerating=keys.has(neonKeyDefaults.forward)&&speed<profile.boost-.4;
  const pitch=profile.engine+speed*3.1+(accelerating?12:0);
  roadMotor.main.frequency.setTargetAtTime(pitch,now,.10);
  roadMotor.bass.frequency.setTargetAtTime(pitch*.5,now,.12);
  roadMotor.gain.gain.setTargetAtTime(.008+Math.min(.018,speed*.00085)+(accelerating?.007:0),now,.13);
}

function carStatus(car){
  const speed=Math.round(Math.abs(car.speed)*3.6);
  const fuel=Math.round(car.fuel??100);
  return " · "+drivingProfile(car).name+" "+speed+" km/sa · Araç "+Math.ceil(100*car.hp/vehicleLimit(car))+"% · Yakıt "+fuel+"%";
}


const shadowSide=[.60,0,-.80];
const shadowUp=[.5838,.6849,.4379];
const shadowForward=[.5472,-.7289,.4104];
let sunlightMap=null,shadowFallback=null,shadowCenter=null,shadowUpdated=-Infinity;

function setupSunlight(){
  const available=gl.getParameter(gl.MAX_TEXTURE_SIZE);
  if(!available) return;
  gl.activeTexture(gl.TEXTURE0);
  shadowFallback=gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D,shadowFallback);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);
  gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array([255,255,0,255]));
  if(available<512) return;
  const preferredDim=Math.min(512,available);
  const sizes=[preferredDim];
  if(preferredDim>512) sizes.push(512);
  const program=gl.createProgram();
  gl.attachShader(program,shader(gl.VERTEX_SHADER,"sunVert"));
  gl.attachShader(program,shader(gl.FRAGMENT_SHADER,"sunFrag"));
  gl.linkProgram(program);
  if(!gl.getProgramParameter(program,gl.LINK_STATUS)) { gl.deleteProgram(program); return; }
  let texture=null,frame=null,depth=null,dim=preferredDim,ready=false;
  for(const size of sizes){
    dim=size;texture=gl.createTexture();frame=gl.createFramebuffer();depth=gl.createRenderbuffer();
    gl.bindTexture(gl.TEXTURE_2D,texture);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,dim,dim,0,gl.RGBA,gl.UNSIGNED_BYTE,null);
    gl.bindRenderbuffer(gl.RENDERBUFFER,depth);
    gl.renderbufferStorage(gl.RENDERBUFFER,gl.DEPTH_COMPONENT16,dim,dim);
    gl.bindFramebuffer(gl.FRAMEBUFFER,frame);
    gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,texture,0);
    gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,depth);
    ready=gl.checkFramebufferStatus(gl.FRAMEBUFFER)===gl.FRAMEBUFFER_COMPLETE;
    gl.bindFramebuffer(gl.FRAMEBUFFER,null);
    gl.bindRenderbuffer(gl.RENDERBUFFER,null);
    if(ready) break;
    gl.deleteFramebuffer(frame);gl.deleteRenderbuffer(depth);gl.deleteTexture(texture);
    texture=null;frame=null;depth=null;
  }
  if(!ready){gl.deleteProgram(program);return;}
  const uniforms=Object.fromEntries(["shadeCenter","shadeSide","shadeUp","shadeForward"]
    .map(name=>[name,gl.getUniformLocation(program,name)]));
  sunlightMap={program,uniforms,texture,frame,dim,pos:gl.getAttribLocation(program,"pos")};
}
setupSunlight();

function shadeBasis(uniforms,center){
  gl.uniform3fv(uniforms.shadeCenter,center);
  gl.uniform3fv(uniforms.shadeSide,shadowSide);
  gl.uniform3fv(uniforms.shadeUp,shadowUp);
  gl.uniform3fv(uniforms.shadeForward,shadowForward);
}
function updateSunlight(t){
  if(!sunlightMap){
    gl.uniform1f(uni.shadeEnabled,0);
    if(shadowFallback) gl.bindTexture(gl.TEXTURE_2D,shadowFallback);
    return;
  }
  const m=sunlightMap;
  const focus=mayorScene?electionSquare:transit?.camera||player;
  const center=[Math.round(focus.x/25)*25,10,Math.round(focus.z/25)*25];
  const shift=shadowCenter?Math.hypot(center[0]-shadowCenter[0],center[2]-shadowCenter[2]):Infinity;
  if(shift>=25&&(t-shadowUpdated>.62||shift>=70)&&lightCycle(simTime).darkness<.95){
    gl.bindTexture(gl.TEXTURE_2D,shadowFallback);
    gl.bindFramebuffer(gl.FRAMEBUFFER,m.frame);
    gl.useProgram(m.program);
    gl.viewport(0,0,m.dim,m.dim);
    gl.clearColor(1,1,0,1);
    gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
    shadeBasis(m.uniforms,center);
    gl.bindBuffer(gl.ARRAY_BUFFER,fixed);
    for(const attribute of attrs) if(attribute!==m.pos) gl.disableVertexAttribArray(attribute);
    gl.enableVertexAttribArray(m.pos);
    gl.vertexAttribPointer(m.pos,3,gl.FLOAT,false,40,0);
    drawStaticShadows(center,shadowSide,shadowUp,shadowForward);
    gl.bindFramebuffer(gl.FRAMEBUFFER,null);
    gl.useProgram(program);
    shadowCenter=center;shadowUpdated=t;
  }
  gl.activeTexture(gl.TEXTURE0);
  gl.bindTexture(gl.TEXTURE_2D,m.texture);
  gl.uniform1i(uni.shadeTexture,0);
  gl.uniform1f(uni.shadePixel,1/m.dim);
  gl.uniform1f(uni.shadeEnabled,shadowCenter?1:0);
  shadeBasis(uni,shadowCenter||center);
}

let pixelQuality=.80,frameAverage=.020,qualityReviewAt=0,trainRenderTime=0;
function drawHomeDecor(dst){
  const nearStarter=dist(player,starterHome)<26;
  const property=homeProperties.find(p=>dist(player,p)<24&&ownedHomes.includes(p.id));
  if(!nearStarter&&!property) return;
  const spot=nearStarter?{x:starterHome.x,z:starterHome.front+7.4}:property;
  if(cityFlags.homeSofa){
    box(dst,spot.x-1.35,.48,spot.z,2.0,.72,.86,rgb(91,116,126),8);
    box(dst,spot.x-1.35,.88,spot.z-.34,2.0,.15,.18,rgb(111,137,148),8);
  }
  if(cityFlags.homeTV){
    box(dst,spot.x+1.65,1.08,spot.z-1.6,1.25,.88,.12,steel,2);
    box(dst,spot.x+1.65,1.10,spot.z-1.52,1.08,.68,.035,glass,3);
  }
  if(cityFlags.homeBed){
    box(dst,spot.x+1.8,.27,spot.z+1.6,1.5,.42,2.0,woodColor(),8);
    box(dst,spot.x+1.8,.53,spot.z+1.6,1.42,.17,1.9,rgb(232,235,219),8);
  }
}

function drawSportsEvents(dst,t){
  const visible=[];
  for(const kind of ["football","volleyball","basketball"]){
    if(activeSportMatch&&activeSportMatch.kind===kind)continue;
    const g=sportAISim[kind];if(!g||!g.spot||!g.ball||!Number.isFinite(g.ball.x)||!Number.isFinite(g.ball.y)||!Number.isFinite(g.ball.z)||dist(player,g.spot)>100)continue;
    visible.push(g);
    const b=g.ball;
    const color=kind==="football"?rgb(247,245,231):kind==="basketball"?rgb(226,112,48):rgb(231,218,118);
    const radius=kind==="basketball"?.31:kind==="volleyball"?.30:.36;
    oval(dst,b.x,b.y,b.z,radius,radius,radius,color,0);
    for(let i=0;i<5;i++){
      const a=i*Math.PI*2/5+t*(kind==="football"?1.3:1.8);
      oval(dst,b.x+Math.cos(a)*radius*.62,b.y+Math.sin(a)*radius*.48,b.z+Math.sin(a)*radius*.62,.055,.055,.055,steel,0);
    }
    if(kind==="basketball"){
      // Slightly exaggerated orange panel seams for the moving ball.
      for(let i=-1;i<=1;i++) box(dst,b.x+i*.10,b.y,b.z,.025,.025,.53,steel,2,i*.35);
    }
  }
  const status=$("matchStatus");
  if(visible.length){
    const g=visible.sort((a,b)=>dist(player,a.spot)-dist(player,b.spot))[0];
    const title={football:"FUTBOL",volleyball:"VOLEYBOL",basketball:"BASKETBOL"}[g.kind];
    status.style.display="block";status.textContent=title+" · Mavi "+g.score[0]+" - "+g.score[1]+" Kırmızı · 3v3 MAÇ";
  }else status.style.display="none";
}

let neonCullNext=0,neonCullX=Infinity,neonCullZ=Infinity;
let neonVisibleCars=[],neonVisiblePeople=[],neonVisibleCats=[];
function neonRefreshVisible(t){
  const moved=Math.hypot(player.x-neonCullX,player.z-neonCullZ);
  if(t<neonCullNext&&moved<7) return;
  neonCullNext=t+.10;neonCullX=player.x;neonCullZ=player.z;
  neonVisibleCars=cars.map(car=>({car,distance:dist(car,player)})).filter(item=>item.distance<60);
  neonVisiblePeople=people.filter(actor=>actor.hp>0&&dist(actor,player)<95);
  neonVisibleCats=cats.filter(cat=>dist(cat,player)<42);
}
const movingMesh=[];
function render(t){
  trainRenderTime=t;
  neonRefreshVisible(t);
  const ratio=Math.min(devicePixelRatio||1,1.0)*pixelQuality;
  const w=Math.max(1,Math.round(canvas.clientWidth*ratio)),h=Math.max(1,Math.round(canvas.clientHeight*ratio));
  if(!w||!h) return;
  if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h;}
  updateSunlight(t);
  gl.uniform1f(uni.detailLevel,Math.max(.55,pixelQuality));
  gl.viewport(0,0,w,h);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  const aimingNow=playing&&aiming&&!ending&&!mayorScene&&!player.car&&!player.plane;
  $("scope").style.display=aimingNow&&weapon===3?"block":"none";
  $("aim").style.display=ending||mayorScene||!playing?"none":"block";
  if(mayorScene){
    const e=electionSquare,time=mayorScene.elapsed;
    const progress=clamp(time/8.5,0,1),ease=progress*progress*(3-2*progress);
    const x=e.x-5.4+ease*7.74,z=e.z-7.9+ease*2.46,y=4.4-ease*1.53;
    view(x,y,z,Math.atan2(e.x-x,e.z+1.8-z),Math.atan2(2.16-y,Math.hypot(e.x-x,e.z+1.8-z)),1.65);
  }else if(transit?.camera){
    const c=transit.camera;
    view(c.x-Math.sin(c.a)*5,3.85,c.z-Math.cos(c.a)*5,c.a,-.18);
  }else if(ending&&ending.time>=3){
    const a=aircraft,x=a.x+29,z=a.z+11,y=a.alt+13;
    view(x,y,z,Math.atan2(a.x-x,a.z-z),Math.atan2(a.alt-y,31),1.32);
}else if(player.car){
    const c=player.car;
    if(carCameraMode===2){
      const back=c.kind==="bus"||c.kind==="truck"?8.0:6.0;
      view(c.x-Math.sin(c.a)*back,3.0+streetHeight(c),c.z-Math.cos(c.a)*back,c.a,-.16,1.42);
    }else{
      const eyeHeight=c.kind==="bus"?2.02:c.kind==="truck"?1.72:c.kind==="minibus"?1.53:1.43;
      view(c.x+Math.sin(c.a)*.18,eyeHeight+streetHeight(c),c.z+Math.cos(c.a)*.18,c.a,-.025,1.39);
    }
  }else if(activeSportMatch&&activeSportMatch.kind==="football"){
    view(player.x-Math.sin(player.yaw)*9,6.2+streetHeight(player),player.z-Math.cos(player.yaw)*9,player.yaw,-.42,1.48);
  }else if(thirdPerson&&!player.plane){
    const back=aimingNow?4.65:5.15,side=Math.sin(player.yaw),forward=Math.cos(player.yaw);
    const shoulderX=Math.cos(player.yaw)*.34,shoulderZ=-Math.sin(player.yaw)*.34;
    view(player.x-side*back-shoulderX,2.85+streetHeight(player),player.z-forward*back-shoulderZ,
      player.yaw,aimingNow?-.075:-.14,1.48);
  }else{
    const elevation=player.plane?aircraft.alt+.18:player.y+streetHeight(player.car||player);
    const run=training?.station===gymStations[0];
    const bob=training?(run?clamp(training.elapsed/.36,0,1)*.34+Math.sin(training.elapsed*20)*.033:Math.sin(training.elapsed*5)*.013):Math.sin(player.walk)*.033;
    view(player.x,1.68+elevation+(player.car||player.plane?0:bob),
         player.z,player.yaw,player.pitch,aimingNow?(weapon===3?4.0:1.99):1.39);
  }
  updateDaylight(t);
  gl.uniform1f(uni.waterTime,t);
  drawStaticCity();
  const moving=movingMesh;
  moving.length=0;
  drawStreetProps(moving);
  drawTrain(moving,t);
  drawMetroScene(moving,t);
  drawFerry(moving,t);
  if(stars>=2){coastGuardBoat.x=-310+((simTime*5.2)%395);coastGuardBoat.z=-5.9;coastGuardBoat.a=Math.PI/2;groundCarMesh(moving,coastGuardBoat);}
  drawJourney(moving);
  drawHomeDecor(moving);
  drawSportsEvents(moving,t);
  drawPlayableSport(moving,t);
  if(sportsMiniGame) drawSportsMiniGame();
  if(dist(player,gym)<29) drawGymEquipment(moving,t);
  for(const item of neonVisibleCars){
    const c=item.car;if(c===player.car||!c.hp)continue;
    if(item.distance<32) carMesh(moving,c);
    else if(item.distance<54) carLodMesh(moving,c);
  }
  drawNeonWorld(moving,t);
  drawExpansion(moving);drawLife(moving);drawHeist(moving);drawBossBases(moving,t);drawCompanionMemorial(moving,t);drawTag();
  // Bahadir aracin yaninda crowd() tarafindan konumlandirilir ve NPC render gecisinde bir kez cizilir.
  if(!player.plane||(ending&&ending.time>=3)) aircraftMesh(moving,aircraft);
  if(stars>=4&&!ending) rotorMesh(moving,helicopter);
  for(const a of neonVisiblePeople) if(a.hp>0&&!(activeSportMatch&&a.sportAI&&a.sportKind===activeSportMatch.kind)&&!(activeSportMatch&&a.companion)) personMesh(moving,a,t);
  for(const c of neonVisibleCats) catMesh(moving,c,t);
  if(neonDog&&dist(neonDog,player)<65) neonLifeDogMesh(moving,neonDog,t);
  if(thirdPerson&&!player.car&&!player.plane){
    const avatar={x:player.x,y:player.y||0,z:player.z,a:player.yaw,role:"civilian",phase:0,walk:player.walk,hp:100,isPlayer:true,
      outfitColor:playerOutfitColor,hairColor:playerHairColor,hairStyle:playerHairStyle,outfitStyle:playerOutfitStyle};
    personMesh(moving,avatar,t);
  }
  if(tech) personMesh(moving,tech,t);
  if(mayorScene){
    const e=electionSquare,time=mayorScene.elapsed;
    for(let i=0;i<15;i++){
      const x=e.x+(i%5-2)*1.6,z=e.z-.6-Math.floor(i/5)*1.15;
      personMesh(moving,{x,z,a:Math.sin(i*1.7)*.2,role:"civilian",phase:i,walk:0,hp:65},t);
    }
    const walk=Math.min(time*.85,3.2),first=moving.length;
    personMesh(moving,{x:e.x-3.2+walk,z:e.z+2.02,a:walk<3.2?Math.PI/2:Math.PI,
      role:"civilian",phase:3,walk:walk<3.2?time*8:0,hp:65},t);
    for(let i=first+1;i<moving.length;i+=10) moving[i]+=.72;
    if(time>5.6) for(let i=0;i<26;i++){
      const age=(time-5.6+i*.17)%2.5;
      box(moving,e.x+Math.sin(i*19)*4.8+Math.sin(age*4)*.35,
        4.9-age*1.7,e.z+Math.cos(i*43)*4.8,.095,.037,.14,i%2?gold:go,5,age*3+i);
    }
  }
  if(cityFlags.forestSignal){
    const restoredLight=rgb(64,220,188);
    for(const bx of bridges){
      if(Math.abs(bx-player.x)>100) continue;
      for(const z of [-9,-5,0,5,9]){
        box(moving,bx,.55,z,.34,.48,.34,restoredLight,5,simTime*.2);
        box(moving,bx,.86,z,.16,.10,.16,gold,5);
      }
    }
  }
  for(const l of signals){
    if(dist(l,player)>105) continue;
    for(const sign of [-1,1]){
      const x=l.x+sign*(l.wx/2+.9),z=l.z+sign*(l.wz/2+.7);
      for(const axis of ["z","x"]){
        const state=signalState(l,axis);
        const active=state==="green"?2:state==="amber"?1:0;
        const dim=[rgb(105,24,25),rgb(112,83,22),rgb(22,94,48)];
        const bright=[rgb(255,61,49),rgb(255,190,55),rgb(53,235,121)];
        const bx=x+(axis==="x"?sign*.37:0),bz=z+(axis==="z"?sign*.37:0);
        // Matte vertical housing with three individually lit circular lenses.
        const lensX=bx+(axis==="x"?sign*.055:0),lensZ=bz+(axis==="z"?sign*.055:0);
        for(let k=0;k<3;k++){
          const color=k===active?bright[k]:dim[k];
          box(moving,lensX,3.57-k*.30,lensZ,.16,.15,.09,color,k===active?5:2);
        }
      }
    }
  }
  if(streetEvent&&dist(player,streetEvent)<155){
    const pulse=.62+.24*Math.sin(t*4.2);
    box(moving,streetEvent.x,1.45+pulse,streetEvent.z,.66,.66,.66,gold,5,t);
    plane(moving,streetEvent.x,streetEvent.z,1.45,1.45,.06,gold,5);
  }
  const q=routeGoal();
  if(q&&!player.stair&&!stairAssist&&!floorRoom(player.x,player.z)&&dist(q,player)>7){
    const elevation=q.y||0,size=elevation?.84:.48;
    box(moving,q.x,elevation+1.2+.11*Math.sin(t*4),q.z,size,size,size,gold,5,t);
    if(!elevation) plane(moving,q.x,q.z,1.2,1.2,.05,gold,5);
  }
  $("routeInfo").textContent=routeHint()+(redRun?" · Kırmızı "+redRun+"/5":"");
  for(const p of sparks){
    const size=.11+p.life*.29;
    box(moving,p.x,p.y,p.z,size,size,size,!p.smoke&&p.life>.43?gold:steel,!p.smoke&&p.life>.43?5:0);
  }
  for(const {a,b} of shots) quad(moving,[a[0],a[1]-.025,a[2]],[a[0],a[1]+.025,a[2]],
    [b[0],b[1]+.025,b[2]],[b[0],b[1]-.025,b[2]],[0,1,0],gold,5);
  if(ending&&ending.time>=3){
    for(const site of finaleSites){
      const age=ending.time-site.at;
      if(age<0||age>2.9) continue;
      const spread=1+age*4, glow=age<.80;
      for(let i=0;i<4;i++){
        const a=i*Math.PI/2;
        box(moving,site.x+Math.sin(a)*spread*.65,3+age*6+i*.82,
            site.z+Math.cos(a)*spread*.61,spread,spread*.82,spread,
            glow?i%2?gold:rgb(255,98,48):rgb(100,105,115),glow?5:0,a+age);
      }
    }
  }
  dynamic(moving);
  if(playing&&!mayorScene&&(!ending||ending.time<3)&&(!player.car||carCameraMode===1)&&!(thirdPerson&&!player.plane)){
    const v=[];
    gl.clear(gl.DEPTH_BUFFER_BIT);view(0,0,0,0,0);
    if(player.plane){
      box(v,0,-.48,.98,2.8,.22,.79,rgb(83,106,119));
      box(v,0,-.36,.69,2.0,.09,.34,steel);
      for(const x of [-.35,-.16,.14,.34]) box(v,x,-.275,.59,.075,.018,.16,go,5);
    }else if(player.car){
      const c=player.car,kind=c.kind,tall=kind==="bus"||kind==="truck";
      const dash=kind==="bus"?rgb(54,72,80):kind==="truck"?rgb(91,75,61):
        kind==="minibus"?rgb(55,79,82):kind==="sport"||kind==="supra"?rgb(34,42,48):rgb(48,55,61);
      const trim=kind==="sport"||kind==="supra"?rgb(157,62,49):rgb(91,112,119);
      const leather=rgb(35,42,47),rubber=rgb(23,28,32),screen=rgb(36,78,88);
      // Kabin altlığı, yumuşak üst konsol ve ön göğüs.
      box(v,0,-.67,.91,2.72,.18,1.04,rubber,2);
      box(v,0,-.51,.98,2.68,.25,.78,dash,2);
      box(v,0,-.365,.75,2.55,.105,.48,trim,2);
      box(v,0,-.415,.80,2.46,.055,.40,dash,2);
      // Kapı içleri, kol dayama ve ön cam direkleri.
      for(const side of [-1,1]){
        box(v,side*1.20,-.09,.52,.22,.69,.64,leather,2);
        box(v,side*1.18,.30,1.34,.105,1.42,.14,steel);
        box(v,side*1.19,-.20,.70,.20,.09,.39,trim,2);
        box(v,side*1.19,-.035,.46,.13,.12,.22,steel,2);
        box(v,side*1.30,.22,.89,.26,.16,.30,glass,3);
        box(v,side*.96,-.64,.34,.32,.09,.33,rubber);
      }
      box(v,0,.96,1.39,2.36,.13,.16,leather,2);
      box(v,0,.90,1.31,2.25,.075,.10,steel);
      box(v,0,.73,1.13,.23,.10,.15,glass,3);
      // Sürücü gösterge siperliği ve analog göstergeler.
      const wheelX=tall?-.62:-.50;
      box(v,wheelX,-.105,.47,.79,.39,.24,leather,2);
      box(v,wheelX,-.07,.335,.67,.30,.045,rubber,2);
      oval(v,wheelX-.19,-.075,.295,.135,.11,.025,steel,0);
      oval(v,wheelX+.19,-.075,.295,.135,.11,.025,steel,0);
      muscleSegment(v,[wheelX-.19,-.075,.268],[wheelX-.12,-.02,.267],.018,.018,go);
      muscleSegment(v,[wheelX+.19,-.075,.268],[wheelX+.25,-.01,.267],.018,.018,gold);
      // Direksiyon simidi: segmentlerden oluşan halka ve üç kollu merkez.
      const wheelY=-.265,wheelZ=.61,wheelR=.285;
      for(let i=0;i<16;i++){
        const a=i*Math.PI*2/16,b=(i+1)*Math.PI*2/16;
        muscleSegment(v,[wheelX+Math.cos(a)*wheelR,wheelY+Math.sin(a)*wheelR,wheelZ],
          [wheelX+Math.cos(b)*wheelR,wheelY+Math.sin(b)*wheelR,wheelZ],.045,.048,rubber);
      }
      muscleSegment(v,[wheelX,wheelY,wheelZ],[wheelX,wheelY+.23,wheelZ],.055,.055,steel);
      muscleSegment(v,[wheelX,wheelY,wheelZ],[wheelX-.21,wheelY-.12,wheelZ],.045,.045,steel);
      muscleSegment(v,[wheelX,wheelY,wheelZ],[wheelX+.21,wheelY-.12,wheelZ],.045,.045,steel);
      box(v,wheelX,wheelY,wheelZ+.012,.14,.14,.07,trim,2);
      // Orta konsol, bilgi-eğlence ekranı, havalandırma ve vites kolu.
      box(v,.48,-.16,.51,.72,.54,.20,leather,2);
      box(v,.48,-.035,.395,.57,.28,.045,screen,3);
      box(v,.48,.105,.392,.59,.045,.05,steel,2);
      for(let i=0;i<3;i++) box(v,.28+i*.20,-.255,.385,.12,.07,.05,i===0?go:i===1?gold:steel,5);
      box(v,.48,-.30,.41,.47,.045,.07,steel);
      box(v,.48,-.39,.53,.16,.18,.17,trim,2);
      muscleSegment(v,[.48,-.39,.53],[.48,-.22,.70],.045,.045,steel);
      box(v,.48,-.17,.71,.14,.09,.14,leather,2);
      // Pedallar ve ayak bölmesi.
      box(v,-.78,-.62,.66,.17,.24,.09,steel,2,-.15);
      box(v,-.53,-.62,.66,.17,.24,.09,steel,2,-.15);
      box(v,-.28,-.62,.66,.17,.24,.09,steel,2,-.15);
      // Araç sınıfına göre farklı ön konsol ve kabin ayrıntıları.
      if(tall){
        box(v,0,.48,1.27,2.36,.15,.16,leather,2);
        box(v,.70,-.13,.42,.66,.24,.18,steel);
        box(v,.70,.015,.405,.55,.075,.10,screen,3);
        for(let i=0;i<5;i++) box(v,-.82+i*.41,.52,1.43,.32,.13,.10,glass,3);
      }else{
        box(v,0,.48,1.31,1.95,.09,.13,leather,2);
        box(v,.98,-.12,.70,.14,.22,.15,steel);
        box(v,-.98,-.12,.70,.14,.22,.15,steel);
        if(kind==="sport"||kind==="supra"){
          box(v,0,.68,1.02,1.12,.09,.12,trim,2);
          box(v,.50,-.43,.83,.16,.13,.16,gold,5);
        }
      }
      for(const [person,seatX] of [[bahadir,.95],[omer,-.95]]) if(person.companionMode==="ride"){
        box(v,seatX,-.18,.90,.42,.62,.33,person.outfitColor||rgb(64,130,104),2);
        oval(v,seatX,.22,.91,.17,.18,.16,rgb(190,145,116));
        box(v,seatX-.11,-.50,.90,.14,.36,.15,steel,2);
        box(v,seatX+.11,-.50,.90,.14,.36,.15,steel,2);
      }
    }else if(training){
      workoutView(v,training);
    }else if(punch||!weapon){
      const extension=punch?Math.sin(Math.PI*punch/punchDuration)*(punchHeavy?.58:.41):0;
      const left=punch&&!punchHeavy&&punchCombo===2;
      for(const side of [-1,1]){
        const reach=(side===-1)===Boolean(left)?extension:0;
        box(v,side*(.31-reach*.31),-.30+reach*.25,.54+reach,.17,.18,.33,rgb(189,147,111),0,side*-.17);
      }
    }else{
      const back=flash?.055:0;
      const x=aimingNow?.067:.34,y=aimingNow?-.11:-.29;
      const long=weapon===3||weapon===5;
      box(v,x,y,.72-back,weapon===4?.23:.15,.15,long?.76:.49,steel,0,aimingNow?0:-.08);
      if(weapon===4) box(v,x,y-.075,.82-back,.187,.083,.36,rgb(157,103,67));
      if(weapon===5) box(v,x,y+.066,.87-back,.105,.053,.39,go,5);
      box(v,x+.09,y-.13,.58,.19,.19,.43,rgb(189,147,111),0,-.24);
      if(weapon===3) box(v,x,y+.17,.73,.10,.10,.37,steel);
      if(flash) box(v,x-.01,y+.05,long?1.13:1.01,.12,.12,.11,gold,5);
    }
    dynamic(v);
  }
  updateRoadMotor(player.car);
  $("stars").textContent="★".repeat(stars)+"☆".repeat(5-stars);
  $("stats").textContent= "Can "+Math.ceil(player.hp)+"/"+healthLimit()+" · "+player.cash+" $ · "+kit[weapon][0]+
    (weapon?" "+ammo[weapon]+"/"+stash[weapon]:"")+(player.car?carStatus(player.car):"")+
    (player.plane?" · İrtifa "+Math.round(aircraft.alt)+" · Hız "+Math.round(aircraft.speed):"");
  $("goal").textContent=(practice?"Deneme · ":"")+(stage<missions.length?(stage+1)+"/"+missions.length+"  "+missions[stage][0]:"20/20 · Görevler tamamlandı")+
    (people.some(a=>a.companion&&a.hp&&dist(a,player)<16)?" · "+people.filter(a=>a.companion&&a.hp&&dist(a,player)<16).map(a=>a.name).join(" & ")+" yanında":"")+
    (stage===3?"  "+gate+"/4 · "+(rally>0?Math.ceil(rally)+" sn":"Süresiz"):"")+finaleStatus()+
    (reload?" · Dolduruluyor":"")+(punchCombo>1&&punch?" · Kombo ×"+punchCombo:"")+(mayor?" · Belediye başkanı":"")+
    (streetEvent?" · Sokak olayı: "+streetEvent.title:"");
  const currentRoom=floorRoom(player.x,player.z);
  const nearbyVenue=!player.car&&!player.plane?venues.find(v=>dist(player,v)<6):null;
  const specialHint=player.car&&dist(player,gasStationSpot)<9?"Yakıt pompası · J ile doldur":
    !player.car&&dist(player,convoyMeet)<7?"Zırhlı nakil buluşma noktası · J ile görev":
    !player.car&&cars.some(c=>c.watercraft&&dist(c,player)<4)?"Tekne veya jet-ski · E ile bin":
    !player.car&&!player.plane&&dist(player,marinaSpot)<11?"Balıkçılık iskelesi · J ile olta at":
    player.car?.watercraft&&ferryDocks.some(dock=>dist(player,dock)<7)?"İskelede yakıt ikmali · J":"";
  const metroHint=!metroLevel&&dist(player,metroEntrance)<9?"Neon Metro · J ile asansöre bin":
    metroLevel&&dist(player,metroUnderground.exit)<9?"Metro asansörü · J ile şehir seviyesine çık":"";
  const serviceHint=metroHint||specialHint||zoneHint()||elevatedHint()||(nearbyVenue?nearbyVenue.label+" · J ile etkileşim":"")||
    (dist(player,caveSpot)<9?"Gizemli Mağara · J ile keşfet":"");
  const open=buildingFloors.find(room=>Math.hypot(player.x-room.x,player.z-room.door)<5.5);
  const ownedInterior=homeProperties.find(p=>p.room===currentRoom);
  const interiorHint=currentRoom?(ownedInterior?ownedInterior.label:currentRoom.label||"Bina")+" · Kat "+(Math.round((player.floorY||0)/currentRoom.floorHeight)+1)+"/"+currentRoom.levels+" · J iç mekân"+(currentRoom.levels>1?" · G kat çık / Shift+G kat in":""):"";
  const station=nearbyStation();
  const gymHint=station?station.name+" · Seviye "+fitness+"/5"+(fitness<5?" · J antrenman":""):
    !player.car&&!player.plane&&dist(player,gym)<7?"Kuzey Spor Merkezi · Açık kapıdan gir":"";
  const worker=!player.car&&!player.plane&&people.find(a=>a.job&&a.hp&&dist(a,player)<2.25);
  const activityLabel={run:"Koşu antrenmanı",lift:"Ağırlık çalışıyor",bag:"Boks antrenmanı",treatment:"Tedavi görüyor",
    waiting:"Bekliyor",desk:"Mesai başında",exam:"Muayene ediyor",inspect:"Kontrol ediyor"};
  const workerHint=worker?worker.job+(activityLabel[worker.activity]?" · "+activityLabel[worker.activity]:""):"";
  $("hint").textContent=mayorScene?"Enter · Töreni geç":ending||training?"":player.companion?"":gymHint?gymHint+(workerHint?" · "+workerHint:""):player.plane?(stage===19&&autoEscape?"Otomatik uçuş · P manuel kontrol":"W gaz · S fren · A/D yön · Boşluk yüksel · Ctrl alçal · T piste dön"):
    dist(player,aircraft)<5?"E · Uçağa bin":streetEvent&&dist(player,streetEvent)<8?"J · "+streetEvent.title:serviceHint?serviceHint+(workerHint?" · "+workerHint:""):currentRoom?interiorHint:open?"Giriş · Işıklı kapıdan yürüyerek geç":dist(player,park)<8?"Şehir Parkı":workerHint;
  if(neonWorldEvent)$("hint").textContent+=" · Şehir olayı: "+neonWorldEvent.title+" · "+neonWorldEvent.label+" · "+Math.round(dist(player,neonWorldEvent))+" m";
  mini(q);
}

let missionStart={x:home.x,z:home.z,yaw:player.yaw};

function parkPlaneAtStart(message){
  if(ending) return;
  if(player.car) player.car.speed=0;
  setStreet(player,undefined);
  Object.assign(aircraft,{x:runway.x,z:28,a:0,alt:0,speed:0});
  Object.assign(player,{x:aircraft.x,z:aircraft.z,plane:aircraft,car:null,
                        yaw:0,pitch:0,y:0,vy:0});
  if(stage===19){airGate=0;autoTaxi=false;}
  if(message) say(message);
}

function returnOnFoot(point){
  player.vx=player.vz=0;
  metroLevel=false;metroLiftRide=null;
  player.floorY=0;player.stair=null;stairAssist=null;setStreet(player,undefined);
  const choices=[[0,0],[2.2,0],[-2.2,0],[0,2.2],[0,-2.2],[0,-4]];
  for(const [dx,dz] of choices){
    const x=point.x+dx,z=point.z+dz;
    if(clear(x,z)&&!cars.some(car=>car.hp&&Math.hypot(car.x-x,car.z-z)<1.7)){
      player.x=x;
      player.z=z;
      return;
    }
  }
  player.x=home.x;
  player.z=home.z;
}

function resetRally(){
  const slots=[[27,18],[25,20],[29,20],[27,15]];
  for(const [x,z] of slots){
    if(!clear(x,z,1.65)||cars.some(c=>c.hp&&Math.hypot(c.x-x,c.z-z)<4.2)) continue;
    const car=vehicle(x,z,0,2);
    cars.push(car);
    Object.assign(player,{x,z,car,yaw:0});
    return;
  }
  returnOnFoot({x:27,z:27});
}

function restartMission(){
  doorTransfer=null;
  if(ending||stage>=missions.length) return;
  if(player.car) player.car.speed=0;

  Object.assign(player,{car:null,plane:null,y:0,vy:0,pitch:0,
                        yaw:missionStart.yaw,hp:healthLimit()});
  stars=0;quiet=0;hurt=0;reload=0;cooldown=0;
  for(const a of people) if(a.role==="police") a.hit=false;
  keys.clear();
  aiming=false;
  returnOnFoot(missionStart);

  if(stage===2||stage===3){
    gate=0;
    rally=90;
    resetRally();
  }
  if(stage===4){
    for(let i=people.length-1;i>=0;i--){
      if(drones.includes(people[i])) people.splice(i,1);
    }
    drones=[];
    returnOnFoot({x:27,z:35});
  }
  if(stage===6||stage===13){
    const pickup=missions[stage-1][1];
    tech=npc(pickup.x,pickup.z,"tech");
    returnOnFoot({x:pickup.x,z:pickup.z+2.8});
  }
  if(stage===14){
    const room=missionDepots[1];
    const guards=people.filter(a=>a.room===room);
    guards.forEach((a,i)=>{
      a.x=room.x+(i%2?1.8:-1.8);
      a.z=room.z+2.1;
      a.hp=65;
      a.hit=false;
      a.wait=.35;
    });
    returnOnFoot({x:room.x,z:room.door-3.4});
  }
  if(stage===18){
    clearTowerGuards();
    returnOnFoot({x:skyTower.x,z:skyTower.door-2.2});
  }
  if(stage===19){
    returnOnFoot(finalCheckpoint===2?{x:143,z:28}:{x:54,z:61});
    escapePhase=finalCheckpoint;airGate=0;autoEscape=true;autoTaxi=false;
    Object.assign(aircraft,{x:runway.x,z:28,a:0,alt:0,speed:0});
    if(finalCheckpoint===0){getEscapeCar();stars=2;reinforce=3;}
    else stars=0;
  }

  say("Görev yeniden başladı  ·  "+missions[stage][0]);
}

$("restart").onclick=()=>{
  restartMission();
  $("start").click();
};

function pause(){
  if((ending&&!ending.done)||mayorScene) return;
  if(training) stopTraining();
  if(typeof ex==="object"&&ex.noise)ex.noise.gain.value=0;
  document.querySelectorAll(".tag").forEach(t=>t.hidden=true);
  playing=false;aiming=false;keys.clear();$("missionToggle").hidden=true;$("menu").hidden=false;$("start").textContent="Devam et";
  $("restart").hidden=stage>=missions.length;
  saveProgress(true);
  if(document.pointerLockElement===canvas) document.exitPointerLock();
}
$("start").onclick=()=>{
  const Audio=window.AudioContext||window.webkitAudioContext;
  if(Audio&&!audio) audio=new Audio();
  if(audio) audio.resume().catch(()=>{});
  if(ending?.done){
    ending=null;
    $("subtitle").style.display="none";
    setStreet(player,undefined);
    metroLevel=false;metroLiftRide=null;
    Object.assign(player,{x:home.x,z:home.z,y:0,vy:0,plane:null,car:null,yaw:0,pitch:0,floorY:0,stair:null});
    Object.assign(aircraft,{x:runway.x,z:28,a:0,alt:0,speed:0});
    stars=0;
  }
  restoreProgress();
  playing=true;$("missionToggle").hidden=false;$("menu").hidden=true;
  if(canvas.requestPointerLock){
    try{const request=canvas.requestPointerLock();if(request) request.catch(()=>say("Bakış için ok tuşlarını kullan"));}
    catch{say("Bakış için ok tuşlarını kullan");}
  }
};
document.addEventListener("pointerlockchange",()=>{if(playing&&!ending&&!document.pointerLockElement) pause();});
document.addEventListener("mousemove",e=>{
  if(playing&&!ending&&!mayorScene&&!training&&document.pointerLockElement===canvas){
    const sensitivity=aiming?(weapon===3?.00087:.00138):.0022;
    player.yaw+=e.movementX*sensitivity;player.pitch=clamp(player.pitch-e.movementY*sensitivity,-1.2,1.2);
  }
});
canvas.addEventListener("contextmenu",e=>e.preventDefault());
canvas.addEventListener("mousedown",e=>{
  if(!playing||ending||mayorScene||training) return;
  if(e.button===0) keys.add("Fire");
  if(e.button===2&&!player.car&&!player.plane) aiming=true;
});
window.addEventListener("mouseup",e=>{
  if(e.button===0) keys.delete("Fire");
  if(e.button===2) aiming=false;
});
window.addEventListener("blur",()=>{if(playing) pause();});
var ex={block:null,units:[],ragers:[],boltAt:0,stepAt:0,priceAt:0,driftAt:0};
var wash={x:gasStationSpot.x,z:gasStationSpot.z+9};
var grid=[{n:"Kuzey",x:-135,z:108,area:p=>p.z>40},{n:"Güney",x:-135,z:-189,area:p=>p.z<-100},{n:"Batı",x:-306,z:-27,area:p=>p.x<-180}];
var stocks=[["BOGAZ",40],["NEON",75],["LIMAN",120]];
var stealthTag=document.body.appendChild(document.createElement("div"));
stealthTag.textContent="Gizlilik açık · Z: arkadan etkisizleştir";stealthTag.style.cssText="position:fixed;left:14px;bottom:90px;padding:6px 10px;background:#17242cf2;color:#8fe;border-radius:6px";stealthTag.hidden=true;
function freeSpot(p){
  for(let r=0;r<=30;r+=3)for(let k=0;k<8;k++){const q={x:p.x+r*Math.sin(k*.785),z:p.z+r*Math.cos(k*.785)};if(clear(q.x,q.z,2)&&!roadAt(q))return q;}
  return {x:p.x,z:p.z};
}
function removeFrom(list,o){const i=list.indexOf(o);if(i>=0)list.splice(i,1);}
function clearBlock(){if(ex.block)for(const c of ex.block.cars)if(c!==player.car)removeFrom(cars,c);ex.block=null;}
function dispatch(from,target,fire){
  if(ex.units.length>1)return;
  const path=[...(roadRoute(from,target)||[]),{x:target.x,z:target.z}];
  ex.units.push({x:from.x,z:from.z,a:0,path,i:0,fire,target,stay:6});
  say(fire?"İtfaiye yola çıktı":"Ambulans yola çıktı");
}
function expand(dt){
  if(!ex.ready){ex.ready=true;for(const g of grid)Object.assign(g,freeSpot(g));}
  const w=weatherAt(simTime),car=player.car;
  stealthTag.hidden=!coverActive||!!car;
  if(stars<3)clearBlock();
  else if(car&&!car.watercraft&&(!ex.block||dist(ex.block,player)>90)){
    const sn=Math.sin(car.a),cs=Math.cos(car.a),p={x:car.x+sn*42,z:car.z+cs*42};
    if(roadAt(p)&&clear(p.x,p.z,1.65)){
      clearBlock();const list=[];
      for(const side of [-2.4,2.4]){const q={x:p.x+cs*side,z:p.z-sn*side};if(clear(q.x,q.z,1.2)){const v=cruiser(q);v.a=car.a+Math.PI/2;v.driver=null;list.push(v);}}
      ex.block={x:p.x,z:p.z,a:car.a,sx:p.x-sn*6,sz:p.z-cs*6,cars:list};say("İleride polis barikatı ve çivili tuzak!");
    }
  }
  if(car){
    if(ex.block&&!car.spiked&&Math.hypot(car.x-ex.block.sx,car.z-ex.block.sz)<2.8){car.spiked=true;say("Lastikler patladı! Yıkama tünelinde onar");}
    if(car.spiked&&Math.abs(car.speed)>8)car.speed=Math.sign(car.speed)*8;
    if(w.rain&&!car.paint&&!(car.washed>simTime)&&Array.isArray(car.color)){car.paint=car.color;car.color=car.color.map(v=>v*.7);}
    if(dist(car,wash)<3&&(car.paint||car.spiked)){if(car.paint){car.color=car.paint;car.paint=null;}car.spiked=false;car.washed=simTime+60;say("Araç yıkandı, lastikler onarıldı");}
    if(keys.has("Space")&&Math.abs(car.speed)>6&&simTime>ex.driftAt){ex.driftAt=simTime+.12;sound(950,640,.12,.025);}
  }else if(!player.plane){
    if(!ex.last)ex.last={x:player.x,z:player.z};
    if(Math.hypot(player.x-ex.last.x,player.z-ex.last.z)>1.1){sound(roadAt(player)?150:100,50,.06,.03);ex.last={x:player.x,z:player.z};}
  }
  for(const c of cars){
    if(c.bump>.55&&c!==car&&c.hp&&!c.patrol&&!(c.rageAt>simTime)&&dist(c,player)<40){
      c.rageAt=simTime+20;sound(420,400,.4,.07);
      if(Math.random()<.5&&c.route&&ex.ragers.length<3){
        const a=npc(c.x+Math.cos(c.a)*2.3,c.z-Math.sin(c.a)*2.3,"civilian",Math.random()*9);
        a.stationary=true;a.until=simTime+10;a.ride=c;a.route0=c.route;c.route=null;c.speed=0;people.push(a);ex.ragers.push(a);say("Öfkeli sürücü indi: Önüne baksana!");
      }else{c.speed*=1.5;say("Korna! Sürücü kaçıyor");}
    }
    if(!c.hp&&!c.reported&&dist(c,player)<90){c.reported=true;dispatch({x:0,z:135},c,true);}
  }
  for(const a of people)if(!a.hp&&!a.reported&&a.role==="civilian"&&!a.companion&&dist(a,player)<90){a.reported=true;dispatch({x:-27,z:54},a,false);}
  for(const a of ex.ragers)if(simTime>a.until){a.ride.route=a.route0;removeFrom(people,a);removeFrom(ex.ragers,a);break;}
  for(const u of ex.units){
    const p=u.path[u.i];
    if(p){const dx=p.x-u.x,dz=p.z-u.z,d=Math.hypot(dx,dz),step=18*dt;if(d<=step){u.x=p.x;u.z=p.z;u.i++;}else{u.x+=dx/d*step;u.z+=dz/d*step;u.a=Math.atan2(dx,dz);}}
    else if((u.stay-=dt)<=0){u.done=true;if(!u.fire){u.target.hp=40;u.target.hit=false;}else if(u.target!==player.car&&!u.target.registered)removeFrom(cars,u.target);}
  }
  ex.units=ex.units.filter(u=>!u.done);
  if(audio&&audio.state==="running"){
    if(!ex.noise){
      const buf=audio.createBuffer(1,audio.sampleRate*2,audio.sampleRate),d=buf.getChannelData(0);
      for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;
      const src=audio.createBufferSource(),f=audio.createBiquadFilter(),g=audio.createGain();
      src.buffer=buf;src.loop=true;f.type="lowpass";f.frequency.value=900;g.gain.value=0;
      src.connect(f).connect(g).connect(audio.destination);src.start();ex.noise=g;
    }
    const indoors=Boolean(metroLevel||floorRoom(player.x,player.z));
    ex.noise.gain.value=muted?0:w.rain*.014*(indoors?.12:1);
  }
  if(w.name==="Fırtınalı"&&simTime>ex.boltAt){ex.boltAt=simTime+8+Math.random()*12;sound(90,28,1.4,.16);}
  if(simTime>ex.priceAt){ex.priceAt=simTime+8;for(const t of stocks)t[1]=Math.max(5,Math.round(t[1]*(.92+Math.random()*.165)));}
}
function trade(i,n){
  const key="share"+i,have=cityFlags[key]||0,price=stocks[i][1];
  if(n>0&&player.cash<price){say("Yetersiz bakiye");return;}
  if(n<0&&!have)return;
  player.cash-=n*price;cityFlags[key]=have+n;saveProgress(true);phonePanel();
}
function takedown(){
  if(player.car)return;
  const a=people.find(a=>a.hp&&["police","hostile","guard"].includes(a.role)&&dist(a,player)<2&&Math.cos(a.a-Math.atan2(player.x-a.x,player.z-a.z))<0);
  if(!a){say("Düşmana arkadan yaklaş");return;}
  a.hp=0;a.hit=true;say("Sessizce etkisiz hale getirildi");
}
function drawExpansion(m){
  const dark=lightCycle(simTime).darkness>.4,white=rgb(255,245,200),red=rgb(255,30,30),teal=rgb(...neonColors[cityFlags.neon||0]),grey=rgb(120,130,140);
  for(const item of neonVisibleCars){
    const c=item.car;if(!c.hp||c.watercraft||item.distance>56)continue;
    const sn=Math.sin(c.a),cs=Math.cos(c.a),y=streetHeight(c);
    const at=(f,side,h,wd,ht,dp,col)=>box(m,c.x+sn*f+cs*side,y+h,c.z+cs*f-sn*side,wd,ht,dp,col,5,c.a);
    if(dark){
      for(const side of [-.6,.6])at(2.2,side,.75,.3,.2,.1,white);
      for(let i=1;i<4;i++)at(2.2+i*1.7,0,.06,.6*i,.02,.35,white);
      if(c===player.car||dist(c,player)<26) headlightBeam(m,c,y+.025);
    }
    if(c===player.car&&(keys.has("KeyS")||keys.has("Space")))for(const side of [-.65,.65])at(-2.2,side,.8,.35,.22,.1,red);
  }
  for(const side of [-2.6,2.6]){box(m,wash.x+side,1.6,wash.z,.4,3.2,5,grey);box(m,wash.x+side*.8,1.3,wash.z,.5,2.2,.8,teal);}
  box(m,wash.x,3.3,wash.z,5.6,.35,5,teal,dark?5:0);
  if(ex.block){const b=ex.block;box(m,b.sx,.1,b.sz,7,.12,.5,grey,0,b.a);box(m,b.sx,.22,b.sz,7,.08,.12,red,5,b.a);}
  for(const g of grid){
    const on=cityFlags["grid"+g.n];
    box(m,g.x,1,g.z,2.6,2,1.8,grey);box(m,g.x,2.4,g.z,.5,.8,.5,on?teal:red,5);
    if(on&&dark&&g.area(player))for(const x of xs)for(const z of zs)if(Math.hypot(x-player.x,z-player.z)<60){box(m,x+5,2.2,z+5,.22,4.4,.22,grey);box(m,x+5,4.5,z+5,.9,.3,.9,teal,5);}
  }
  for(const u of ex.units){
    box(m,u.x,1.2,u.z,2.2,1.8,4.6,u.fire?red:rgb(240,245,250),0,u.a);
    box(m,u.x,2.25,u.z,1.4,.3,.5,Math.sin(simTime*12)>0?red:rgb(60,100,255),5,u.a);
  }
}
var lf={tram:{x:-225,z:56.5},ride:false,jobs:null,goals:0,pay:0,talk:20,trees:neonBakedTreePositions};
var cafeSpot={x:cafeVenue.x,z:cafeVenue.front-2.2},decor=[["rug","Halı",150],["lamp","Lamba",100],["fish","Akvaryum",250]],hoods=["Kuzey","Güney","Batı","Merkez"];
var neonColors=[[60,240,225],[255,80,190],[255,190,60]];
function repTotal(){return hoods.reduce((n,d)=>n+(cityFlags["rep"+d]||0),0);}
function earn(n){const d=player.z>40?"Kuzey":player.z<-100?"Güney":player.x<-180?"Batı":"Merkez";cityFlags["rep"+d]=(cityFlags["rep"+d]||0)+n;player.cash+=n*5;saveProgress(true);say(d+" itibarı +"+n+" · +"+n*5+" $");}
function life(dt){
  const match=activeSportMatch,goals=match?match.score:0;
  if(lf.jobs!==null&&jobsCompleted>lf.jobs)earn(10);
  if(goals>lf.goals)earn(5);
  lf.jobs=jobsCompleted;lf.goals=goals;
  if(cityFlags.shop&&(lf.pay+=dt)>=60){lf.pay=0;player.cash+=50;say("Kafen kazandırdı · +50 $");}
  const u=(simTime*9)%558;lf.tram.x=u<279?-225+u:54-(u-279);
  if(lf.ride){if(player.car||dist(player,lf.tram)>20)lf.ride=false;else{player.x=lf.tram.x;player.z=lf.tram.z;}}
  for(const c of [bahadir,omer,ramazan]){
    if(!people.includes(c))people.push(c);
    if(!c.hp){c.downAt??=simTime;if(simTime-c.downAt>6){c.hp=65;c.hit=false;c.downAt=undefined;say(c.name+" ayağa kalktı");}}
    if(!player.car&&!player.plane&&!lf.ride&&!metroLevel&&c.companionMode!=="wait"&&dist(c,player)>28){
      const x=player.x-Math.sin(player.yaw)*2.5+(c.companionSlot-1)*1.2,z=player.z-Math.cos(player.yaw)*2.5;
      const ok=clear(x,z);c.x=ok?x:player.x;c.z=ok?z:player.z;setStreet(c,undefined);
    }
  }
  if(simTime>lf.talk){
    lf.talk=simTime+45;const near=[bahadir,omer,ramazan].filter(a=>a.hp&&dist(a,player)<8),w=weatherAt(simTime);
    if(near.length&&!match)say(near[Math.floor(Math.random()*near.length)].name+": "+(w.rain?"Yağmur bastırdı, Kafe Sokağı'nda çay içelim.":w.fog?"Sis çok yoğun, Boğaz görünmüyor.":w.snow?"Kar yağıyor, salep zamanı!":"Hava güzel, bir maç yapalım mı?"));
  }
  if(match&&!match.mates){
    match.mates=true;const own=match.actors.filter(a=>a.sportTeam===0||a.team===0);
    (own.length?own:match.actors).slice(0,3).forEach((a,i)=>{const f=[bahadir,omer,ramazan][i];a.name=f.name;a.outfitColor=f.outfitColor;a.hairColor=f.hairColor;});
  }
}
function lifeInteract(){
  if(player.car||player.plane||activeSportMatch)return false;
  if(lf.ride){lf.ride=false;if(clear(player.x,player.z+3))player.z+=3;say("Tramvaydan indin");return true;}
  if(dist(player,lf.tram)<6){lf.ride=true;say("Tramvaya bindin · inmek için J");return true;}
  return false;
}
function pay(n){if(player.cash<n){say("Yetersiz bakiye");return false;}player.cash-=n;return true;}
function lifeHtml(){
  return "<p><b>İtibar:</b> "+hoods.map(d=>d+" "+(cityFlags["rep"+d]||0)).join(" · ")+"</p><p><button id='shop'>"+(cityFlags.shop?"Kafen açık ✓":"Kafe Sokağı'nda işletme aç · 800 $ · 30 itibar")+"</button> <button id='neon'>Neon rengini değiştir · 50 $</button></p><p><b>Evim:</b> "+
  decor.map(d=>"<button id='d_"+d[0]+"'>"+d[1]+(cityFlags[d[0]]?" ✓":" · "+d[2]+" $")+"</button>").join(" ")+"</p><p><button id='callR'>Ramazan'ı çağır</button> <button id='ramWait'>Ramazan: "+(ramazan.companionMode==="wait"?"takip et":"burada bekle")+"</button></p>";
}
function lifeWire(){
  const done=()=>{saveProgress(true);phonePanel();};
  $("shop").onclick=()=>{if(cityFlags.shop)return;if(dist(player,cafeSpot)>25){say("Önce Kafe Sokağı'na git");return;}if(repTotal()<30){say("En az 30 itibar gerekli");return;}if(pay(800)){cityFlags.shop=true;done();}};
  $("neon").onclick=()=>{if(pay(50)){cityFlags.neon=((cityFlags.neon||0)+1)%3;done();}};
  for(const [k,,price] of decor)$("d_"+k).onclick=()=>{if(!cityFlags[k]&&pay(price)){cityFlags[k]=true;done();}};
  $("callR").onclick=()=>{ramazan.x=player.x-1.3;ramazan.z=player.z-1.3;setStreet(ramazan,undefined);ramazan.companionMode="follow";closePanel();say("Ramazan yanında");};
  $("ramWait").onclick=()=>{const w=ramazan.companionMode==="wait";ramazan.companionMode=w?"follow":"wait";ramazan.waitPoint=w?null:{x:ramazan.x,z:ramazan.z};phonePanel();};
}

function ramadanMealPoints(){
  return [-1,0,1].map(side=>({x:mosque.x+side*4.4,z:mosque.z+10.5}));
}
function ramadanMealNearby(){
  return ramadanMealPoints().findIndex(point=>dist(player,point)<3.8);
}
function ramadanDeliveryCount(){
  return [0,1,2].filter(i=>cityFlags["ramadanTable"+i]===true).length;
}
function ramazanPanel(){
  const started=cityFlags.ramadanMissionStarted===true;
  const complete=cityFlags.ramadanMissionComplete===true;
  const delivered=ramadanDeliveryCount();
  const missionText=complete
    ? "<p><b>İftar hazırlığı tamamlandı!</b> Mahalle sakinleri teşekkür ediyor.</p>"
    : started
      ? "<p>İftar paketlerini cami avlusundaki üç masaya bırak. İlerleme: <b>"+delivered+" / 3</b>.</p>"
      : "<p>Ramazan, iftar hazırlığı için mahalle sakinlerinden yardım istiyor. Üç iftar paketini hazırlamak için 120 $ gerekiyor.</p><button id='ramadanStart'>İftar görevine başla · 120 $</button>";
  panel("Ramazan · Mahalle Sohbeti",
    "<p><b>Ramazan:</b> Hoş geldin! Neon City'de iftar hazırlıkları başladı. Birlikte mahalleye yardım edelim mi?</p>"+
    missionText+
    "<p><button id='ramazanTalk'>Sohbet et</button> <button id='ramazanFollow'>"+(ramazan.companionMode==="wait"?"Benimle gel":"Burada bekle")+"</button></p>",playing);
  const start=$("ramadanStart");
  if(start) start.onclick=()=>{
    if(cityFlags.ramadanMissionStarted||cityFlags.ramadanMissionComplete)return;
    if(player.cash<120){say("İftar paketleri için 120 $ gerekiyor");return;}
    player.cash-=120;cityFlags.ramadanMissionStarted=true;
    for(let i=0;i<3;i++)cityFlags["ramadanTable"+i]=false;
    saveProgress(true);closePanel();say("İftar paketlerini aldın · Cami avlusundaki üç masaya götür");
  };
  $("ramazanTalk").onclick=()=>{closePanel();say("Ramazan: Paylaşmak ve komşulara yardım etmek şehri güzelleştirir. İftar soframız herkese açık!");};
  $("ramazanFollow").onclick=()=>{
    const waiting=ramazan.companionMode==="wait";
    ramazan.companionMode=waiting?"follow":"wait";
    ramazan.waitPoint=waiting?null:{x:ramazan.x,z:ramazan.z};
    saveProgress(true);closePanel();say(waiting?"Ramazan sana eşlik ediyor":"Ramazan burada bekleyecek");
  };
}
function ramadanMealInteract(){
  if(!cityFlags.ramadanMissionStarted||cityFlags.ramadanMissionComplete)return false;
  const index=ramadanMealNearby();
  if(index<0)return false;
  const key="ramadanTable"+index;
  if(cityFlags[key]){say("Bu masaya iftar paketi zaten bırakıldı");return true;}
  cityFlags[key]=true;
  const delivered=ramadanDeliveryCount();
  if(delivered>=3){
    cityFlags.ramadanMissionStarted=false;cityFlags.ramadanMissionComplete=true;
    player.cash+=400;
    const hood=player.z>40?"Kuzey":player.z<-100?"Güney":player.x<-180?"Batı":"Merkez";
    cityFlags["rep"+hood]=(cityFlags["rep"+hood]||0)+20;
    saveProgress(true);say("İftar yardımı tamamlandı · +400 $ · +20 mahalle itibarı");
  }else{
    saveProgress(true);say("İftar paketi bırakıldı · "+delivered+" / 3");
  }
  return true;
}
function drawLife(m){
  const night=lightCycle(simTime).darkness,wood=rgb(110,75,50),leaf=rgb(58,120,70),iron=rgb(60,66,74),white=rgb(245,245,235),red=rgb(190,50,55),gold=rgb(240,190,60);
  // Trees are baked into the static city buffer; do not rebuild them in the frame loop.
  const t=lf.tram;
  box(m,t.x,1.5,t.z,8,2.2,2.3,red);box(m,t.x,1.85,t.z,7.4,.8,2.36,rgb(170,220,240),night>.4?5:0);box(m,t.x,2.75,t.z,8.2,.2,2.4,white);box(m,t.x,3.4,t.z,.15,1.1,.15,iron);
  if(cityFlags.shop){const c=cafeSpot;box(m,c.x,.6,c.z,3,1.1,1,wood);for(const d of [-1.4,1.4])box(m,c.x+d,1.5,c.z,.12,3,.12,iron);box(m,c.x,3,c.z,3.4,.3,1.8,rgb(...neonColors[cityFlags.neon||0]),5);}
  if(lf.room===undefined)lf.room=interiors.find(r=>Math.hypot(r.x-home.x,r.z-home.z)<14)||null;
  const h=lf.room||{x:home.x+2.5,z:home.z};
  if(cityFlags.rug)box(m,h.x,.09,h.z,2.6,.03,1.8,red);
  if(cityFlags.lamp){box(m,h.x+1.7,.8,h.z,.1,1.6,.1,iron);box(m,h.x+1.7,1.7,h.z,.5,.35,.5,gold,5);}
  if(cityFlags.fish){box(m,h.x-1.7,.4,h.z,1,.8,.6,wood);box(m,h.x-1.7,1.05,h.z,1,.5,.55,rgb(70,170,220),5);}
  for(let i=0;i<Math.min(8,Math.floor(repTotal()/20));i++)box(m,h.x-1+i*.3,1.3,h.z-1.6,.16,.3,.16,gold,5);
}
var helpTarget=null,cam=null;
function makeTag(css){const d=document.body.appendChild(document.createElement("div"));d.style.cssText="position:fixed;z-index:1;font:bold 13px system-ui;color:#fff;border-radius:6px;padding:3px 9px;"+css;d.hidden=true;return d;}
var tags=[["RAMAZAN","#b2322c"],["BAHADIR","#1f6f9f"],["ÖMER","#2f7d4f"],["YAMAN","#245b83"]].map(([n,col])=>{const d=makeTag("transform:translate(-50%,-100%);pointer-events:none;background:"+col);d.textContent=n;d.className="tag";return d;});
var hintTag=makeTag("left:50%;bottom:96px;transform:translateX(-50%);background:#17242cee"),phoneChip=makeTag("right:14px;bottom:96px;background:#17242cee;cursor:pointer");
hintTag.className=phoneChip.className="tag";phoneChip.onclick=()=>{if(playing)phonePanel();};
function phoneKey(){return cityFlags.phoneKey||"Key"+"I";}
function keyName(){return phoneKey().replace(/^Key|^Digit/,"");}
function drawTag(){
  phoneChip.hidden=!playing;phoneChip.textContent="📱 Telefon: "+keyName();
  const onFoot=!player.car&&!player.plane&&!activeSportMatch;
  const mealIndex=onFoot?ramadanMealNearby():-1;
  const hint=!onFoot?"":dist(player,vault)<3?"J: Kasayı aç":lf.ride?"J: Tramvaydan in":dist(player,lf.tram)<6?"J: Tramvaya bin":
    cityFlags.ramadanMissionStarted&&mealIndex>=0?"J: İftar paketini bırak":dist(player,ramazan)<4.8?"J: Ramazan'la konuş":
    dist(player,yaman)<4.8?"J: Yaman'la konuş":
    grid.some(g=>!cityFlags["grid"+g.n]&&dist(player,g)<5)?"J: Trafoyu onar":"";
  hintTag.textContent=hint;hintTag.hidden=!hint||!playing;
  [ramazan,bahadir,omer,yaman].forEach((who,i)=>{
    const tag=tags[i];tag.hidden=true;
    if(!cam||!playing||activeSportMatch||dist(who,player)>45)return;
    const s=Math.sin(cam.yaw),c=Math.cos(cam.yaw),u=Math.sin(cam.pitch),v=Math.cos(cam.pitch);
    const dx=who.x-cam.x,dy=streetHeight(who)+2.3+i*.12-cam.y,dz=who.z-cam.z,zc=dx*s*v+dy*u+dz*c*v;
    if(zc<1)return;
    const r=gl.canvas.getBoundingClientRect(),sx=(dx*c-dz*s)*cam.zoom*r.height/r.width/zc,sy=(-dx*s*u+dy*v-dz*c*u)*cam.zoom/zc;
    if(Math.abs(sx)>1||Math.abs(sy)>1)return;
    tag.hidden=false;tag.style.left=r.left+(sx+1)/2*r.width+"px";tag.style.top=r.top+(1-sy)/2*r.height+"px";
  });
}
function helperAttack(a,dt){
  const t=helpTarget&&helpTarget.a;
  if(!t||!t.hp||helpTarget.until<simTime||a.companionMode==="wait"||player.car||dist(t,player)>30)return false;
  if(dist(a,t)>(t.car?3:1.7))steer(a,t,5,dt);
  else{a.a=Math.atan2(t.x-a.x,t.z-a.z);a.walk=0;if(simTime>(a.nextHit||0)){a.nextHit=simTime+.8;if(t.car)damageCar(t,4);else{t.hp=Math.max(0,t.hp-12);t.hit=true;t.wait=.3;}sound(130,60,.07,.05);}}
  return true;
}
// ---- Banka soygunu + polis kaçışı ----
var heist={loot:0,unseen:0,caught:0,cool:0,cars:[]},vault={x:bankSpot.x,z:bankSpot.z+6.6},lasers=[bankSpot.z-.5,bankSpot.z+2.8];
var heistTag=document.body.appendChild(document.createElement("div"));
heistTag.style.cssText="position:fixed;left:50%;transform:translateX(-50%);top:120px;z-index:2;padding:8px 14px;background:#451a1ef2;color:#fff;border-radius:8px;pointer-events:none";heistTag.hidden=true;
function laserOn(i){return (Math.floor(simTime/2)+i)%2===0;}
function raiseAlarm(){
  stars=Math.max(stars,3);quiet=0;say("ALARM! Polis yolda");sound(880,440,.7,.12);
  if(heist.cars.length)return;
  const near=(list,v)=>[...list].sort((a,b)=>Math.abs(a-v)-Math.abs(b-v));
  const x=near(xs,bankSpot.x),z=near(zs,bankSpot.z);
  for(const p of [{x:x[2],z:z[0]},{x:x[0],z:z[2]},{x:x[3],z:z[1]}])if(clear(p.x,p.z,1.65))heist.cars.push(cruiser(p));
}
function endHeist(msg){
  for(const c of heist.cars)if(c!==player.car){const i=cars.indexOf(c);if(i>=0)cars.splice(i,1);}
  heist.cars=[];heist.loot=0;heist.unseen=heist.caught=0;
  heist.cool=simTime+90;
  heistTag.hidden=true;say(msg);
}
function vaultGame(){
  if(heist.loot||simTime<heist.cool){say("Kasa boş, daha sonra gel");return;}
  panel("Banka Kasası","<p>İbre <b>35–65</b> arasındayken kadranı çevir. 3 doğru hamle kasayı açar, hata alarmı çalar.</p><progress id='vaultBar' max='100' value='0' style='width:100%;height:24px'></progress><p id='vaultInfo'>0 / 3</p><button id='vaultTurn'>Kadranı çevir</button>",true);
  const bar=$("vaultBar");let v=0,dir=1,ok=0;
  const timer=setInterval(()=>{if(!bar.isConnected||!bar.offsetParent){clearInterval(timer);return;}v+=dir*3;if(v>=100||v<=0)dir=-dir;bar.value=v;},30);
  $("vaultTurn").onclick=()=>{
    if(v<35||v>65){clearInterval(timer);closePanel();raiseAlarm();return;}
    $("vaultInfo").textContent=++ok+" / 3";
    if(ok<3)return;
    clearInterval(timer);closePanel();heist.loot=2000+Math.floor(Math.random()*4001);raiseAlarm();say("Kasa açıldı: "+heist.loot+" $ çantada. Kaç ve 30 sn görünme!");
  };
}
function heistTick(dt){
  if(!player.car&&!coverActive&&Math.abs(player.x-bankSpot.x)<7.4&&!stars&&lasers.some((z,i)=>laserOn(i)&&Math.abs(player.z-z)<.3))raiseAlarm();
  if(!stars&&!heist.loot){if(heist.cars.length)endHeist("Alarm sona erdi");return;}
  if(!heist.loot)return;
  if(!stars){endHeist("Soygun parası kayboldu");return;}
  stars=Math.max(stars,3);
  const cops=[...people.filter(a=>a.role==="police"&&a.hp),...cars.filter(c=>c.patrol&&c.driver&&c.hp)];
  const seen=cops.some(p=>dist(p,player)<40&&sight(p,player));
  const close=cops.some(p=>dist(p,player)<(p.car?4:2.4));
  heist.caught=close?heist.caught+dt:Math.max(0,heist.caught-dt*2);
  if(heist.caught>=4){stars=0;player.car=null;player.x=home.x;player.z=home.z;endHeist("Yakalandın! Soygun parasına el kondu");return;}
  heist.unseen=!seen&&dist(player,bankSpot)>55?heist.unseen+dt:0;
  if(heist.unseen>=30){player.cash+=heist.loot;const won=heist.loot;stars=0;endHeist("Kaçtın! "+won+" $ hesabına geçti");saveProgress(true);return;}
  heistTag.hidden=false;
  heistTag.textContent="🚨 Çanta: "+heist.loot+" $ · "+(heist.caught>0?"Yakalanıyorsun "+Math.ceil(4-heist.caught)+" sn":heist.unseen>0?"Saklan: "+Math.ceil(30-heist.unseen)+" sn":"Polisten uzaklaş");
}
function drawHeist(m){
  const red=rgb(255,35,45),blueLight=rgb(50,100,255),metal=rgb(105,115,128),gold=rgb(240,190,60),flash=Math.sin(simTime*12)>0;
  if(dist(player,bankSpot)<70){
    box(m,vault.x,1.4,vault.z+.9,3,2.8,1,metal,2);box(m,vault.x,1.4,vault.z+.36,.9,.9,.1,gold,5);box(m,vault.x,1.4,vault.z+.3,1.4,.14,.08,gold,5);
    lasers.forEach((z,i)=>{if(laserOn(i))for(const y of [.45,1.05])box(m,bankSpot.x,y,z,14.6,.04,.04,red,5);});
  }
  for(const c of cars)if(c.patrol&&c.hp&&dist(c,player)<70){
    const rx=Math.cos(c.a)*.4,rz=-Math.sin(c.a)*.4,y=streetHeight(c)+2;
    box(m,c.x+rx,y,c.z+rz,.5,.22,.35,flash?red:metal,flash?5:0,c.a);box(m,c.x-rx,y,c.z-rz,.5,.22,.35,flash?metal:blueLight,flash?0:5,c.a);
  }
}
var shake=0,bomb=null,bombReady=0,lastShots=0,smokeAt=0;
function extras(dt){
  shake=Math.max(0,shake-dt*.2);expand(dt);life(dt);heistTick(dt);
  if(shots.length>lastShots) shake=Math.max(shake,.014);
  lastShots=shots.length;
  if(simTime>smokeAt){
    smokeAt=simTime+.14;
    for(const c of cars){
      const ratio=c.hp/vehicleLimit(c);
      if(!c.hp||ratio>.6||dist(c,player)>60) continue;
      sparks.push({smoke:true,x:c.x+Math.sin(c.a)*1.3,y:1.2,z:c.z+Math.cos(c.a)*1.3,vx:Math.random()-.5,vz:Math.random()-.5,vy:1,life:ratio<.25?1.1:.6});
      if(ratio<.25&&c===player.car&&Math.random()<.3){c.speed*=.7;sound(90,50,.1,.05);}
    }
  }
  if(!bomb) return;
  bomb.t-=dt;bomb.vy-=12*dt;
  const nx=bomb.x+bomb.vx*dt,nz=bomb.z+bomb.vz*dt;
  if(clear(nx,nz,.2,bomb.floor)){bomb.x=nx;bomb.z=nz;}else{bomb.vx*=-.4;bomb.vz*=-.4;}
  bomb.y+=bomb.vy*dt;
  if(bomb.y<bomb.floor+.15){bomb.y=bomb.floor+.15;bomb.vy=0;bomb.vx*=.9;bomb.vz*=.9;}
  sparks.push({x:bomb.x,y:bomb.y,z:bomb.z,vx:0,vy:0,vz:0,life:.07});
  if(bomb.t>0) return;
  const hit=o=>o.hp&&dist(o,bomb)<7&&Math.abs(streetHeight(o)-bomb.floor)<2.1&&sight(bomb,o);
  for(const c of cars) if(hit(c)) damageCar(c,60);
  for(const a of people) if(!a.companion&&hit(a)) applyAttack(a,70,true,true);
  if(dist(player,bomb)<4) player.hp=Math.max(1,player.hp-25);
  for(let i=0;i<30;i++) sparks.push({x:bomb.x,y:bomb.y+.5,z:bomb.z,vx:(Math.random()-.5)*14,vz:(Math.random()-.5)*14,vy:Math.random()*7,life:.4+Math.random()*.4});
  shake=.06;sound(120,30,.5,.16);bomb=null;
}
function throwBomb(){
  if(player.car||player.plane||bomb) return;
  if(simTime<bombReady){say("Enerji bombası şarj oluyor");return;}
  bombReady=simTime+10;
  const floor=streetHeight(player);
  bomb={x:player.x,z:player.z,y:floor+1.5,floor,vx:Math.sin(player.yaw)*11,vz:Math.cos(player.yaw)*11,vy:5,t:3};
}
function valet(kind){
  if(player.car||player.plane){say("Vale için araçtan in");return;}
  if(player.cash<50){say("Vale ücreti 50 $");return;}
  const slot=[0,1,2,3,4,5,6,7].map(i=>({x:player.x+Math.sin(i*.785)*5,z:player.z+Math.cos(i*.785)*5}))
    .find(p=>clear(p.x,p.z,1.65)&&!cars.some(c=>c.hp&&dist(c,p)<3.5));
  if(!slot){say("Yakında boş yer yok");return;}
  let c=cars.find(c=>c.registered===kind&&c.hp);
  if(!c){c=vehicle(slot.x,slot.z,0,kind==="sport"?2:1,null,0,kind);c.registered=kind;c.hp=collection[kind];paintModel(c);cars.push(c);}
  c.route=null;c.speed=0;c.x=slot.x;c.z=slot.z;setStreet(c,undefined);
  player.cash-=50;saveProgress(true);closePanel();say("Vale aracını getirdi");
}
function neonNetPanel(){
  const fish=Number(cityFlags.fishCaught)||0;
  panel("NeonNet · Şehir İnterneti",
    "<p><b>NeonNet'e hoş geldin.</b> Bu, Neon City içindeki yerel ve kurgusal şehir ağıdır; gerçek internet veya çok oyunculu bağlantı kullanmaz.</p>"+
    "<p><button id='netNews'>Şehir haberleri</button> <button id='netMap'>Harita ve konumlar</button></p>"+
    "<p><button id='netMissions'>Görev merkezi</button> <button id='netBank'>Banka hesabım</button></p>"+
    "<p><button id='netCompanions'>Yoldaşlarım</button> <button id='netDealer'>Araç galerisi</button></p>"+
    "<p>Balık koleksiyonu: <b>"+fish+"</b> · Yerel şehir ağı: çevrim dışı</p>",true);
  $("netNews").onclick=()=>panel("NeonNet Haberleri",
    "<p>• Boğaz kıyısında yeni balıkçılık noktaları keşfedildi.</p><p>• Neon Mega AVM bugün ziyaretçilere açık.</p><p>• Havalimanında şehir turu uçuşları için hazırlık sürüyor.</p><p>• Şehir hastanesi acil servisi hizmet veriyor.</p>",true);
  $("netMap").onclick=()=>{closePanel();openAtlas();};
  $("netMissions").onclick=()=>{closePanel();sidePanel();};
  $("netBank").onclick=()=>{closePanel();bankPanel();};
  $("netCompanions").onclick=()=>companionsPanel();
  $("netDealer").onclick=()=>{closePanel();garagePanel();};
}
function companionsPanel(){
  const companions=[bahadir,omer,ramazan,yaman];
  const companionRows=companions.map((person,i)=>
    "<p><b>"+person.name+"</b> · "+(person.hp>0?"Şehirde":"Şu anda müsait değil")+
    "<br><button data-companion='"+i+"'>Yanıma çağır</button> <button data-companion-wait='"+i+"'>Burada beklesin</button></p>").join("");
  panel("Yoldaşlarım · Çevrim dışı ekip",
    "<p>Buradan Bahadır, Ömer, Ramazan ve Yaman'ı yönetebilirsin. Bu özellik yalnızca bu cihazdaki oyun içi yoldaşları kontrol eder; çevrim içi veya çok oyunculu bağlantı kullanmaz.</p>"+companionRows,true);
  document.querySelectorAll("[data-companion]").forEach(button=>button.onclick=()=>{
    const person=companions[Number(button.dataset.companion)];
    if(!person||!person.hp){say("Bu ekip üyesi şu anda müsait değil");return;}
    person.x=player.x+1.3;person.z=player.z+1.3;setStreet(person,undefined);
    person.companionMode=player.car?"ride":"follow";person.waitPoint=null;
    saveProgress(true);closePanel();say((person.name||"Ekip arkadaşın")+" yanına geldi");
  });
  document.querySelectorAll("[data-companion-wait]").forEach(button=>button.onclick=()=>{
    const person=companions[Number(button.dataset.companionWait)];
    if(!person)return;
    person.companionMode="wait";person.waitPoint={x:person.x,z:person.z};saveProgress(true);
    say((person.name||"Ekip arkadaşın")+" burada bekleyecek");companionsPanel();
  });
}
function fishingPanel(){
  const count=Number(cityFlags.fishCaught)||0;
  const lastFishAt=Number.isFinite(Number(cityFlags.lastFishingAt))?Number(cityFlags.lastFishingAt):-999;
  const cooldown=Math.max(0,18-(simTime-lastFishAt));
  panel("Boğaz Balıkçılığı",
    "<p>İskelede oltanı atıp balık tutabilirsin. Her deneme biraz zaman alır.</p>"+
    "<p>Yakalanan balık: <b>"+count+"</b></p>"+
    (cooldown>0?"<p>Yeni deneme için "+Math.ceil(cooldown)+" oyun saniyesi bekle.</p>":"<button id='castFishingLine'>Oltayı at</button>"),true);
  const cast=$("castFishingLine");
  if(cast) cast.onclick=()=>{
    if(player.car||player.plane){say("Balık tutmak için araçtan in");return;}
    const last=Number.isFinite(Number(cityFlags.lastFishingAt))?Number(cityFlags.lastFishingAt):-999;
    const wait=simTime-last;
    if(wait<18){say("Balıkların yaklaşmasını bekle");fishingPanel();return;}
    cityFlags.lastFishingAt=simTime;
    const species=["İstavrit","Lüfer","Palamut","Çipura"];
    if(Math.random()<.78){
      const fish=species[Math.floor(Math.random()*species.length)];
      cityFlags.fishCaught=(Number(cityFlags.fishCaught)||0)+1;
      const reward=35+Math.floor(Math.random()*36);player.cash+=reward;
      saveProgress(true);closePanel();say(fish+" yakaladın · Balık +1 · +"+reward+" $ ");
    }else{saveProgress(true);closePanel();say("Bu sefer balık kaçtı · Biraz sonra tekrar dene");}
  };
}

function phonePanel(){
  const owned=Object.keys(collection).filter(k=>collection[k]>0);
  panel("Telefon","<p>Aç/kapat: <b>"+keyName()+"</b> veya Tab. <button id='bindKey'>Tuşu değiştir</button> <span id='bindInfo'></span></p><p>Bakiye: <b>"+player.cash+" $</b><br>Banka geliri: "+(cityFlags.bankBusiness?"60 $ / 2 dk":"yok")+"</p>"+
    "<p><button id='callB'>Bahadır'ı çağır</button> <button id='callO'>Ömer'i çağır</button> <button id='callY'>Yaman'ı çağır</button></p>"+
    "<p><button id='phoneGPS'>GPS · Şehir haritası</button> <button id='phoneInternet'>NeonNet · Şehir ağı</button> <button id='phoneCompanions'>Yoldaşlar</button> <button id='phoneDealer'>Araç galerisi</button></p><p>"+
    owned.map(k=>"<button id='valet_"+k+"'>Vale: "+k+" · 50 $</button>").join(" ")+"</p>"+stocks.map((t,i)=>"<p>"+t[0]+": "+t[1]+" $ · elinde "+(cityFlags["share"+i]||0)+" <button id='buy"+i+"'>Al</button> <button id='sell"+i+"'>Sat</button></p>").join("")+lifeHtml(),true);
  lifeWire();
  $("bindKey").onclick=()=>{lf.binding=true;$("bindInfo").textContent="Boş bir tuşa bas (iptal: Esc)";};
  $("phoneGPS").onclick=()=>{closePanel();openAtlas();};
  $("phoneInternet").onclick=neonNetPanel;$("phoneCompanions").onclick=companionsPanel;$("phoneDealer").onclick=garagePanel;
  stocks.forEach((t,i)=>{$("buy"+i).onclick=()=>trade(i,1);$("sell"+i).onclick=()=>trade(i,-1);});
  for(const [id,who,name] of [["callB",bahadir,"Bahadır"],["callO",omer,"Ömer"],["callY",yaman,"Yaman"]]) $(id).onclick=()=>{
    if(player.plane){say("Uçaktayken çağıramazsın");return;}
    if(!who.hp||who.isFallen){say(name+" artık geri dönemeyecek");return;}
    who.x=player.x+1.2;who.z=player.z+1.2;setStreet(who,undefined);
    who.companionMode=player.car?"ride":"follow";who.waitPoint=null;closePanel();say(name+" yanında");
  };
  for(const k of owned) $("valet_"+k).onclick=()=>valet(k);
}
window.addEventListener("keydown",e=>{
  if(e.repeat)return;
  const key=phoneKey(),isPhone=e.code==="Tab"||e.code===key;
  if(lf.binding){
    e.preventDefault();
    if(e.code!=="Escape"){
      const src=[...document.scripts].map(x=>x.textContent).join("");
      if(e.code!==key&&src.includes('"'+e.code+'"')){$("bindInfo").textContent=keyName.call?"Bu tuş dolu, başka bir tuşa bas":"";return;}
      cityFlags.phoneKey=e.code;saveProgress(true);
    }
    lf.binding=false;phonePanel();return;
  }
  if(isPhone&&!$("cityPanel").hidden&&$("cityTitle").textContent==="Telefon"){e.preventDefault();closePanel();return;}
  if(!playing||activeSportMatch||sportsMiniGame)return;
  if(isPhone){e.preventDefault();phonePanel();}
  if(e.code==="KeyX")throwBomb();
  if(e.code==="KeyZ")takedown();
});
window.addEventListener("keyup",e=>{
  keys.delete(typeof neonCanonicalKey==="function"?neonCanonicalKey(e.code):e.code);
  if(activeSportMatch&&e.code==="Space"&&activeSportMatch.charging){launchSportBall();e.preventDefault();return;}
  if(sportsMiniGame&&e.code==="Space"&&sportsMiniGame.charging){
    sportsMiniGame.charging=false;shootSportsMiniGame();e.preventDefault();
  }
});
window.addEventListener("keydown",e=>{
  if(activeSportMatch){
    if(e.code==="Escape"){endPlayableSport();e.preventDefault();return;}
    if(e.code==="KeyP"&&!e.repeat){passSportBall();e.preventDefault();return;}
    if(e.code==="Space"&&!e.repeat&&!activeSportMatch.ball.moving&&!activeSportMatch.charging){
      if(activeSportMatch.ballHolder&&activeSportMatch.ballHolder!=="player"){
        activeSportMatch.lastResult="Top takım arkadaşında · P ile geri pas iste";updateSportHud();e.preventDefault();return;
      }
      activeSportMatch.charging=true;activeSportMatch.chargeAt=performance.now();e.preventDefault();return;
    }
  }
  if(sportsMiniGame){
    if(e.code==="Escape"){closeSportsMiniGame();e.preventDefault();return;}
    if(e.code==="ArrowLeft"){adjustSportsAim(-1);e.preventDefault();drawSportsMiniGame();return;}
    if(e.code==="ArrowRight"){adjustSportsAim(1);e.preventDefault();drawSportsMiniGame();return;}
    if(e.code==="Space"&&!e.repeat&&!sportsMiniGame.done){sportsMiniGame.charging=true;sportsMiniGame.chargeAt=performance.now();e.preventDefault();return;}
    return;
  }
  if(mayorScene){if(e.code==="Enter"&&!e.repeat) endMayorScene();return;}
  if(training&&e.code==="KeyQ"){stopTraining();say("Antrenman iptal edildi");return;}
  if(!playing||ending||(training&&e.code!=="Escape")) return;
  if(e.code==="Space"||e.code.startsWith("Arrow")||e.code.startsWith("Control")) e.preventDefault();
  keys.add(typeof neonCanonicalKey==="function"?neonCanonicalKey(e.code):e.code);
  if(e.repeat) return;
  if(e.code==="Escape") pause();
  if(e.code==="F5"){
    e.preventDefault();
    if(player.car){
      carCameraMode=(carCameraMode+1)%3;
      say(["Ön cam / yol görünümü","Kokpit kamerası","Dış takip kamerası"][carCameraMode]);
    }else if(!player.plane){thirdPerson=!thirdPerson;say(thirdPerson?"Üçüncü şahıs kamera":"Birinci şahıs kamera");}
    return;
  }
  if(e.code==="KeyC"&&!player.car&&!player.plane){
    if(!coverActive&&!coverAvailable()){say("Siper modu için sağlam bir nesnenin yanına yaklaş");return;}
    coverActive=!coverActive;say(coverActive?"Siper alındı · Yakındayken hasar azalır":"Siperden ayrıldın");return;
  }
  if(e.code==="KeyE"){
    const cat=cats.filter(c=>dist(c,player)<2.3).sort((a,b)=>dist(a,player)-dist(b,player))[0];
    if(cat){cat.petUntil=simTime+2.2;cat.a=Math.atan2(player.x-cat.x,player.z-cat.z);say("🐈 Kediyi sevdin · Mır mır!");sound(520,760,.12,.025);return;}
    carSwitch();
    if(player.car?.kind==="tank"&&!cityFlags.tank){cityFlags.tank=true;say("Tankı ele geçirdin");saveProgress(true);}
  }
  if(e.code==="KeyJ") cityInteract();
  if(e.code==="KeyL") toggleVehiclePanels();
  if(e.code==="KeyY") bahadirPanel();
  if(e.code==="KeyO") omerPanel();
  if(e.code==="KeyN") toggleRadio();
  if(e.code==="KeyU"){routeMode=4;routeCache=null;say("Askeri üs kapısına rota çizildi");}
  if(e.code==="KeyK"){manualMapGoal=null;routeMode=(routeMode+1)%routeMenu.length;routeCache=null;say("Rota: "+routeMenu[routeMode]);}
  if(e.code==="KeyG") requestStairs(e.shiftKey?-1:1);
  if(e.code==="KeyP"&&stage===19&&player.plane){
    autoEscape=!autoEscape;autoTaxi=false;
    say(autoEscape?"Otomatik uçuş açık":"Manuel uçuş açık");
  }
  if(e.code==="KeyT"&&(player.plane||(stage===19&&escapePhase>=2))) parkPlaneAtStart("Uçak pist başına döndü");
  if(e.code==="KeyR") startReload();
  if(e.code==="KeyV"){muted=!muted;say(muted?"Ses kapalı":"Ses açık");}
  if(/^Digit[123456]$/.test(e.code)){
    const next=Number(e.code.slice(-1))-1;
    if(weaponUnlocked(next)){weapon=next;reload=0;}else say("Bu ekipman Mühimmat Dükkânında satılıyor");
  }
  if((typeof neonCanonicalKey==="function"?neonCanonicalKey(e.code):e.code)==="Space"&&!player.car&&!player.plane&&!activeSportMatch) jumpRequested=true;
  if(e.code==="KeyH"){
    if(player.car){sound(510,390,.24,.15);sound(340,280,.20,.08);say("Korna!");}
    else if([home,depot].some(p=>dist(p,player)<5)){
      player.hp=healthLimit();ammo=readyAmmo();stash=spareAmmo();reload=0;say("İkmal tamamlandı");
    }else say("Korna için araca bin veya yeşil ikmal noktasına yaklaş");
  }
});


let manualMapGoal=null,mapReturn=false;
const mapGroups=[
  {id:"public",name:"Şehir hizmetleri",color:"#72e7bd"},
  {id:"nature",name:"Doğa ve parklar",color:"#8de28d"},
  {id:"coast",name:"Sahil ve deniz",color:"#6fd7ee"},
  {id:"culture",name:"Eğitim ve etkinlik",color:"#ffc77a"},
  {id:"sport",name:"Spor tesisleri",color:"#ed8ce3"},
  {id:"boss",name:"Mini boss’lar",color:"#e4a2fc"},
  {id:"security",name:"Güvenlik",color:"#ff9a91"},
  {id:"air",name:"Havalimanı",color:"#ffda7f"},
  {id:"ramp",name:"Üst cadde rampaları",color:"#8bcaff"},
  {id:"train",name:"Tren istasyonları",color:"#9cb9ff"},
  {id:"bus",name:"Otobüs durakları",color:"#69dce3"}
];
function atlasPlaces(){
  return [
    {key:"garage",spot:garage,label:garage.label,short:"Garaj",group:"public"},
    ...[[workshop,"repair"],[armory,"ammo"],[stoneTower,"oldTower"],[quayTower,"lighthouse"]].map(([spot,key])=>
      ({key,spot,label:spot.label,short:spot.label,group:"public"})),
    {key:"gym",spot:gym,label:gym.label,short:"Spor Salonu",group:"public"},
    {key:"square",spot:electionSquare,label:electionSquare.label,short:"Kuzey Meydanı",group:"public"},
    {key:"hospital",spot:hospital,label:hospital.label,short:"Hastane",group:"public"},
    ...homeProperties.map(p=>({key:"home-"+p.id,spot:p,label:p.label+(ownedHomes.includes(p.id)?" · Sana ait":" · Satılık"),short:p.label,group:"public"})),
    {key:"precinct",spot:precinct,label:precinct.label,short:"Karakol",group:"security"},
    {key:"base",spot:depotGate,label:"Askeri üs · Güneybatı",short:"Askeri üs",group:"security"},
    {key:"airport",spot:airport,label:"Havalimanı · Ana giriş",short:"Havalimanı",group:"air"},
    {key:"market",spot:market,label:market.label,short:"Market",group:"public"},
    ...[starterHome,barber,clothing,grocer,fireStation,mosque,parking].map(v=>({key:v.kind,spot:v,label:v.label,short:v.label,group:"public"})),
    {key:"cave",spot:caveSpot,label:caveSpot.label,short:"Mağara",group:"public"},
    {key:"marina",spot:marinaSpot,label:marinaSpot.label,short:"Yat Limanı",group:"coast"},
    {key:"fuel",spot:gasStationSpot,label:gasStationSpot.label,short:"Akaryakıt",group:"public"},
    {key:"apple-store",spot:appleStoreSpot,label:"Apple Store · Teknoloji Mağazası",short:"Apple Store",group:"public"},
    {key:"picnic",spot:picnicSpot,label:"Çamlık Piknik Alanı · Çardak ve banklar",short:"Piknik Alanı",group:"nature"},
    {key:"metro",spot:metroEntrance,label:"Neon Metro · Yeraltı asansör girişi",short:"Neon Metro",group:"train"},
    {key:"armored-convoy",spot:convoyMeet,label:convoyMeet.label,short:"Nakil buluşma",group:"security"},
    {key:"bank",spot:bankSpot,label:bankSpot.label,short:"Neon Bankası",group:"public"},
    {key:"university",spot:universitySpot,label:universitySpot.label,short:"Üniversite",group:"culture"},
    {key:"stadium",spot:stadiumSpot,label:stadiumSpot.label,short:"Büyük Stadyum",group:"culture"},
    {key:"volleyball",spot:volleyballSpot,label:volleyballSpot.label,short:"Kapalı Voleybol Salonu",group:"sport"},
    {key:"basketball",spot:basketballSpot,label:basketballSpot.label,short:"Kapalı Basketbol Arenası",group:"sport"},
    {key:"aquarium",spot:aquariumSpot,label:aquariumSpot.label,short:"Akvaryum",group:"coast"},
    {key:"botanical",spot:botanicalSpot,label:botanicalSpot.label,short:"Botanik",group:"nature"},
    {key:"forest",spot:forestSpot,label:forestSpot.label,short:"Şehir Ormanı",group:"nature"},
    {key:"forest-signal",spot:{x:forestSpot.x-39,z:forestSpot.z-34},label:"Orman Sinyal Kulesi",short:"Sinyal Kulesi",group:"nature"},
    {key:"mall",spot:mall,label:mall.label,short:"Neon Mega AVM",group:"culture"},
    ...ferryDocks.map((dock,i)=>({key:"ferry"+i,spot:dock,label:dock.label,short:dock.label,group:"coast"})),
    ...bossSites.map((spot,i)=>({key:"boss"+i,spot,label:spot.title+(bossDefeated.includes(i)?" · Tamamlandı":" · Mini boss"),
      short:spot.title,group:"boss"})),
    {key:"jobs",spot:workBoard,label:"Yan görev panosu",short:"",group:"public"},
    ...raisedStreets.flatMap((road,i)=>[
      {key:"ramp"+i+"s",spot:{x:road.x,z:road.start-2.4},label:road.name+" · Güney rampası",short:"",group:"ramp"},
      {key:"ramp"+i+"n",spot:{x:road.x,z:road.end+2.4},label:road.name+" · Kuzey rampası",short:"",group:"ramp"}
    ]),
    ...transitStops.map((s,i)=>({key:"stop"+i,spot:s,label:s.label,short:"",group:s.kind}))
  ];
}
function atlasText(value){
  return String(value).replace(/[<>&"']/g,c=>({"<":"&lt;",">":"&gt;","&":"&amp;",'"':"&quot;","'":"&#39;"}[c]));
}
function renderAtlas(){
  const places=atlasPlaces(),legend=$("atlasLegend"),svg=$("atlasDrawing");
  const left=cityBounds.west-7,right=625,south=cityBounds.south-7,north=cityBounds.north+7;
  const scale=Math.min(780/(right-left),490/(north-south));
  const offsetX=(820-(right-left)*scale)/2,offsetY=(530-(north-south)*scale)/2;
  const x=a=>offsetX+(a-left)*scale,z=a=>offsetY+(north-a)*scale;
  const line=(a,b,c,d,color,width,dash="")=>
    '<line x1="'+x(a)+'" y1="'+z(b)+'" x2="'+x(c)+'" y2="'+z(d)+
    '" stroke="'+color+'" stroke-width="'+width+'" '+(dash?'stroke-dasharray="'+dash+'"':'')+'/>';
  let drawing='<rect width="820" height="530" fill="#101c2a"/>';
  drawing+='<rect x="'+x(cityBounds.east)+'" y="'+z(coastAccess.north)+'" width="'+
    (right-cityBounds.east)*scale+'" height="'+(coastAccess.north-coastAccess.south)*scale+
    '" fill="#246f8d" stroke="#4b9eb3"/>';
  drawing+='<rect x="'+x(cityBounds.west)+'" y="'+z(cityBounds.north)+'" width="'+
    (cityBounds.east-cityBounds.west)*scale+'" height="'+(cityBounds.north-cityBounds.south)*scale+
    '" fill="#233548" stroke="#607586"/>';
  drawing+='<rect x="'+x(coastAccess.beachStart)+'" y="'+z(coastAccess.north)+'" width="'+
    (coastAccess.shore-coastAccess.beachStart)*scale+'" height="'+(coastAccess.north-coastAccess.south)*scale+
    '" fill="#c5ad7b" stroke="#e2d09e" stroke-width=".55"/>';
  drawing+='<text x="'+x(coastAccess.beachStart+62)+'" y="'+z((coastAccess.south+coastAccess.north)/2)+'" fill="#fff1d1" font-size="8" text-anchor="middle">KUMSAL</text>';
  drawing+='<text x="'+x(cityBounds.east+85)+'" y="'+z((coastAccess.south+coastAccess.north)/2)+'" fill="#d9f2ff" font-size="9" text-anchor="middle">AÇIK DENİZ</text>';
  drawing+='<rect x="'+x(cityBounds.west)+'" y="'+z(20)+'" width="'+
    (cityBounds.east-cityBounds.west)*scale+'" height="'+(z(-20)-z(20))+'" fill="#255268"/>';
  drawing+='<rect x="'+x(100)+'" y="'+z(96)+'" width="'+66*scale+'" height="'+81*scale+
    '" fill="#384842" stroke="#697769"/>';
  // Haritada orman, marina havzası ve yeni etkinlik bölgeleri farklı dokularla gösterilir.
  drawing+='<rect x="'+x(forestSpot.x-56)+'" y="'+z(forestSpot.z+50)+'" width="'+112*scale+'" height="'+100*scale+'" rx="7" fill="#28583d" stroke="#68a46a" stroke-width="1.5"/>';
  drawing+='<rect x="'+x(marinaSpot.x-12)+'" y="'+z(marinaSpot.z+13)+'" width="'+24*scale+'" height="'+26*scale+'" rx="5" fill="#3a8ba8" stroke="#8bd8e9" stroke-width="1.4"/>';
  drawing+='<rect x="'+x(stadiumSpot.x-29)+'" y="'+z(stadiumSpot.z+34)+'" width="'+58*scale+'" height="'+68*scale+'" rx="4" fill="#8b6c54" stroke="#d5b27c" stroke-width="1.2"/>';
  drawing+='<rect x="'+x(universitySpot.x-13)+'" y="'+z(universitySpot.z+13)+'" width="'+26*scale+'" height="'+26*scale+'" rx="4" fill="#756c52" stroke="#d9c48f" stroke-width="1.2"/>';
  drawing+='<rect x="'+x(volleyballSpot.x-17)+'" y="'+z(volleyballSpot.z+16)+'" width="'+34*scale+'" height="'+32*scale+'" rx="4" fill="#265a78" stroke="#73d5df" stroke-width="1.5"/>';
  drawing+='<rect x="'+x(basketballSpot.x-17)+'" y="'+z(basketballSpot.z+16)+'" width="'+34*scale+'" height="'+32*scale+'" rx="4" fill="#784342" stroke="#f0b16f" stroke-width="1.5"/>';
  for(const road of xs){
    if(bridges.includes(road)) drawing+=line(road,cityBounds.south,road,cityBounds.north,"#667e8b",2.5);
    else drawing+=line(road,cityBounds.south,road,-9,"#617584",1.65)+line(road,9,road,cityBounds.north,"#617584",1.65);
  }
  for(const road of zs) drawing+=line(cityBounds.west,road,cityBounds.east,road,"#617584",1.65);
  drawing+=line(runway.x,25,runway.x,92,"#e1dfc2",3,"4 3");
  for(const road of raisedStreets){
    drawing+=line(road.x+2,road.start,road.x+2,road.end,"#8bcaff",2.7,"6 5");
  }
  const path=routePoints(routeGoal());
  if(path.length>1) drawing+='<polyline fill="none" stroke="#82f8d9" stroke-width="2.7" stroke-linejoin="round" points="'+
    path.map(p=>x(p[0])+","+z(p[1])).join(" ")+'"/>';
  const groups=new Map(mapGroups.map(group=>[group.id,group]));
  for(const item of places){
    const group=groups.get(item.group);
    if(!group) continue;
    const px=x(item.spot.x),pz=z(item.spot.z);
    drawing+='<g data-spot="'+item.key+'" style="cursor:pointer"><title>'+atlasText(item.label)+
      '</title><circle cx="'+px+'" cy="'+pz+'" r="'+(item.short?5.4:3.6)+
      '" fill="'+group.color+'" stroke="#111d28" stroke-width="1.3"/>';
    if(item.short){
      const align=px>711?"end":"start";
      drawing+='<text x="'+(px+(align==="end"?-8:8))+'" y="'+(pz-6)+
      '" text-anchor="'+align+
      '" fill="#f2f9ff" stroke="#17202a" stroke-width="2.6" paint-order="stroke" font-size="12.5">'+atlasText(item.short)+'</text>';
    }
    drawing+="</g>";
  }
  drawing+='<circle cx="'+x(player.x)+'" cy="'+z(player.z)+'" r="5" fill="#ffffff" stroke="#0a1520" stroke-width="2"><title>Sen</title></circle>';
  svg.innerHTML=drawing;
  legend.innerHTML=mapGroups.map(group=>'<section><h3 style="color:'+group.color+'">'+group.name+
    '</h3><div>'+places.filter(p=>p.group===group.id).map(p=>'<button data-spot="'+p.key+
      '" type="button">'+atlasText(p.label)+'</button>').join("")+'</div></section>').join("");
}
let mapWasPlaying=false;
function openAtlas(){
  if(ending) return;
  const panel=$("atlasPanel");
  if(!panel.hidden){closeAtlas();return;}
  mapWasPlaying=playing;
  if(playing){pause();$("menu").hidden=true;}
  panel.hidden=false;renderAtlas();$("atlasClose").focus();
}
function closeAtlas(){
  $("atlasPanel").hidden=true;
  if(mapWasPlaying){mapWasPlaying=false;$("start").click();}
  else $("menu").hidden=false;
}
function selectAtlas(key){
  const item=atlasPlaces().find(p=>p.key===key);
  if(!item) return;
  manualMapGoal={x:item.spot.x,z:item.spot.z,label:item.label};
  routeCache=null;renderAtlas();
  $("atlasStatus").textContent="Rota: "+item.label;
}
$("openAtlas").onclick=openAtlas;
$("atlasClose").onclick=closeAtlas;
$("atlasLegend").onclick=event=>{
  const button=event.target.closest("[data-spot]");
  if(button) selectAtlas(button.dataset.spot);
};
$("atlasDrawing").onclick=event=>{
  const item=event.target.closest("[data-spot]");
  if(item) selectAtlas(item.dataset.spot);
};
$("atlasClear").onclick=()=>{
  manualMapGoal=null;routeCache=null;routeMode=0;renderAtlas();
  $("atlasStatus").textContent="Rota sıfırlandı";
};
document.addEventListener("keydown",event=>{
  if(event.repeat||ending) return;
  if(event.code==="KeyU"&&playing) manualMapGoal=null;
  if(event.code==="KeyM"&&$("cityPanel").hidden){
    event.preventDefault();event.stopPropagation();openAtlas();
  }else if(event.code==="Escape"&&!$("atlasPanel").hidden){
    event.preventDefault();event.stopPropagation();closeAtlas();
  }
},true);

const saveEnabled=location.protocol==="http:"||location.protocol==="https:";
const freshStart=new URLSearchParams(location.search).get("new")==="1";
if(freshStart&&window.history&&history.replaceState) history.replaceState(null,"",location.pathname);
const savedGame=freshStart?null:window.NEON_BOOT_SAVE;
let restored=false, saveWait=0, saveRevision=savedGame?.revision||0;
let savedSignature="";
const saveStatus=$("saveStatus");

function missionCheckpoint(index){
  if(index===18) return {x:skyTower.x,z:skyTower.door-2.2};
  if(index===19) return {x:54,z:61};
  if(index===6||index===13) return missions[index-1][1];
  if(index===3) return missions[2][1];
  const target=missions[index]?.[1];
  if(!target) return home;
  if(target.door!==undefined) return {x:target.x,z:target.door-2.2};
  return target;
}
function missionUiEsc(value){
  return String(value??"").replace(/[&<>"']/g,ch=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[ch]));
}
let missionPanelWasPlaying=false,missionTabMode="main";
function missionRow(title,status,detail="",kind=""){
  return "<div class='missionRow "+kind+"'><div><b>"+missionUiEsc(title)+"</b>"+(detail?"<small>"+missionUiEsc(detail)+"</small>":"")+"</div><span class='missionStatus'>"+missionUiEsc(status)+"</span></div>";
}
function renderMissionPanel(mode=missionTabMode){
  missionTabMode=mode;
  $("missionTabMain").classList.toggle("active",mode==="main");
  $("missionTabSide").classList.toggle("active",mode==="side");
  const content=$("missionContent");
  if(mode==="main"){
    const done=Math.min(missions.length,Math.max(0,stage));
    let detail="Haritadaki altın görev işaretini takip et.";
    if(stage===3) detail="Ralli kontrol noktaları: "+gate+"/4 · Aracı kullanarak kapılardan geç.";
    else if(stage===4) detail="Kalan güvenlik dronu: "+drones.filter(a=>a.hp>0).length+" · Görev alanını kontrol et.";
    else if(stage===18) detail="Gökdelen görevi · Kalan muhafız: "+towerGuards.filter(a=>a.hp>0).length+".";
    else if(stage===19) detail="Kaçış aşaması: "+finaleStatus().replace(/^\s*·\s*/,"");
    else if(stage>=missions.length) detail="Ana hikâyedeki bütün görevleri tamamladın.";
    content.innerHTML="<div class='missionSummary'><strong>Ana hikâye ilerlemesi: "+done+" / "+missions.length+"</strong><div style='height:7px;background:#0c1b25;border-radius:8px;margin:9px 0;overflow:hidden'><div style='height:100%;width:"+(done/missions.length*100)+"%;background:#84d9b4'></div></div>"+
      "<b>Şu anki hedef:</b> "+missionUiEsc(stage<missions.length?missions[stage][0]:"Ana hikâye tamamlandı")+"<small style='display:block;color:#c5d9e2;margin-top:5px'>"+detail+"</small></div>"+
      "<div class='missionRows'>"+missions.map((m,i)=>{
        const status=i<stage?"✓ Tamamlandı":i===stage?"● Aktif":"Kilitli";
        const kind=i<stage?"done":i===stage?"current":"";
        const extra=i===stage?detail:"Ödül: "+(m[2]||0)+" $";
        return missionRow((i+1)+". "+m[0],status,extra,kind);
      }).join("")+"</div>";
  }else{
    const board=[
      {type:"cargo",title:"Gece kuryesi"},{type:"taxi",title:"Taksi şoförlüğü"},{type:"bus",title:"Otobüs şoförlüğü"},
      {type:"fire",title:"İtfaiye destek görevi"},{type:"ambulance",title:"Ambulans ulaşım görevi"},{type:"rally",title:"Kuzey turu"},
      {type:"nightRace",title:"Gece sokak yarışı",flag:"nightRaceWon"},{type:"portDelivery",title:"Liman ithalat teslimatı",flag:"portDelivery"},
      {type:"convoy",title:"Zırhlı nakil güvenlik eskortu",flag:"convoyEscort"},{type:"flight",title:"Hava turu"}
    ];
    const boardHtml=board.map(item=>{
      const active=sideJob&&sideJob.type===item.type;
      const completed=item.flag&&Boolean(cityFlags[item.flag]);
      const state=active?"Aktif · Durak "+Math.min(sideJob.step+1,sideJob.points.length)+"/"+sideJob.points.length:completed?"✓ Tamamlandı":"Panodan başlat";
      const detail=active?"Kalan süre: "+Math.max(0,Math.ceil(sideJob.seconds))+" sn · Ödül: "+sideJob.reward+" $":completed?"Bu görev daha önce tamamlandı.":"Meslek ve Yan Görev Panosu üzerinden başlatılabilir.";
      return missionRow(item.title,state,detail,active?"current":completed?"done":"");
    }).join("");
    const explorations=[
      ["Orman Sinyal Kulesi",Boolean(cityFlags.forestSignal),"Gözetleme kulesindeki sinyali yeniden başlat.","Başlatılabilir · 300 $ ödül"],
      ["Ramazan · İftar teslimatı",Boolean(cityFlags.ramadanMissionComplete),cityFlags.ramadanMissionStarted?"Görev başladı; teslimatı tamamla.":"Ramazan NPC'siyle konuşarak başlat.",cityFlags.ramadanMissionStarted?"Devam ediyor":"Başlatılabilir"],
      ["Mahalle yardımları",Boolean(cityFlags.streetHelp),"Şehirde yardım isteyen sakinlere destek ol.","Yeni yardım etkinliği bekleniyor"],
      ["Gizli mağara geçidi",Boolean(cityFlags.secretPassage),"Orman/mağara bölgesindeki gizli geçidi keşfet.","Henüz keşfedilmedi"],
      ["Tren ve otobüs yolculuğu",Boolean(cityFlags.train&&cityFlags.bus),"Hem trene hem otobüse en az bir kez bin.","Eksik ulaşım türünü kullan"],
      ["Boğaz balıkçılığı",(Number(cityFlags.fishCaught)||0)>0,"Marinadaki iskelede oltanı kullan.","İskelede başlatılabilir · Balık: "+(Number(cityFlags.fishCaught)||0)],
      ["Kuzey trafosu",Boolean(cityFlags.gridKuzey),"Kuzey mahallesindeki enerji trafosunu onar.","Onarılmadı"],
      ["Güney trafosu",Boolean(cityFlags.gridGüney),"Güney mahallesindeki enerji trafosunu onar.","Onarılmadı"],
      ["Batı trafosu",Boolean(cityFlags.gridBatı),"Batı mahallesindeki enerji trafosunu onar.","Onarılmadı"],
      ["Araç tamiri",Boolean(cityFlags.repaired),"Garajda bir aracını tamir ettir.","Garajda başlatılabilir"]
    ];
    const explorationHtml=explorations.map(item=>missionRow(item[0],item[1]?"✓ Tamamlandı":item[3],item[2],item[1]?"done":"")).join("");
    content.innerHTML="<div class='missionSummary'><strong>Yan görev özeti</strong><div>Toplam tamamlanan iş: "+(Number(jobsCompleted)||0)+"</div>"+
      (sideJob?"<div style='margin-top:5px;color:#ffe0a0'>Aktif görev: "+missionUiEsc(sideJob.title)+"</div>":"<div style='margin-top:5px;color:#c5d9e2'>Şu anda aktif bir yan görevin yok.</div>")+"</div>"+
      "<h3 style='color:#ffe0a0;margin:12px 0 7px'>Meslek panosu görevleri</h3><div class='missionRows'>"+boardHtml+"</div>"+
      "<h3 style='color:#ffe0a0;margin:16px 0 7px'>Keşif ve şehir etkinlikleri</h3><div class='missionRows'>"+explorationHtml+"</div>"+
      "<p style='color:#b9cbd4;font-size:12px'>Bazı meslek görevleri tekrarlanabilir. Tamamlanma durumu yalnızca oyunun kaydettiği özel görevlerde işaretlenir.</p>";
  }
}
function openMissionPanel(){
  if(ending&&!ending.done) return;
  if(!$('missionPanel').hidden){closeMissionPanel();return;}
  missionPanelWasPlaying=playing;
  if(playing){playing=false;aiming=false;keys.clear();if(document.pointerLockElement===canvas)document.exitPointerLock();}
  $("menu").hidden=true;
  $("missionPanel").hidden=false;
  renderMissionPanel(missionTabMode);
  $("missionClose").focus();
}
function closeMissionPanel(){
  $("missionPanel").hidden=true;
  if(missionPanelWasPlaying){missionPanelWasPlaying=false;$("start").click();}
  else $("menu").hidden=false;
}
function renderSettingsPanel(){
  const phoneLabel="Tab veya "+(keyName()?keyName().toUpperCase():"I");
  const groups=[
    ["Hareket ve kamera",[
      ["W · A · S · D","Yürü, koşu yönünü seç; araba, tekne ve uçakta hareket et."],
      ["Shift","Yürürken koş; arabada hız modunu kullan. Nitro yükseltmesi ayrı olarak B ile çalışır."],
      ["← · → · ↑ · ↓","Bakışı sağa-sola ve yukarı-aşağı çevir. Spor mini oyununda ← / → hedef ayarlar."],
      ["Fare hareketi","Fare kilidi açıkken kamera/bakış yönünü değiştir."],
      ["F5","Kamera görünümünü değiştir; araçta araç kamerası seçenekleri arasında geçiş yap."],
      ["Space","Yayanken zıpla; arabada el freni; uçakta yüksel; spor oyununda şut/servis gücünü ayarla."]
    ]],
    ["Araçlar ve uçak",[
      ["E","Yakındaki araca bin veya araçtan in; yakındaki kediyi sevebilirsin."],
      ["L","Kullandığın aracın kapı, kaput ve bagaj panellerini aç/kapat."],
      ["B","Nitro yükseltmesi takılı araçta nitro kullan."],
      ["H","Araçtayken korna çal; ev veya depo ikmal noktasında sağlık ve mühimmat yenile."],
      ["Ctrl","Uçaktayken basılı tutarak alçal ve iniş yap."],
      ["P","Ana hikâyenin uçuş bölümünde otomatik uçuşu aç/kapat."],
      ["T","Uçağı pist başlangıcına geri al."]
    ]],
    ["Etkileşim ve şehir",[
      ["J","Yakındaki NPC, görev nesnesi, mağaza veya tesisle etkileşime gir; şehir olaylarına yardım et, bowling/arcade salonunu ve keşif noktalarını kullan. Yaman'a yaklaşınca onunla konuş."],
      ["Y","Bahadır'ın yoldaş seçeneklerini aç."],
      ["O","Ömer'in yoldaş seçeneklerini aç."],
      ["G / Shift + G","Merdivenlerde bir kat yukarı / aşağı hareket et."],
      ["M","Şehir haritası ve GPS ekranını aç/kapat."],
      ["K","GPS'in hazır rota hedefleri arasında geçiş yap."],
      ["U","Askeri üs kapısına GPS rotası çiz; haritada seçili özel hedefi temizler."],
      [phoneLabel,"Telefonu aç/kapat. Telefon ekranından bu kısayol yeniden atanabilir."],
      ["N","Radyo istasyonunu aç/kapat veya sonraki yayın akışına geç."],
      ["F6","Şehir Yaşamı menüsünü aç; meslek, araç, ev, hayvan, etkinlik ve kayıt yuvalarına ulaş."],
      ["F8 / F9","Fotoğraf modunu aç/kapat / fotoğrafı PNG olarak kaydet."],
      ["E (köpeğin yanında)","Sahiplendiğin köpeği sev."],
      ["V","Oyun sesini aç/kapat."]
    ]],
    ["Çatışma ve gizlilik",[
      ["Sol fare tuşu / F","Seçili ekipmanla ateş et."],
      ["Sağ fare tuşu","Yayanken nişan al; fareyi hareket ettirerek hedefi takip et."],
      ["Q / Shift + Q","Yumruk at; Shift ile daha güçlü yakın saldırı uygula."],
      ["1 · 2 · 3 · 4 · 5 · 6","Açılmış ekipman yuvaları arasında geçiş yap."],
      ["R","Seçili ekipmanı yeniden doldur."],
      ["C","Yakındaki sağlam nesnenin yanında siper al / siperi bırak."],
      ["X","Enerji bombasını kullan."],
      ["Z","Uygun konumda gizlilik etkisizleştirmesi yap."]
    ]],
    ["Menüler ve spor",[
      ["Esc","Oyunu duraklat; spor karşılaşması veya mini oyun içindeyken çık."],
      ["Enter","Giriş ekranında şehre gir veya hikâye sahnesini ilerlet."],
      ["P","Spor karşılaşmasında takım arkadaşına pas iste."],
      ["Space (basılı tut / bırak)","Spor mini oyununda şut veya servis gücünü belirle."],
      ["← / →","Spor mini oyununda hedef yönünü ayarla."]
    ]]
  ];
  $("settingsContent").innerHTML="<div class='controlIntro'>Bu liste oyunun bu sürümünde bağlı olan tuşları gösterir. Bazı işlevler yalnızca araçtayken, uçaktayken, görevdeyken veya ilgili ekipman açıldığında çalışır. Telefon kısayolu değiştirilebilir.</div>"+
    groups.map(group=>"<div class='controlGroup'><h3>"+missionUiEsc(group[0])+"</h3>"+group[1].map(row=>"<div class='controlRow'><kbd>"+missionUiEsc(row[0])+"</kbd><span>"+missionUiEsc(row[1])+"</span></div>").join("")+"</div>").join("");
}
function openSettingsPanel(){
  $("menu").hidden=true;
  renderSettingsPanel();
  $("settingsPanel").hidden=false;
  $("settingsClose").focus();
}
function closeSettingsPanel(){
  $("settingsPanel").hidden=true;
  $("menu").hidden=false;
}
$("missionToggle").onclick=openMissionPanel;
$("menuMission").onclick=openMissionPanel;
$("missionClose").onclick=closeMissionPanel;
$("missionTabMain").onclick=()=>renderMissionPanel("main");
$("missionTabSide").onclick=()=>renderMissionPanel("side");
$("settingsButton").onclick=openSettingsPanel;
$("settingsClose").onclick=closeSettingsPanel;
document.addEventListener("keydown",event=>{
  if(event.code!=="Escape") return;
  if(!$("settingsPanel").hidden){event.preventDefault();event.stopImmediatePropagation();closeSettingsPanel();}
  else if(!$("missionPanel").hidden){event.preventDefault();event.stopImmediatePropagation();closeMissionPanel();}
},true);

function saveProgress(force=false){
  if(!saveEnabled||!restored||practice) return;
  const state={
    stage,cash:Math.round(player.cash),hp:Math.ceil(player.hp),weapon,finalCheckpoint,
    x:player.x,z:player.z,yaw:player.yaw,
    ammo:[...ammo],stash:[...stash],simTime:Math.floor(simTime),...rememberCity()
  };
  const signature=JSON.stringify(state);
  if(!force&&signature===savedSignature) return;
  savedSignature=signature;
  saveRevision=Math.max(Date.now(),saveRevision+1);
  fetch("./save",{
    method:"POST",headers:{"Content-Type":"application/json"},
    body:JSON.stringify({...state,revision:saveRevision}),keepalive:true
  }).then(response=>{
    if(!response.ok) throw Error("Save HTTP "+response.status);
    saveStatus.textContent="İlerleme kaydedildi";
  }).catch(()=>{
    savedSignature="";
    saveStatus.textContent="Kayıt için Thonny'deki oyunu açık tut";
  });
}
function restoreProgress(){
  if(restored) return;
  restored=true;
  if(practice){
    stage=practiceMission;player.cash=700;finalCheckpoint=0;
    const point=missionCheckpoint(stage);missionStart={x:point.x,z:point.z,yaw:0};
    restartMission();return;
  }
  if(savedGame){
    restoreCity(savedGame);
    stage=clamp(savedGame.stage,0,missions.length);
    player.cash=savedGame.cash;
    weapon=clamp(savedGame.weapon,0,kit.length-1);
    ammo=[...savedGame.ammo];stash=[...savedGame.stash];
    simTime=savedGame.simTime;
    propertyIncomeCycle=Math.floor(simTime/120);
    const point=missionCheckpoint(stage);
    missionStart={x:point.x,z:point.z,yaw:0};
    finalCheckpoint=stage===19&&savedGame.finalCheckpoint===2?2:0;
    if(stage<missions.length) restartMission();
    player.hp=clamp(savedGame.hp,1,healthLimit());
    $("info").textContent=stage===missions.length?"20 görev tamamlandı. Serbest dolaşım":"Kaldığın görev: "+(stage+1)+"/"+missions.length;
  }
  saveProgress(true);
}
function saveTick(dt){
  saveWait+=dt;
  if(saveWait>=8){saveWait=0;saveProgress();}
}
if(savedGame){
  $("start").textContent=savedGame.stage===missions.length?"Serbest dolaşıma dön":"Devam et";
  $("info").textContent=savedGame.stage===missions.length?"20 görev tamamlandı":"Kayıtlı görev: "+(savedGame.stage+1)+"/"+missions.length;
}
function showCareerSelect(){
  $("careerSelect").hidden=false;
  $("careerFootball").focus();
}
function enterCityIntro(){
  if($("intro").hidden) return;
  $("intro").hidden=true;
  if(!genderChosen){$("characterSelect").hidden=false;$("chooseMale").focus();}
  else if(!careerChosen){showCareerSelect();}
  else{$("menu").hidden=false;$("start").focus();}
}
window.__neonEnterCity=enterCityIntro;
if(introClickPending){introClickPending=false;enterCityIntro();}
function chooseCharacter(gender){
  playerGender=gender==="female"?"female":"male";genderChosen=true;
  if(playerGender==="female"){
    if(playerHairStyle===0) playerHairStyle=1;
    playerOutfitColor=rgb(231,91,158);playerOutfitStyle=0;equippedOutfitId=0;outfitCatalog[0].color=[...playerOutfitColor];ownedOutfits=[...new Set([...ownedOutfits,0])];
  }else if(playerOutfitStyle===0) playerOutfitColor=rgb(48,103,140);
  $("characterSelect").hidden=true;showCareerSelect();
  say(playerGender==="female"?"Kız karakter seçildi · Pembe başlangıç üstü":"Erkek karakter seçildi");
}
function chooseCareer(track){
  careerTrack=["football","volleyball","basketball","explorer"].includes(track)?track:"explorer";
  careerChosen=true;$("careerSelect").hidden=true;saveProgress(true);
  const labels={football:"Futbol",volleyball:"Voleybol",basketball:"Basketbol",explorer:"Şehir Kâşifi"};
  say(labels[careerTrack]+" kariyeri seçildi. Neon City yolculuğun başlıyor!");
  startStoryCinematic(false);
}
$("chooseMale").onclick=()=>chooseCharacter("male");
$("chooseFemale").onclick=()=>chooseCharacter("female");
$("careerFootball").onclick=()=>chooseCareer("football");
$("careerVolleyball").onclick=()=>chooseCareer("volleyball");
$("careerBasketball").onclick=()=>chooseCareer("basketball");
$("careerExplorer").onclick=()=>chooseCareer("explorer");
$("achievements").onclick=medalPanel;
$("cityClose").onclick=closePanel;
if(savedGame&&!practice) restoreCity(savedGame);
$("newGame").onclick=()=>{
  if(window.confirm("Yeni oyun açılsın mı? Oyuna başladığında eski kayıt değişecek.")){
    location.replace("./?new=1");
  }
};
$("missionNumber").innerHTML=missions.map((m,i)=>
  "<option value='"+(i+1)+"'>"+(i+1)+". "+m[0]+"</option>").join("");
$("missionNumber").value=String(practice?practiceMission+1:Math.min(20,(savedGame?.stage||0)+1));
$("practiceStart").onclick=()=>location.assign("./?practice="+Number($("missionNumber").value));
if(practice){
  $("info").textContent="Deneme görevi "+(practiceMission+1)+"/20 · Ana kayıt korunur";
  $("start").textContent="Denemeye başla";
  $("newGame").textContent="Ana oyuna dön";
  $("newGame").onclick=()=>location.assign("./");
}
window.addEventListener("pagehide",()=>saveProgress(true));

let last=performance.now(),runtimeFault=false;
function showRuntimeFault(error){
  if(runtimeFault)return;runtimeFault=true;playing=false;keys.clear();
  console.error("Neon City runtime error:",error);
  // Beklenmedik bir hata oyunu durdurursa son durum için kayıt isteğini ayrıca gönder.
  try{saveProgress(true);}catch(saveError){console.error("Neon City save after runtime error:",saveError);}
  $("menu").hidden=false;
  const detail=error&&error.message?String(error.message):"Bilinmeyen çalışma zamanı hatası";
  const stackLine=error&&error.stack?String(error.stack).split("\n").find(line=>/\.html|<anonymous>|Neon City/i.test(line))||"":"";
  const locationHint=stackLine?" · Hata yeri: "+stackLine.trim().slice(0,150):"";
  $("info").textContent="Oyun bir hata nedeniyle durdu: "+detail+locationHint+" · Kayıtların korunmaya çalışıldı. Sayfayı yenileyip tekrar deneyebilirsin.";
  $("saveStatus").textContent="Oyun hatası yakalandı; kayıtlar korunmaya çalışıldı.";
}
canvas.addEventListener("webglcontextlost",e=>{e.preventDefault();playing=false;keys.clear();say("Grafik sürücüsü yeniden başlatılıyor · Sayfayı yenile");},false);
canvas.addEventListener("webglcontextrestored",()=>location.reload(),false);
document.addEventListener("visibilitychange",()=>{last=performance.now();if(document.hidden){keys.clear();if(radioOn)stopRadio();}});
function frame(now){
  const elapsed=Math.max(0,(now-last)/1000);last=now;
  if(!document.hidden&&!runtimeFault){
    const dt=Math.min(.033,elapsed);
    try{
      if(playing&&elapsed>0){
        frameAverage+=.045*(Math.min(elapsed,.075)-frameAverage);
        if(now>qualityReviewAt){
          qualityReviewAt=now+900;
          if(frameAverage>.032) pixelQuality=Math.max(.62,Math.round((pixelQuality-.02)*100)/100);
          else if(frameAverage<.018) pixelQuality=Math.min(1.0,Math.round((pixelQuality+.02)*100)/100);
        }
        update(dt);saveTick(dt);
        render(now/1000);
      }else if(sportsMiniGame){
        // Kariyer paneli ana şehri duraklatır; mini oyun kendi animasyonunu yine de sürdürmeli.
        drawSportsMiniGame();
      }
    }catch(error){showRuntimeFault(error);}
  }
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
// ===== NEON CITY · YAŞAM SİMÜLASYONU EK PAKETİ =====
// Existing core systems (vehicle gallery, jobs, fuel, homes, cats, business,
// companion and weather) are reused. New state is stored under cityFlags.neonLife.
const neonLifeDefaults=()=>({v:1,dogOwned:false,dogName:"Boncuk",food:0,petFood:0,tickets:0,
  decor:{plant:false,bookshelf:false,wallArt:false,desk:false,secondRug:false},
  yamanBond:0,dogBond:0,jobsDone:0,festivalCount:0,marketSpent:0});
let neonLife=neonLifeDefaults(),neonDog=null,neonLifeWasPlaying=false,neonLifeTab="Özet";
let neonFestival=null,neonNextFestival=simTime+55+rand()*35,neonBondTimer=0,neonJobsSeen=jobsCompleted||0;
let neonPhotoMode=false,neonFestivalCounter=0,neonPhotoReturnToGame=false;
function neonLifeLoad(){
  const raw=cityFlags&&cityFlags.neonLife;
  let data=null;
  try{data=typeof raw==="string"?JSON.parse(raw):null;}catch(_){data=null;}
  const base=neonLifeDefaults();
  if(data&&typeof data==="object"){
    neonLife={...base,...data,decor:{...base.decor,...(data.decor&&typeof data.decor==="object"?data.decor:{})}};
  }else neonLife=base;
  neonLife.dogOwned=neonLife.dogOwned===true;
  neonLife.food=clamp(Number(neonLife.food)||0,0,99);
  neonLife.petFood=clamp(Number(neonLife.petFood)||0,0,99);
  neonLife.tickets=clamp(Number(neonLife.tickets)||0,0,99);
  neonLife.yamanBond=clamp(Number(neonLife.yamanBond)||0,0,100);
  neonLife.dogBond=clamp(Number(neonLife.dogBond)||0,0,100);
  neonLife.jobsDone=clamp(Number(neonLife.jobsDone)||0,0,9999);
  neonLife.festivalCount=clamp(Number(neonLife.festivalCount)||0,0,9999);
  neonLife.marketSpent=clamp(Number(neonLife.marketSpent)||0,0,999999);
  neonLifeEnsureDog();
}
function neonLifePersist(){
  try{
    cityFlags.neonLife=JSON.stringify(neonLife);
    saveProgress(true);
  }catch(error){console.warn("Neon Life save:",error);say("Yeni yaşam verisi kaydedilemedi");}
}
function neonLifeEnsureDog(){
  if(!neonLife.dogOwned){neonDog=null;return;}
  if(!neonDog){neonDog={x:player.x+1.8,z:player.z+1.2,a:0,phase:0,walk:0,fur:rgb(177,119,73),light:rgb(224,184,130)};}
}
function neonLifeSafeClose(){
  const root=$("lifePanel");if(root)root.hidden=true;
  if(neonLifeWasPlaying){playing=true;neonLifeWasPlaying=false;}
}
function neonLifeOpen(tab="Özet"){
  if(!playing||ending)return;
  neonLifeWasPlaying=true;playing=false;keys.clear();neonLifeTab=tab;
  const root=$("lifePanel");if(root){root.hidden=false;neonLifeRender();}
}
function neonEsc(v){return String(v??"").replace(/[&<>"']/g,ch=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[ch]));}
function neonLifeTabBar(){
  const tabs=["Özet","Ulaşım","Meslekler","Ev & Pazar","Sosyal","Takvim","Kayıtlar"];
  return tabs.map(t=>`<button type="button" data-life-tab="${t}" class="${neonLifeTab===t?"active":""}">${t}</button>`).join("");
}
function neonLifeHeader(){
  return `<div id="lifeHeader"><h2>🏙️ Neon City · Şehir Yaşamı</h2><button id="lifeClose" type="button">Kapat ✕</button></div><div id="lifeTabs">${neonLifeTabBar()}</div>`;
}
function neonLifeCard(title,body){return `<section class="lifeCard"><h3>${title}</h3>${body}</section>`;}
function neonLifeSnapshot(){
  const city=rememberCity();
  return {stage,cash:Math.round(player.cash),hp:Math.ceil(player.hp),weapon,finalCheckpoint,
    ammo:[...ammo],stash:[...stash],simTime:Math.floor(simTime),x:player.x,z:player.z,yaw:player.yaw,...city,
    revision:Date.now()};
}
function neonLifeSlots(){return window.NEON_SLOT_SAVES||{1:null,2:null,3:null};}
function neonLifeRender(){
  const content=$("lifeContent");if(!content)return;
  const tabs=neonLifeTabBar();$("lifeTabs").innerHTML=tabs;
  const cycle=lightCycle(simTime),weather=weatherAt(simTime),day=Math.floor(simTime/600)+1;
  const yamanLevel=Math.floor(neonLife.yamanBond/10)+1;
  const dogStatus=neonLife.dogOwned?`<span class="lifePill">🐕 ${neonEsc(neonLife.dogName)} yanında</span>`:"Henüz evcil hayvan sahiplenmedin.";
  let html="";
  if(neonLifeTab==="Özet"){
    html=`<div class="lifeGrid">
      ${neonLifeCard("Oyuncu",`<p><b>Bakiye:</b> ${Math.round(player.cash)} $</p><p><b>Sağlık:</b> ${Math.ceil(player.hp)} · <b>İşler:</b> ${jobsCompleted||0}</p><p><b>Toplam itibar:</b> ${repTotal()}</p>`)}
      ${neonLifeCard("Şehir",`<p><b>Gün:</b> ${day} · <b>Zaman:</b> ${cycle.night?"Akşam":"Gündüz"}</p><p><b>Hava:</b> ${weather.icon} ${weather.name} · ${weather.season}</p><p><b>Sonraki etkinlik:</b> ${neonFestival?neonEsc(neonFestival.title):"Şehirde hazırlanıyor…"}</p>`)}
      ${neonLifeCard("Yoldaş ve evcil hayvan",`<p>Yaman yakınlık seviyesi: <b>${yamanLevel}/11</b> · ${neonLife.yamanBond}/100</p><p>${dogStatus}</p><p>🐈 Şehirdeki kediler E ile sevilebilir.</p><p>Köpek yakınlığı: ${neonLife.dogBond}/100</p>`)}
      ${neonLifeCard("Hızlı erişim",`<button data-life-action="jobs">Meslek panosu</button><button data-life-action="garage">Araç galerisi / garaj</button><button data-life-action="home">Ev düzenle</button><button data-life-action="calendar">Takvim</button>`)}
    </div>`;
  }else if(neonLifeTab==="Ulaşım"){
    const c=player.car;
    html=`<div class="lifeGrid">
      ${neonLifeCard("Araç galerisi ve garaj",`<p>Satın alma, tamir, boya, jant, motor, neon ve cam filmi işlemleri.</p><button data-life-action="garage">Galeriyi / garajı aç</button><button data-life-action="park">Aracımı garaja bırak</button><button data-life-action="sell">Kullandığım aracı sat</button>`)}
      ${neonLifeCard("Yakıt ve bakım",`<p>Mevcut araç: <b>${c?neonEsc(c.kind):"Yaya"}</b> · Yakıt: ${c?Math.round(c.fuel??100)+"%":"—"}</p><p>Yakıt almak için arabanla akaryakıt istasyonuna veya tekneyle iskele pompasına git.</p><button data-life-action="fuel">Yakıt istasyonuna git / yakıt al</button>`)}
      ${neonLifeCard("Otopark ve vale",`<p>Sahip olduğun aracı garajda saklayabilir veya telefonundaki vale özelliğiyle yanına çağırabilirsin.</p><button data-life-action="garage">Garajı aç</button><button data-life-action="valet">Vale ile araç çağır · 50 $</button>`)}
      ${neonLifeCard("Fotoğraf modu",`<p>HUD gizlenir; şehir manzarasını temiz şekilde görüntüleyebilirsin.</p><button data-life-action="photo">Fotoğraf modunu aç · F8</button><button data-life-action="capture">PNG fotoğraf çek · F9</button>`)}
    </div>`;
  }else if(neonLifeTab==="Meslekler"){
    html=`<div class="lifeGrid">
      ${neonLifeCard("Taksi şoförlüğü",`<p>Yolcuları şehir içindeki duraklara ulaştır. Ödül: 310 $.</p><button data-life-action="taxi">Taksi görevini başlat</button>`)}
      ${neonLifeCard("Kurye",`<p>Paketleri teslim et. Ödül: 210 $.</p><button data-life-action="cargo">Kurye görevini başlat</button>`)}
      ${neonLifeCard("Otobüs şoförlüğü",`<p>Otobüs veya minibüsle yolcu rotasını tamamla. Ödül: 430 $.</p><button data-life-action="bus">Otobüs görevini başlat</button>`)}
      ${neonLifeCard("Diğer işler",`<p>İtfaiye, ambulans, liman teslimatı, eskort, ralli ve hava turu görevleri.</p><button data-life-action="jobs">Tüm meslekleri gör</button>`)}
      ${neonLifeCard("İtibar ve işletme",`<p>${hoods.map(d=>`${d}: ${cityFlags["rep"+d]||0}`).join(" · ")}</p><p>Kafe işletmesi, banka ve mülk gelirleri mevcut sistemlerle çalışır.</p><button data-life-action="phone">Telefonu aç</button>`)}
    </div>`;
  }else if(neonLifeTab==="Ev & Pazar"){
    const decorRows=[
      ["plant","Salon bitkisi",95,"🌿"],["bookshelf","Kitaplık",180,"📚"],["wallArt","Duvar tablosu",125,"🖼️"],
      ["desk","Çalışma masası",210,"🪑"],["secondRug","Desenli halı",110,"🧶"]
    ];
    html=`<div class="lifeGrid">
      ${neonLifeCard("Evini düzenle",`<p>Yeni eşyalar sahip olduğun başlangıç evinde veya mülklerinde görünür.</p><button data-life-action="home">Ev / mülk ekranı</button><p>${decorRows.map(([k,n,p,ic])=>`${ic} ${n}: ${neonLife.decor[k]?"Satın alındı":p+" $"}`).join("<br>")}</p>${decorRows.map(([k,n,p])=>`<button data-life-decor="${k}" ${neonLife.decor[k]?"disabled":""}>${n} · ${p} $</button>`).join("")}`)}
      ${neonLifeCard("Sokak pazarı",`<p>Yiyecek, evcil hayvan maması ve şehir festivali bileti al.</p><p>Atıştırmalık: ${neonLife.food} · Mama: ${neonLife.petFood} · Bilet: ${neonLife.tickets}</p><button data-life-buy="food">Atıştırmalık · 25 $</button><button data-life-buy="petFood">Köpek maması · 18 $</button><button data-life-buy="ticket">Festival bileti · 60 $</button><button data-life-action="eat" ${neonLife.food<=0?"disabled":""}>Atıştırmalık ye (+25 sağlık)</button>`)}
      ${neonLifeCard("İşletmeler",`<p>Kafe ve banka işletmesi ile var olan pasif gelir sistemini kullan.</p><button data-life-action="phone">Telefon / işletmeler</button><button data-life-action="bank">Banka paneli</button>`)}
    </div>`;
  }else if(neonLifeTab==="Sosyal"){
    html=`<div class="lifeGrid">
      ${neonLifeCard("Yaman ile dostluk",`<p>Yaman yakınlık seviyesi: <b>${yamanLevel}/11</b> (${neonLife.yamanBond}/100)</p><p>Yaman yanındayken birlikte dolaşarak dostluk seviyeni artır.</p><button data-life-action="yaman">Yaman'ın yoldaş menüsü</button><button data-life-action="callYaman">Yaman'ı yanıma çağır</button><button data-life-action="wardrobe">Karakter dolabı</button>`)}
      ${neonLifeCard("Evcil köpek",`<p>${dogStatus}</p><p>Bir köpek sahiplenmek 280 $ tutar. E tuşuyla yanında dururken sevebilirsin.</p>${neonLife.dogOwned?`<button data-life-action="petDog">Köpeğimi sev</button><button data-life-action="feedDog" ${neonLife.petFood<=0?"disabled":""}>Mama ver</button>`:`<button data-life-action="adoptDog">Boncuk'u sahiplen · 280 $</button>`}`)}
      ${neonLifeCard("Şehir hayvanları",`<p>Şehirde kediler zaten dolaşıyor. Yakınlarındayken E tuşuyla sevebilirsin. Sahiplendiğin köpek de seni yürüyerek takip eder.</p><span class="lifePill">🐈 Kediler</span><span class="lifePill">🐕 Köpek</span>`)}
    </div>`;
  }else if(neonLifeTab==="Takvim"){
    const remaining=neonFestival?Math.max(0,Math.ceil(neonFestival.expires-simTime)):Math.max(0,Math.ceil(neonNextFestival-simTime));
    html=`<div class="lifeGrid">
      ${neonLifeCard("Şehir takvimi",`<p><b>Neon City · Gün ${day}</b></p><p>${cycle.night?"Akşam":"Gündüz"} · ${weather.season} · ${weather.icon} ${weather.name}</p><p>Gün döngüsü her 600 oyun saniyesinde yenilenir.</p>`)}
      ${neonLifeCard("Etkinlik takvimi",`<p>${neonFestival?`Şu an: <b>${neonEsc(neonFestival.title)}</b><br>${neonEsc(neonFestival.label)} noktasına git ve J'ye bas.`:"Yeni şehir festivali hazırlanıyor."}</p><p>${neonFestival?"Bitiş":"Başlangıç"} için yaklaşık ${remaining} oyun saniyesi.</p><p>Tamamlanan festival: ${neonLife.festivalCount}</p>`)}
      ${neonLifeCard("Şehir itibarı",`<p>${hoods.map(d=>`<b>${d}:</b> ${cityFlags["rep"+d]||0}`).join("<br>")}</p><p>Toplam itibar: <b>${repTotal()}</b></p>`)}
      ${neonLifeCard("Başarımlar",`<p>Mevcut başarımlar ve ilerleme listesi.</p><button data-life-action="achievements">Başarımları aç</button><button data-life-action="missions">Görev defteri</button>`)}
    </div>`;
  }else if(neonLifeTab==="Kayıtlar"){
    const slots=neonLifeSlots();
    html=`<p>Üç ayrı kayıt yuvası bu bilgisayardaki Neon City klasöründe saklanır. Ana otomatik kayıt dosyası ayrıca korunur.</p>`+
      [1,2,3].map(n=>{const d=slots[n];return `<div class="lifeSlot"><div><b>Kayıt yuvası ${n}</b><small>${d?`Gün ${Math.floor((d.simTime||0)/600)+1} · Görev ${Math.min(20,(d.stage||0)+1)} · ${Math.round(d.cash||0)} $`:"Boş yuva"}</small></div><button data-life-slot-save="${n}">Buraya kaydet</button><button data-life-slot-load="${n}" ${d?"":"disabled"}>Yükle</button></div>`;}).join("")+
      `<p><small>Kayıt yüklemek mevcut oyun durumunu seçilen yuvanın durumuyla değiştirir.</small></p>`;
  }
  content.innerHTML=html;
}
function neonLifeAction(action){
  if(action==="garage"){neonLifeSafeClose();garagePanel();}
  else if(action==="wardrobe"){neonLifeSafeClose();clothingPanel();}
  else if(action==="jobs"){neonLifeSafeClose();sidePanel();}
  else if(action==="taxi"||action==="cargo"||action==="bus"){
    neonLifeSafeClose();startSide(action);neonLife.jobsDone=clamp(neonLife.jobsDone,0,9999);
  }
  else if(action==="home"){neonLifeSafeClose();starterHomePanel();}
  else if(action==="fuel"){
    if(player.car&& (dist(player,gasStationSpot)<8||(player.car.watercraft&&ferryDocks.some(d=>dist(player,d)<7)))){neonLifeSafeClose();fuelStationPanel();}
    else{neonLifeSafeClose();say("Yakıt almak için aracınla Neon Akaryakıt'a veya iskele pompasına git");openAtlas();}
  }
  else if(action==="park"){
    if(player.car){neonLifeSafeClose();parkOwned();}
    else say("Garaja bırakmak için önce sahip olduğun bir araca bin");
  }
  else if(action==="sell"){
    const car=player.car,kind=car&&car.registered;
    if(!car||!kind||collection[kind]===undefined){say("Satmak için sahip olduğun kayıtlı bir aracın içinde olmalısın");return;}
    const price=Math.max(100,Math.round((carCatalog[kind]?.price||700)*.48));
    leaveCar();const index=cars.indexOf(car);if(index>=0)cars.splice(index,1);
    player.cash+=price;delete collection[kind];delete customCars[kind];delete customPaints[kind];saveProgress(true);say(kind+" satıldı · +"+price+" $");neonLifeRender();
  }
  else if(action==="valet"){neonLifeSafeClose();phonePanel();}
  else if(action==="phone"){neonLifeSafeClose();phonePanel();}
  else if(action==="bank"){neonLifeSafeClose();bankPanel();}
  else if(action==="yaman"){neonLifeSafeClose();yamanPanel();}
  else if(action==="callYaman"){
    if(!yaman.hp||yaman.isFallen){say("Yaman artık geri dönemeyecek");return;}
    yaman.x=player.x-1.2;yaman.z=player.z+1.2;setStreet(yaman,undefined);yaman.companionMode="follow";yaman.waitPoint=null;saveProgress(true);say("Yaman yanına geldi");neonLifeRender();
  }
  else if(action==="adoptDog"){
    if(neonLife.dogOwned){say("Boncuk zaten seninle");return;}
    if(player.cash<280){say("Köpek sahiplenmek için 280 $ gerekiyor");return;}
    player.cash-=280;neonLife.dogOwned=true;neonLife.dogName="Boncuk";neonLifeEnsureDog();neonLifePersist();say("Boncuk'u sahiplendin! E ile sevebilirsin.");neonLifeRender();
  }
  else if(action==="petDog"){
    if(!neonDog){say("Önce bir köpek sahiplen");return;}
    neonDog.phase+=1;neonLife.dogBond=clamp(neonLife.dogBond+1,0,100);neonLifePersist();say("🐕 Boncuk kuyruğunu sallıyor!");sound(430,620,.12,.025);neonLifeRender();
  }
  else if(action==="feedDog"){
    if(!neonDog||neonLife.petFood<=0){say("Köpek maması yok");return;}
    neonLife.petFood--;neonLife.dogBond=clamp(neonLife.dogBond+5,0,100);neonLifePersist();say("Boncuk mamasını yedi · Yakınlık arttı");neonLifeRender();
  }
  else if(action==="eat"){
    if(neonLife.food<=0)return;
    neonLife.food--;player.hp=Math.min(healthLimit(),player.hp+25);neonLifePersist();say("Atıştırmalık yedin · +25 sağlık");neonLifeRender();
  }
  else if(action==="photo") neonPhotoToggle(true);
  else if(action==="capture") neonPhotoCapture();
  else if(action==="calendar"){neonLifeTab="Takvim";neonLifeRender();}
  else if(action==="achievements"){neonLifeSafeClose();medalPanel();}
  else if(action==="missions"){neonLifeSafeClose();openMissionPanel();}
}
function neonLifeBuy(kind){
  const items={food:{price:25,label:"Atıştırmalık"},petFood:{price:18,label:"Köpek maması"},ticket:{price:60,label:"Festival bileti"}};
  const item=items[kind];if(!item)return;
  if(player.cash<item.price){say("Bakiye yetersiz");return;}
  player.cash-=item.price;neonLife[kind]=clamp((Number(neonLife[kind])||0)+1,0,99);
  neonLife.marketSpent+=item.price;neonLifePersist();say(item.label+" satın alındı");neonLifeRender();
}
function neonLifeBuyDecor(key){
  const prices={plant:95,bookshelf:180,wallArt:125,desk:210,secondRug:110};
  const names={plant:"Salon bitkisi",bookshelf:"Kitaplık",wallArt:"Duvar tablosu",desk:"Çalışma masası",secondRug:"Desenli halı"};
  if(!(key in prices)||neonLife.decor[key])return;
  if(player.cash<prices[key]){say(names[key]+" için "+prices[key]+" $ gerekiyor");return;}
  player.cash-=prices[key];neonLife.decor[key]=true;neonLifePersist();say(names[key]+" evine eklendi");neonLifeRender();
}
function neonLifeSaveSlot(number){
  const snapshot=neonLifeSnapshot();
  fetch(`./slot${number}/save`,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(snapshot),keepalive:true})
    .then(response=>{if(!response.ok)throw Error("HTTP "+response.status);window.NEON_SLOT_SAVES=neonLifeSlots();window.NEON_SLOT_SAVES[number]=snapshot;say("Kayıt yuvası "+number+" kaydedildi");neonLifeRender();})
    .catch(()=>say("Kayıt yuvası kaydedilemedi · Thonny'deki oyunun açık olduğundan emin ol"));
}
function neonLifeLoadSlot(number){
  const snapshot=neonLifeSlots()[number];if(!snapshot){say("Bu kayıt yuvası boş");return;}
  try{
    restoreCity(snapshot);
    stage=clamp(Number(snapshot.stage)||0,0,missions.length);
    simTime=clamp(Number(snapshot.simTime)||0,0,31536000);
    propertyIncomeCycle=Math.floor(simTime/120);
    const point=missionCheckpoint(stage);missionStart={x:point.x,z:point.z,yaw:0};
    finalCheckpoint=stage===19&&snapshot.finalCheckpoint===2?2:0;
    if(stage<missions.length)restartMission();
    if(player.car)leaveCar();
    player.car=null;player.plane=null;
    weapon=clamp(Number(snapshot.weapon)||0,0,5);
    if(Array.isArray(snapshot.ammo)&&snapshot.ammo.length===ammo.length)ammo=snapshot.ammo.map(v=>clamp(Number(v)||0,0,999));
    if(Array.isArray(snapshot.stash)&&snapshot.stash.length===stash.length)stash=snapshot.stash.map(v=>clamp(Number(v)||0,0,999));
    Object.assign(player,{x:clamp(Number(snapshot.x)||home.x,-450,450),z:clamp(Number(snapshot.z)||home.z,-450,450),yaw:Number.isFinite(Number(snapshot.yaw))?Number(snapshot.yaw):0,
      cash:clamp(Number(snapshot.cash)||0,0,9999999),hp:clamp(Number(snapshot.hp)||healthLimit(),1,healthLimit())});
    setStreet(player,undefined);neonLifeLoad();neonLifeSafeClose();saveProgress(true);say("Kayıt yuvası "+number+" yüklendi");
  }catch(error){console.error(error);say("Bu kayıt yüklenemedi");}
}
function neonPhotoToggle(forceOn=null){
  const next=forceOn===null?!neonPhotoMode:Boolean(forceOn);
  if(next&&!neonPhotoMode)neonPhotoReturnToGame=playing||neonLifeWasPlaying;
  neonPhotoMode=next;
  document.body.classList.toggle("neon-photo",neonPhotoMode);
  if(neonPhotoMode){if($("lifePanel"))$("lifePanel").hidden=true;neonLifeWasPlaying=false;playing=false;keys.clear();say("Fotoğraf modu · F9 ile PNG kaydet · F8 ile çık");}
  else{if(neonPhotoReturnToGame){playing=true;neonPhotoReturnToGame=false;}say("Fotoğraf modundan çıkıldı");}
}
function neonPhotoCapture(){
  try{
    render(performance.now()/1000);
    const link=document.createElement("a");link.download="Neon_City_Fotograf_"+new Date().toISOString().replace(/[:.]/g,"-")+".png";
    link.href=canvas.toDataURL("image/png");document.body.appendChild(link);link.click();link.remove();say("Fotoğraf kaydedildi");
  }catch(error){console.warn("Photo capture:",error);say("Fotoğraf alınamadı · Tarayıcı WebGL görüntüsünü dışa aktaramadı");}
}
function neonLifeFestivalRemove(){
  if(!neonFestival)return;
  for(const actor of neonFestival.actors||[]){const index=people.indexOf(actor);if(index>=0)people.splice(index,1);}
  neonFestival=null;
}
function neonLifeFestivalTick(){
  if(neonFestival&&simTime>neonFestival.expires){neonLifeFestivalRemove();neonNextFestival=simTime+65+rand()*75;}
  if(neonFestival||simTime<neonNextFestival)return;
  const choices=streetEventPoints().filter(p=>clear(p.x,p.z,1)&&dist(player,p)>24);
  if(!choices.length){neonNextFestival=simTime+18;return;}
  const point=choices[Math.floor(rand()*choices.length)],themes=[
    {title:"Sahil Müzik Buluşması",reward:155,label:"Marina sahilinde"},
    {title:"Şehir Parkı Piknik Günü",reward:125,label:"Şehir Parkı'nda"},
    {title:"Neon Sokak Pazarı",reward:135,label:"Mahalle meydanında"},
    {title:"Stadyum Taraftar Şenliği",reward:170,label:"Stadyum meydanında"},
    {title:"Orman Doğa Günü",reward:145,label:"Şehir Ormanı'nda"}
  ];
  const theme=themes[Math.floor(rand()*themes.length)],actors=[];
  for(let i=0;i<4;i++){
    const actor=npc(point.x+(i-1.5)*1.25,point.z+2+(i%2)*.75,"civilian",rand()*9);
    actor.stationary=true;actor.activity="chat";actor.job="Şehir festivali ziyaretçisi";
    actor.outfitColor=[rgb(73,145,175),rgb(188,103,115),rgb(94,143,93),rgb(181,148,78)][i];
    people.push(actor);actors.push(actor);
  }
  neonFestival={...point,...theme,actors,expires:simTime+110};
  say("🎉 "+theme.title+" başladı · "+theme.label+" J ile katıl");
}
function neonLifeFestivalComplete(){
  if(!neonFestival)return false;
  const event=neonFestival;
  for(const actor of event.actors||[]){const index=people.indexOf(actor);if(index>=0)people.splice(index,1);}
  neonFestival=null;neonNextFestival=simTime+100+rand()*90;
  const ticketBonus=neonLife.tickets>0?(neonLife.tickets--,60):0;
  player.cash+=event.reward+ticketBonus;neonLife.festivalCount++;neonLifePersist();
  earn(5);say(event.title+" tamamlandı · +"+(event.reward+ticketBonus)+" $ ve itibar kazandın"+(ticketBonus?" · Bilet bonusu":""));
  return true;
}
function neonLifeTick(dt){
  if(!playing||ending)return;
  neonLifeFestivalTick();
  neonLifeEnsureDog();
  if(neonDog&&!player.car&&!player.plane&&!transit&&!metroLevel){
    const tx=player.x-Math.sin(player.yaw)*2.0+1.1,tz=player.z-Math.cos(player.yaw)*2.0;
    const dx=tx-neonDog.x,dz=tz-neonDog.z,d=Math.hypot(dx,dz);
    if(d>1.35){
      const step=Math.min(1,dt*(d>8?3.5:2.2)),nx=neonDog.x+dx*step,nz=neonDog.z+dz*step;
      if(clear(nx,nz,.42)){neonDog.x=nx;neonDog.z=nz;}
      else if(clear(nx,neonDog.z,.42))neonDog.x=nx;
      else if(clear(neonDog.x,nz,.42))neonDog.z=nz;
      neonDog.a=Math.atan2(dx,dz);neonDog.walk+=dt*d;
    }
    neonDog.phase+=dt;
  }
  if(!player.car&&!player.plane&&yaman.hp>0&&dist(yaman,player)<18&&(yaman.companionMode||"follow")==="follow"){
    neonBondTimer+=dt;
    if(neonBondTimer>=18){neonBondTimer=0;if(neonLife.yamanBond<100){neonLife.yamanBond++;if(neonLife.yamanBond%5===0){neonLifePersist();say("Yaman ile dostluğun arttı · Seviye "+(Math.floor(neonLife.yamanBond/10)+1));}}}
  }else neonBondTimer=0;
  if((jobsCompleted||0)>neonJobsSeen){neonLife.jobsDone+=Math.max(0,(jobsCompleted||0)-neonJobsSeen);neonJobsSeen=jobsCompleted||0;neonLifePersist();}
}
function neonLifeDrawDecor(dst){
  const nearStarter=dist(player,starterHome)<26;
  const property=homeProperties.find(p=>dist(player,p)<24&&ownedHomes.includes(p.id));
  if(!nearStarter&&!property)return;
  const spot=nearStarter?{x:starterHome.x,z:starterHome.front+7.4}:property;
  if(neonLife.decor.secondRug) plane(dst,spot.x-.2,spot.z+.2,2.45,1.85,.035,rgb(143,81,107),8);
  if(neonLife.decor.plant){
    box(dst,spot.x-2.45,.30,spot.z+1.5,.62,.58,.62,rgb(160,102,62),8);
    box(dst,spot.x-2.45,.95,spot.z+1.5,.16,.95,.16,rgb(79,116,67));
    oval(dst,spot.x-2.45,.95,spot.z+1.5,.60,.64,.55,rgb(68,133,79),0);
  }
  if(neonLife.decor.bookshelf){
    box(dst,spot.x+2.45,1.10,spot.z-1.35,.42,2.1,1.35,rgb(112,76,48),8);
    for(let i=0;i<5;i++)box(dst,spot.x+2.45,0.36+i*.36,spot.z-1.35,.31,.22,1.05,[rgb(177,77,65),rgb(61,113,155),rgb(203,163,79),rgb(75,132,91),rgb(145,100,162)][i],1);
  }
  if(neonLife.decor.wallArt){
    box(dst,spot.x-1.6,1.75,spot.z-2.05,.95,.78,.07,rgb(177,133,76),8);
    box(dst,spot.x-1.6,1.75,spot.z-2.0,.78,.61,.035,rgb(68,137,153),3);
  }
  if(neonLife.decor.desk){
    box(dst,spot.x+2.2,.76,spot.z+2.05,1.55,.14,.85,rgb(125,88,58),8);
    for(const dx of [-.62,.62])box(dst,spot.x+2.2+dx,.38,spot.z+2.05,.10,.75,.10,steel);
    box(dst,spot.x+2.2,.94,spot.z+2.05,.65,.07,.45,rgb(48,62,75),3);
  }
}
function neonLifeDogMesh(dst,dog,t){
  const bob=Math.sin(t*5+dog.phase)*.035,x=dog.x,z=dog.z,a=dog.a;
  const fur=dog.fur,light=dog.light;
  oval(dst,x,.36+bob,z,.48,.30,.67,fur,a);
  oval(dst,x+Math.sin(a)*.46,.47+bob,z+Math.cos(a)*.46,.30,.29,.34,light,a);
  oval(dst,x+Math.sin(a)*.64,.38+bob,z+Math.cos(a)*.64,.19,.11,.21,light,a);
  for(const side of [-1,1]){
    box(dst,x+Math.sin(a)*.34+side*.18,.68+bob,z+Math.cos(a)*.34,.14,.33,.14,fur,1,a);
    box(dst,x+side*.22,.16,z+side*.22,.13,.30,.14,fur,1,a);
  }
  oval(dst,x-Math.sin(a)*.47,.44,z-Math.cos(a)*.47,.11,.13,.37,fur,a-0.5);
  oval(dst,x+Math.sin(a)*.78,.42+bob,z+Math.cos(a)*.78,.045,.045,.045,rgb(32,30,27),0);
}
function neonLifeInstall(){
  const toggle=document.createElement("button");toggle.id="lifeToggle";toggle.type="button";toggle.textContent="🏙️ Şehir Yaşamı · F6";toggle.hidden=true;document.body.appendChild(toggle);
  const root=document.createElement("section");root.id="lifePanel";root.hidden=true;root.setAttribute("aria-label","Neon City Şehir Yaşamı");
  root.innerHTML=`<article>${neonLifeHeader()}<div id="lifeContent"></div></article>`;document.body.appendChild(root);
  toggle.addEventListener("click",()=>neonLifeOpen());
  root.addEventListener("click",event=>{
    const tab=event.target.closest("[data-life-tab]");if(tab){neonLifeTab=tab.dataset.lifeTab;neonLifeRender();return;}
    if(event.target.id==="lifeClose"){neonLifeSafeClose();return;}
    const action=event.target.closest("[data-life-action]");if(action){neonLifeAction(action.dataset.lifeAction);return;}
    const buy=event.target.closest("[data-life-buy]");if(buy){neonLifeBuy(buy.dataset.lifeBuy);return;}
    const decor=event.target.closest("[data-life-decor]");if(decor){neonLifeBuyDecor(decor.dataset.lifeDecor);return;}
    const save=event.target.closest("[data-life-slot-save]");if(save){neonLifeSaveSlot(Number(save.dataset.lifeSlotSave));return;}
    const load=event.target.closest("[data-life-slot-load]");if(load){neonLifeLoadSlot(Number(load.dataset.lifeSlotLoad));return;}
  });
  document.addEventListener("keydown",event=>{
    if(event.code==="Escape"&&!root.hidden){event.preventDefault();event.stopImmediatePropagation();neonLifeSafeClose();}
  },true);
  document.addEventListener("keydown",event=>{
    if(event.repeat)return;
    if(event.code==="F6"&&playing){event.preventDefault();event.stopImmediatePropagation();neonLifeOpen();return;}
    if(event.code==="F8"){event.preventDefault();event.stopImmediatePropagation();neonPhotoToggle();return;}
    if(event.code==="F9"&&neonPhotoMode){event.preventDefault();event.stopImmediatePropagation();neonPhotoCapture();return;}
    if(event.code==="KeyE"&&playing&&neonDog&&dist(neonDog,player)<2.6){
      event.preventDefault();event.stopImmediatePropagation();neonDog.phase+=1;neonLife.dogBond=clamp(neonLife.dogBond+1,0,100);neonLifePersist();say("🐕 Boncuk'u sevdin · Kuyruğunu sallıyor");sound(430,620,.12,.025);return;
    }
    if(event.code==="KeyJ"&&playing&&neonFestival&&!player.car&&!player.plane&&dist(player,neonFestival)<6){
      event.preventDefault();event.stopImmediatePropagation();neonLifeFestivalComplete();return;
    }
  },true);
  const baseUpdate=update;update=function(dt){baseUpdate(dt);neonLifeTick(dt);};
  const baseDrawHomeDecor=drawHomeDecor;drawHomeDecor=function(dst){baseDrawHomeDecor(dst);neonLifeDrawDecor(dst);};
  const baseRestoreCity=restoreCity;restoreCity=function(data){baseRestoreCity(data);neonLifeLoad();};
  const baseRestoreProgress=restoreProgress;restoreProgress=function(){baseRestoreProgress();neonLifeLoad();};
  const checkToggle=()=>{toggle.hidden=!playing||neonPhotoMode;};
  setInterval(checkToggle,250);
  neonLifeLoad();
}
// Replace the render function's actor pass only by adding one lightweight pet mesh.
// This marker is replaced by the build script before shipping.
neonLifeInstall();
// ===== NEON CITY · KEŞİF, KARİYER VE EĞLENCE PAKETİ =====
const neonWorldDefaults=()=>({v:1,xp:0,level:1,skillPoints:0,
  skills:{driving:0,sport:0,trade:0,explore:0},
  companies:{taxi:false,courier:false,transit:false},
  league:{football:0,basketball:0,volleyball:0,matches:0},
  fishWeek:-1,fishWeekStart:0,fishWeekBest:0,fishAwardWeek:-1,fishSeen:0,
  development:0,discovered:[],relics:[],rentalUntil:0,rentalKind:"",rentalId:0,
  lastIncomeDay:0,lastJobCount:0,lastEmergencyAt:0});
let neonWorld=neonWorldDefaults(),neonWorldEvent=null,neonWorldNextEvent=simTime+42;
let neonBowling=null,neonArcade=null,neonWorldLastDay=0,neonWorldLastFish=0;
const neonWorldRelics=[
  {id:"caveCrystal",x:caveSpot.x+3.8,z:caveSpot.z-4.0,label:"Mağara Kristali",reward:90},
  {id:"forestBadge",x:forestSpot.x-38,z:forestSpot.z-32,label:"Eski Orman Rozeti",reward:110},
  {id:"islandPhoto",x:islandSpot.x+10,z:islandSpot.z+7,label:"Fenerin Eski Fotoğrafı",reward:140}
];
function neonWorldLoad(){
  let saved=null;
  try{saved=JSON.parse(cityFlags?.neonWorld||"null");}catch(_){saved=null;}
  const base=neonWorldDefaults();
  neonWorld={...base,...(saved&&typeof saved==="object"?saved:{}),
    skills:{...base.skills,...(saved?.skills&&typeof saved.skills==="object"?saved.skills:{})},
    companies:{...base.companies,...(saved?.companies&&typeof saved.companies==="object"?saved.companies:{})},
    league:{...base.league,...(saved?.league&&typeof saved.league==="object"?saved.league:{})},
    discovered:Array.isArray(saved?.discovered)?[...new Set(saved.discovered.filter(v=>["island","cave","ruins","coral"].includes(v)))]:[],
    relics:Array.isArray(saved?.relics)?[...new Set(saved.relics.filter(v=>["caveCrystal","forestBadge","islandPhoto"].includes(v)))]:[]};
  neonWorld.xp=clamp(Number(neonWorld.xp)||0,0,9999999);
  neonWorld.level=clamp(Math.floor(Number(neonWorld.level)||1),1,100);
  neonWorld.skillPoints=clamp(Math.floor(Number(neonWorld.skillPoints)||0),0,999);
  for(const k of Object.keys(base.skills)) neonWorld.skills[k]=clamp(Math.floor(Number(neonWorld.skills[k])||0),0,5);
  for(const k of Object.keys(base.league)) neonWorld.league[k]=clamp(Math.floor(Number(neonWorld.league[k])||0),0,999999);
  neonWorld.development=clamp(Math.floor(Number(neonWorld.development)||0),0,3);
  neonWorld.fishWeek=clamp(Math.floor(Number(neonWorld.fishWeek)||-1),-1,999999);
  neonWorld.fishWeekStart=clamp(Math.floor(Number(neonWorld.fishWeekStart)||0),0,999999);
  neonWorld.fishWeekBest=clamp(Math.floor(Number(neonWorld.fishWeekBest)||0),0,999999);
  neonWorld.fishAwardWeek=clamp(Math.floor(Number(neonWorld.fishAwardWeek)||-1),-1,999999);
  neonWorld.fishSeen=clamp(Math.floor(Number(neonWorld.fishSeen)||0),0,999999);
  neonWorld.rentalUntil=clamp(Number(neonWorld.rentalUntil)||0,0,31536000);
  neonWorld.rentalKind=["sedan","sport","insignia"].includes(neonWorld.rentalKind)?neonWorld.rentalKind:"";
  neonWorld.rentalId=clamp(Math.floor(Number(neonWorld.rentalId)||0),0,9999999);
  neonWorld.lastIncomeDay=clamp(Math.floor(Number(neonWorld.lastIncomeDay)||0),0,999999);
  neonWorld.lastJobCount=clamp(Math.floor(Number(neonWorld.lastJobCount)||0),0,999999);
  neonWorldLastDay=Math.floor(simTime/600);
  neonWorldLastFish=Number(cityFlags.fishCaught)||0;
}
function neonWorldPersist(){
  try{cityFlags.neonWorld=JSON.stringify(neonWorld);saveProgress(true);}
  catch(error){console.warn("Neon City world save",error);say("Kariyer verisi kaydedilemedi");}
}
function neonWorldXpNeeded(){return 100+(neonWorld.level-1)*65;}
function neonWorldAddXP(amount,reason="Deneyim kazandın"){
  const n=clamp(Math.floor(Number(amount)||0),0,5000);if(!n)return;
  neonWorld.xp+=n;let leveled=false;
  while(neonWorld.level<100&&neonWorld.xp>=neonWorldXpNeeded()){
    neonWorld.xp-=neonWorldXpNeeded();neonWorld.level++;neonWorld.skillPoints++;
    leveled=true;
  }
  neonWorldPersist();
  say(reason+" · +"+n+" XP"+(leveled?" · Seviye "+neonWorld.level+"! Yetenek puanı +1":""));
}
function neonWorldMarketFactor(){
  const day=Math.floor(simTime/600);
  return .92+.16*(.5+.5*Math.sin(day*1.73+.45));
}
function neonWorldSkillPrice(base){return Math.max(1,Math.round(base*neonWorldMarketFactor()*(1-neonWorld.skills.trade*.035)));}
function neonWorldUpgradeSkill(key){
  if(!(key in neonWorld.skills)||neonWorld.skills[key]>=5)return;
  if(neonWorld.skillPoints<1){say("Yetenek geliştirmek için seviye atlayıp puan kazan");return;}
  neonWorld.skillPoints--;neonWorld.skills[key]++;
  neonWorldPersist();say(({driving:"Sürüş",sport:"Spor",trade:"Ticaret",explore:"Keşif"}[key])+" yeteneği seviye "+neonWorld.skills[key]+" oldu");
  neonLifeRender();
}
function neonWorldBuyCompany(key){
  const catalog={taxi:{name:"Neon Taksi Şirketi",price:1900},courier:{name:"Neon Kurye Ağı",price:1450},transit:{name:"Neon Ulaşım A.Ş.",price:3200}};
  const item=catalog[key];if(!item||neonWorld.companies[key])return;
  const cost=neonWorldSkillPrice(item.price);
  if(!pay(cost)){say(item.name+" için "+cost+" $ gerekiyor");return;}
  neonWorld.companies[key]=true;neonWorldPersist();neonWorldAddXP(45,item.name+" kuruldu");neonLifeRender();
}
function neonWorldRentVehicle(kind){
  if(!["sedan","sport","insignia"].includes(kind))return;
  if(player.car||player.plane){say("Araç kiralamadan önce mevcut aracından in");return;}
  if(neonWorld.rentalUntil>simTime){say("Zaten kiralık bir aracın var");return;}
  const cost=neonWorldSkillPrice(kind==="sport"?260:kind==="insignia"?220:150);
  if(!pay(cost)){say("Kiralama için "+cost+" $ gerekiyor");return;}
  const slot={x:parking.x+7.2,z:parking.z+4.8};
  const rental=vehicle(slot.x,slot.z,Math.PI/2,24,null,0,kind);
  rental.rental=true;rental.name="Kiralık "+(kind==="insignia"?"Opel Insignia":kind==="sport"?"Spor Sedan":"Şehir Sedanı");
  rental.color=kind==="sport"?rgb(50,129,188):kind==="insignia"?rgb(192,198,205):rgb(70,150,126);
  rental.hp=vehicleLimits[kind]||100;rental.fuel=100;rental.rentalId=++neonWorld.rentalId;
  cars.push(rental);neonWorld.rentalKind=kind;neonWorld.rentalUntil=simTime+180;
  neonWorldPersist();say(rental.name+" kiralandı · 180 oyun saniyesi · Otoparkta seni bekliyor");neonLifeRender();
}
function neonWorldEventCreate(){
  const points=[{x:park.x,z:park.z,label:"Şehir Parkı"},{x:marinaSpot.x,z:marinaSpot.z,label:"Yat Limanı"},
    {x:universitySpot.x,z:universitySpot.z,label:"Üniversite"},{x:picnicSpot.x,z:picnicSpot.z,label:"Çamlık"},
    {x:stadiumSpot.x,z:stadiumSpot.z,label:"Stadyum"},{x:gasStationSpot.x,z:gasStationSpot.z,label:"Akaryakıt"}];
  const choices=points.filter(p=>dist(player,p)>18&&clear(p.x,p.z,1));
  if(!choices.length){neonWorldNextEvent=simTime+20;return;}
  const point=choices[Math.floor(rand()*choices.length)];
  const kinds=[
    {title:"Yolda kalan sürücü",detail:"Yakındaki sürücüye yol yardımında bulun.",reward:125,xp:30},
    {title:"Arızalı sokak lambası",detail:"Bakım ekibine destek ol ve çevreyi aydınlat.",reward:105,xp:25},
    {title:"Kayıp teslimat paketi",detail:"Paketi işaretli noktadan görevliye ulaştır.",reward:145,xp:35},
    {title:"Parkta çevre temizliği",detail:"Parktaki etkinlik alanını düzenlemeye yardım et.",reward:95,xp:25},
    {title:"Duman ihbarı",detail:"İtfaiyeye konum bildir; ekip olay yerine yönlendirilecek.",reward:165,xp:40,response:"fire"},
    {title:"Yol kenarı sağlık çağrısı",detail:"Ambulansa konum bildir; sağlık ekibi olay yerine yönlendirilecek.",reward:175,xp:45,response:"ambulance"}
  ];
  const event=kinds[Math.floor(rand()*kinds.length)];
  neonWorldEvent={...point,...event,expires:simTime+125};
  say("Şehir olayı: "+event.title+" · "+point.label+" · J ile yardım et");
}
function neonWorldFinishEvent(){
  if(!neonWorldEvent)return;
  const event=neonWorldEvent;neonWorldEvent=null;neonWorldNextEvent=simTime+105+rand()*65;
  if(event.response){
    const origin=event.response==="fire"?fireStation:hospital;
    dispatch({x:origin.x,z:origin.z},{x:event.x,z:event.z,hp:0},event.response==="fire");
  }
  player.cash+=event.reward;earn(3);neonWorldAddXP(event.xp,event.title+" tamamlandı");
}
function neonWorldTick(dt){
  if(!playing||ending)return;
  const day=Math.floor(simTime/600);
  if(day>neonWorldLastDay){
    neonWorldLastDay=day;
    const income=(neonWorld.companies.taxi?95:0)+(neonWorld.companies.courier?75:0)+(neonWorld.companies.transit?145:0);
    if(income){player.cash+=income;saveProgress(true);say("Şirketlerin günlük geliri · +"+income+" $");}
  }
  if(neonWorldEvent&&simTime>neonWorldEvent.expires){neonWorldEvent=null;neonWorldNextEvent=simTime+35;}
  if(!neonWorldEvent&&simTime>=neonWorldNextEvent)neonWorldEventCreate();
  const caught=Number(cityFlags.fishCaught)||0;
  const week=Math.floor(simTime/4200);
  if(neonWorld.fishWeek!==week){neonWorld.fishWeek=week;neonWorld.fishWeekStart=caught;neonWorld.fishWeekBest=0;}
  const weekly=Math.max(0,caught-neonWorld.fishWeekStart);
  if(caught>neonWorldLastFish){
    const gained=caught-neonWorldLastFish;neonWorldLastFish=caught;
    neonWorld.fishWeekBest=Math.max(neonWorld.fishWeekBest,weekly);
    neonWorldAddXP(12*gained,"Balıkçılık");
  }
  if(weekly>=8&&neonWorld.fishAwardWeek!==week){
    neonWorld.fishAwardWeek=week;player.cash+=300;neonWorldPersist();neonWorldAddXP(70,"Haftalık balıkçılık ligi kazanıldı · +300 $");
  }
  if((jobsCompleted||0)>neonWorld.lastJobCount){
    const gained=(jobsCompleted||0)-neonWorld.lastJobCount;neonWorld.lastJobCount=jobsCompleted||0;
    neonWorldAddXP(35*gained,"Meslek başarısı");
  }
  if(neonWorld.rentalUntil&&simTime>=neonWorld.rentalUntil){
    const rental=cars.find(c=>c.rental&&c.rentalId===neonWorld.rentalId);
    // Keep the vehicle until the player exits it, but continue the rest of the world tick.
    if(!rental||player.car!==rental){
      if(rental){const at=cars.indexOf(rental);if(at>=0)cars.splice(at,1);}
      neonWorld.rentalUntil=0;neonWorld.rentalKind="";neonWorldPersist();say("Kiralık araç süresi doldu");
    }
  }
}
function drawNeonWorld(dst,t){
  // Stage-based city development: the same site visibly grows as investment rises.
  const site=constructionSpot,level=neonWorld.development;
  const height=[1.2,4.2,7.4,11.0][level];
  box(dst,site.x,.18,site.z,18,.22,14,rgb(82,91,96),1);
  for(const side of [-1,1])for(let floor=0;floor<Math.max(1,level+1);floor++){
    const y=.6+floor*2.65;
    box(dst,site.x+side*5.2,y,site.z, .22,2.5,10,rgb(105,119,125),2);
    box(dst,site.x+side*5.2,y+1.15,site.z,.27,.15,10,gold,5);
  }
  if(level>0){
    box(dst,site.x,height*.5,site.z,10,height,9,rgb(91,122,137),2);
    for(let floor=0;floor<level+1;floor++)for(const side of [-1,1])
      box(dst,site.x+side*2.3,.95+floor*2.55,site.z-4.58,.85,1.25,.09,glass,3);
  }
  box(dst,site.x+10,5.8,site.z+2,.18,11,.18,steel,2);
  box(dst,site.x+10,11.2,site.z+2,5,.18,.18,gold,5);
  if(level>=3&&lightCycle(simTime).darkness>.25){
    box(dst,site.x,12.2,site.z,1.1,.22,1.1,go,5);
    for(let i=0;i<5;i++)box(dst,site.x-3.8+i*1.9,2.0,site.z-4.68,.48,.45,.08,gold,5);
  }
  if(neonWorldEvent&&dist(player,neonWorldEvent)<90){
    const pulse=.55+.25*Math.sin(t*5);
    box(dst,neonWorldEvent.x,1.35+pulse,neonWorldEvent.z,.7,.7,.7,gold,5,t);
    plane(dst,neonWorldEvent.x,neonWorldEvent.z,1.9,1.9,.06,gold,5);
  }
  for(const relic of neonWorldRelics){
    if(neonWorld.relics.includes(relic.id)||dist(player,relic)>65)continue;
    const pulse=1.0+.13*Math.sin(t*4.2);
    box(dst,relic.x,.72*pulse,relic.z,.48,.48,.48,gold,5,t);
    box(dst,relic.x,.28,relic.z,.78,.08,.78,blue,5);
  }
  // Small local season accents use the existing four-season and weather cycle.
  const season=weatherAt(simTime).season;
  if(dist(player,park)<72||dist(player,forestSpot)<72){
    for(let i=0;i<10;i++){
      const a=i*2.399963+Math.floor(simTime/3)*.19;
      const x=player.x+Math.cos(a)*(5+(i%4)*2.1),z=player.z+Math.sin(a)*(5+(i%4)*2.1);
      if(season==="İlkbahar"){
        oval(dst,x,.14,z,.20,.06,.20,i%2?rgb(238,157,190):rgb(245,210,105),a);
      }else if(season==="Sonbahar"){
        box(dst,x,.16,z,.24,.045,.16,i%2?rgb(185,102,45):rgb(215,151,57),a);
      }else if(season==="Kış"){
        box(dst,x,.17,z,.44,.045,.38,rgb(226,235,238),0);
      }
    }
  }
}
function neonWorldBowlingRender(){
  if(!neonBowling)return;
  if(!$("lifePanel").hidden)neonLifeSafeClose();
  panel("🎳 Neon Bowling · 10 Atış",`<p>Atış ${Math.min(10,neonBowling.frame+1)}/10 · Toplam puan: <b>${neonBowling.score}</b></p>
    <p>Her atışta devrilen lobut sayısı yetenek seviyene ve şansına göre belirlenir.</p>
    ${neonBowling.done?`<p>Oyun bitti! Final puanın: <b>${neonBowling.score}</b></p><button id="worldBowlingAgain">Tekrar oyna</button>`:`<button id="worldBowlingRoll">Topu yuvarla</button>`}
    <button id="worldBowlingClose">Kapat</button>`,true);
  const roll=$("worldBowlingRoll");if(roll)roll.onclick=()=>{
    const bonus=neonWorld.skills.sport;
    const pins=clamp(Math.floor(rand()*8)+Math.floor(bonus/2)+ (rand()>.72?2:0),0,10);
    neonBowling.score+=pins;neonBowling.frame++;
    if(neonBowling.frame>=10){neonBowling.done=true;const reward=neonBowling.score*3+80;player.cash+=reward;neonWorldAddXP(25+neonBowling.score,"Bowling tamamlandı");neonWorldPersist();say("Bowling ödülü · +"+reward+" $");}
    neonWorldBowlingRender();
  };
  const again=$("worldBowlingAgain");if(again)again.onclick=()=>{neonBowling={frame:0,score:0,done:false};neonWorldBowlingRender();};
  $("worldBowlingClose").onclick=()=>{neonBowling=null;closePanel();};
}
function neonWorldArcadeRender(){
  if(!neonArcade)return;
  if(!$("lifePanel").hidden)neonLifeSafeClose();
  panel("🕹️ Neon Arcade · 6 Tur",`<p>Tur ${Math.min(6,neonArcade.round+1)}/6 · Hedef puanı: <b>${neonArcade.score}</b></p>
    <p>Hedefe basarak puan topla. Ticaret/oyun yeteneğin küçük bir bonus sağlar.</p>
    ${neonArcade.done?`<p>Oyun bitti! Toplam puan: <b>${neonArcade.score}</b></p><button id="worldArcadeAgain">Tekrar oyna</button>`:`<button id="worldArcadeHit">🎯 Hedefi yakala</button>`}
    <button id="worldArcadeClose">Kapat</button>`,true);
  const hit=$("worldArcadeHit");if(hit)hit.onclick=()=>{
    const points=1+Math.floor(rand()*4)+(neonWorld.skills.explore>2?1:0);
    neonArcade.score+=points;neonArcade.round++;
    if(neonArcade.round>=6){neonArcade.done=true;const reward=neonArcade.score*11+55;player.cash+=reward;neonWorldAddXP(20+neonArcade.score*2,"Arcade oyunu");neonWorldPersist();say("Arcade ödülü · +"+reward+" $");}
    neonWorldArcadeRender();
  };
  const again=$("worldArcadeAgain");if(again)again.onclick=()=>{neonArcade={round:0,score:0,done:false};neonWorldArcadeRender();};
  $("worldArcadeClose").onclick=()=>{neonArcade=null;closePanel();};
}
function neonWorldFishPanel(){
  if(!$("lifePanel").hidden)neonLifeSafeClose();
  const day=Math.floor(simTime/600)+1,week=Math.floor(simTime/4200)+1;
  const caught=Number(cityFlags.fishCaught)||0,weekly=Math.max(0,caught-neonWorld.fishWeekStart);
  panel("🎣 Neon Balıkçılık Ligi",`<p>Oyun haftası: <b>${week}</b> · Gün: ${day}</p>
    <p>Bu haftaki avın: <b>${weekly}</b> balık · Rekor: <b>${neonWorld.fishWeekBest}</b></p>
    <p>Marina iskelesine git, J ile olta panelini aç. Her balık XP kazandırır. Haftalık hedef 8 balık.</p>
    <p>${weekly>=8?"Haftalık hedef tamamlandı!":"Hedefe kalan: "+(8-weekly)}</p>
    <button id="worldFishGo">Marinayı haritada göster</button><button id="worldFishClose">Kapat</button>`,true);
  $("worldFishGo").onclick=()=>{closePanel();selectAtlas("marina");openAtlas();};
  $("worldFishClose").onclick=closePanel;
}
function neonWorldOpenIsland(){
  if(!$("lifePanel").hidden)neonLifeSafeClose();
  if(!neonWorld.discovered.includes("island")){
    neonWorld.discovered.push("island");neonWorldPersist();neonWorldAddXP(80,"Saklı Fener Adası keşfedildi");
  }
  panel("🏝️ Saklı Fener Adası",`<p>${neonWorld.discovered.includes("ruins")?"Eski fener kalıntılarını keşfettin.":"Adanın eski fenerini buldun. Kalıntıları araştırmaya devam et."} Ada keşif defterinde.</p>
    <p>Gizli ada artık GPS haritasında görünüyor. Kıyıya tekneyle dönmeyi unutma.</p>
    <button id="worldIslandMap">Haritada göster</button><button id="worldIslandClose">Kapat</button>`,true);
  $("worldIslandMap").onclick=()=>{closePanel();selectAtlas("secret-island");openAtlas();};
  $("worldIslandClose").onclick=closePanel;
}
function neonWorldOpenCoral(){
  if(!$("lifePanel").hidden)neonLifeSafeClose();
  if(!neonWorld.discovered.includes("coral")){
    neonWorld.discovered.push("coral");neonWorldPersist();neonWorldAddXP(65,"Mercan Adacığı keşfedildi");
  }
  panel("🪸 Mercan Adacığı",`<p>Kayalık küçük adaya ulaştın. Kıyıdaki renkli kaya oluşumları keşif defterine eklendi.</p>
    <p>Bu ada GPS haritasında artık görünecek. Ana karaya tekneyle geri dönebilirsin.</p>
    <button id="worldCoralMap">Haritada göster</button><button id="worldCoralClose">Kapat</button>`,true);
  $("worldCoralMap").onclick=()=>{closePanel();selectAtlas("coral-islet");openAtlas();};
  $("worldCoralClose").onclick=closePanel;
}
function neonWorldOpenCareerPanel(){
  if(!$("lifePanel").hidden)neonLifeSafeClose();
  const needed=neonWorldXpNeeded(),season=weatherAt(simTime).season;
  const skills=[['driving','Sürüş','Araçların hız ve yol tutuş bonusu'],['sport','Spor','Bowling ve spor kariyeri bonusu'],['trade','Ticaret','Alışveriş ve şirket maliyeti indirimi'],['explore','Keşif','Arcade puanı ve keşif ödülü']];
  const companies=[['taxi','Neon Taksi Şirketi',1900,'Günlük 95 $'],['courier','Neon Kurye Ağı',1450,'Günlük 75 $'],['transit','Neon Ulaşım A.Ş.',3200,'Günlük 145 $']];
  const skillsHtml=skills.map(([k,n,d])=>`<p><b>${n}:</b> ${neonWorld.skills[k]}/5 · ${d} <button data-world-skill="${k}" ${neonWorld.skills[k]>=5||neonWorld.skillPoints<1?'disabled':''}>Geliştir · 1 puan</button></p>`).join('');
  const companiesHtml=companies.map(([k,n,p,inc])=>`<p><b>${n}</b> · ${neonWorld.companies[k]?'Kuruldu ✓':neonWorldSkillPrice(p)+' $'} · ${inc} <button data-world-company="${k}" ${neonWorld.companies[k]?'disabled':''}>${neonWorld.companies[k]?'Aktif':'Satın al'}</button></p>`).join('');
  const rentHtml=[['sedan','Şehir Sedanı',150],['sport','Spor Sedan',260],['insignia','Opel Insignia',220]].map(([k,n,p])=>`<button data-world-rent="${k}">${n} kirala · ${neonWorldSkillPrice(p)} $ / 180 sn</button>`).join(' ');
  panel("🌆 Neon City · Kariyer ve Keşif",`<div class="worldStats"><b>Seviye ${neonWorld.level}</b> · ${neonWorld.xp}/${needed} XP · Yetenek puanı: ${neonWorld.skillPoints}<br>Mevsim: ${season} · Pazar endeksi: ${Math.round(neonWorldMarketFactor()*100)} · Şehir geliştirme: ${neonWorld.development}/3 · Keşfedilen yer: ${neonWorld.discovered.length}/4</div>
    <h3>Yetenek ağacı</h3>${skillsHtml}
    <h3>Şirket kur</h3>${companiesHtml}
    <h3>Araç kiralama</h3><p>Kiralık araçlar 180 oyun saniyesi kullanılabilir; otoparkta teslim edilir.</p>${rentHtml}
    <h3>Şehir gelişimi</h3><p>Doğu Sahil Gelişim Alanı'na yatırım yap. Her aşama yeni bir kat ve aydınlatma ekler.</p><p>Sonraki yatırım: ${neonWorld.development<3?([850,1450,2200][neonWorld.development])+' $':'Tamamlandı ✓'}</p><button id="worldDevelop" ${neonWorld.development>=3?'disabled':''}>Şehri geliştir</button>
    <h3>Aktiviteler</h3><button id="worldBowling">Bowling oyna</button><button id="worldArcade">Oyun salonu</button><button id="worldFishing">Balıkçılık ligi</button>
    <button id="worldFootball">Futbol ligi</button><button id="worldBasketball">Basketbol ligi</button><button id="worldVolleyball">Voleybol ligi</button>
    <h3>Keşif defteri</h3><p>Mağara: ${neonWorld.discovered.includes('cave')?'Keşfedildi ✓':'Eski mağara geçidini keşfet.'}<br>Saklı ada: ${neonWorld.discovered.includes('island')?'Keşfedildi ✓':'Doğu kıyısından tekneyle denize açıl.'}<br>Fener kalıntıları: ${neonWorld.discovered.includes('ruins')?'Keşfedildi ✓':'Ada fenerini bul.'}<br>Mercan Adacığı: ${neonWorld.discovered.includes('coral')?'Keşfedildi ✓':'Açık denizdeki küçük adayı araştır.'}</p>
    <button id="worldOpenAtlas">GPS haritası</button><button id="worldClose">Kapat</button>`,true);
  $("worldClose").onclick=closePanel;
  $("worldDevelop").onclick=()=>{
    const cost=[850,1450,2200][neonWorld.development];if(cost===undefined)return;
    const actual=neonWorldSkillPrice(cost);if(!pay(actual)){say("Şehir yatırımı için "+actual+" $ gerekiyor");return;}
    neonWorld.development++;neonWorldPersist();neonWorldAddXP(65,"Şehir gelişimine katkı");neonWorldOpenCareerPanel();
  };
  $("worldBowling").onclick=()=>{neonBowling={frame:0,score:0,done:false};neonWorldBowlingRender();};
  $("worldArcade").onclick=()=>{neonArcade={round:0,score:0,done:false};neonWorldArcadeRender();};
  $("worldFishing").onclick=neonWorldFishPanel;
  $("worldFootball").onclick=()=>{closePanel();sportCareerPanel("football");};
  $("worldBasketball").onclick=()=>{closePanel();sportCareerPanel("basketball");};
  $("worldVolleyball").onclick=()=>{closePanel();sportCareerPanel("volleyball");};
  $("worldOpenAtlas").onclick=()=>{closePanel();openAtlas();};
  document.querySelectorAll("[data-world-skill]").forEach(b=>b.onclick=()=>neonWorldUpgradeSkill(b.dataset.worldSkill));
  document.querySelectorAll("[data-world-company]").forEach(b=>b.onclick=()=>neonWorldBuyCompany(b.dataset.worldCompany));
  document.querySelectorAll("[data-world-rent]").forEach(b=>b.onclick=()=>neonWorldRentVehicle(b.dataset.worldRent));
}
// Add a single new tab to the existing City Life menu; all old tabs remain intact.
const neonLifeTabsBase=neonLifeTabBar;
neonLifeTabBar=function(){return neonLifeTabsBase()+`<button type="button" data-life-tab="Kariyer & Keşif" class="${neonLifeTab==="Kariyer & Keşif"?"active":""}">Kariyer & Keşif</button>`;};
const neonLifeRenderBase=neonLifeRender;
neonLifeRender=function(){
  if(neonLifeTab!=="Kariyer & Keşif"){neonLifeRenderBase();return;}
  const content=$("lifeContent");if(!content)return;
  $("lifeTabs").innerHTML=neonLifeTabBar();
  const weekly=Math.max(0,(Number(cityFlags.fishCaught)||0)-neonWorld.fishWeekStart);
  content.innerHTML=`<div class="lifeGrid">
    <section class="lifeCard"><h3>Seviye ve yetenekler</h3><p>Seviye ${neonWorld.level} · ${neonWorld.xp}/${neonWorldXpNeeded()} XP</p><p>Dağıtılabilir yetenek puanı: ${neonWorld.skillPoints}</p><button id="worldCareerOpen">Kariyer panosunu aç</button></section>
    <section class="lifeCard"><h3>Şehir aktiviteleri</h3><p>Bowling salonu ve oyun salonunda mini oyunlar. Marina'da haftalık balıkçılık ligi.</p><button data-world-fast="bowling">Bowling oyna</button><button data-world-fast="arcade">Arcade oyna</button><button data-world-fast="fish">Balıkçılık ligi</button></section>
    <section class="lifeCard"><h3>Spor ligleri</h3><p>Futbol: ${neonWorld.league.football} puan · Basketbol: ${neonWorld.league.basketball} puan · Voleybol: ${neonWorld.league.volleyball} puan</p><p>Oynanan maç: ${neonWorld.league.matches}</p><button data-world-fast="football">Futbol kariyeri</button><button data-world-fast="basketball">Basketbol kariyeri</button><button data-world-fast="volleyball">Voleybol kariyeri</button></section>
    <section class="lifeCard"><h3>Şirketler ve araç kiralama</h3><p>Taksi: ${neonWorld.companies.taxi?'Aktif':'Kurulmadı'} · Kurye: ${neonWorld.companies.courier?'Aktif':'Kurulmadı'} · Ulaşım: ${neonWorld.companies.transit?'Aktif':'Kurulmadı'}</p><p>Kiralık araç: ${neonWorld.rentalUntil>simTime?neonWorld.rentalKind+' · '+Math.ceil(neonWorld.rentalUntil-simTime)+' sn':'Yok'}</p><button id="worldCareerOpen2">Şirket / kiralama menüsü</button></section>
    <section class="lifeCard"><h3>Keşif ve şehir gelişimi</h3><p>Mevsim: ${weatherAt(simTime).season} · Gelişim aşaması: ${neonWorld.development}/3</p><p>Hatıra koleksiyonu: ${neonWorld.relics.length}/3</p><p>Mağara: ${neonWorld.discovered.includes('cave')?'Keşfedildi':'Bekliyor'} · Ada: ${neonWorld.discovered.includes('island')?'Keşfedildi':'Gizli'}</p><p>Balık turnuvası: ${weekly}/8 bu hafta</p><button id="worldCareerOpen3">Keşif ve yatırım</button><button data-world-fast="map">GPS haritası</button></section>
    <section class="lifeCard"><h3>Şehir olayları</h3><p>${neonWorldEvent?neonEsc(neonWorldEvent.title)+" · "+neonEsc(neonWorldEvent.label):"Yeni yardım etkinliği bekleniyor."}</p><p>Olayın yanına gidip J tuşuna basarak tamamlayabilirsin.</p></section>
  </div>`;
  for(const id of ["worldCareerOpen","worldCareerOpen2","worldCareerOpen3"])$(id).onclick=neonWorldOpenCareerPanel;
  content.querySelectorAll("[data-world-fast]").forEach(b=>b.onclick=()=>{
    const a=b.dataset.worldFast;
    if(a==="bowling"){neonBowling={frame:0,score:0,done:false};neonWorldBowlingRender();}
    else if(a==="arcade"){neonArcade={round:0,score:0,done:false};neonWorldArcadeRender();}
    else if(a==="fish")neonWorldFishPanel();
    else if(a==="map"){neonLifeSafeClose();openAtlas();}
    else{neonLifeSafeClose();sportCareerPanel(a);}
  });
};
function neonWorldInteract(){
  if((player.car&&!player.car.watercraft)||player.plane||activeSportMatch)return false;
  if(!player.car){
    const relic=neonWorldRelics.find(item=>!neonWorld.relics.includes(item.id)&&dist(player,item)<3.2);
    if(relic){neonWorld.relics.push(relic.id);player.cash+=relic.reward;neonWorldPersist();neonWorldAddXP(35,relic.label+" bulundu · +"+relic.reward+" $");return true;}
  }
  if(!player.car&&neonWorldEvent&&dist(player,neonWorldEvent)<5.2){neonWorldFinishEvent();return true;}
  if(!player.car&&dist(player,bowlingSpot)<11){neonBowling={frame:0,score:0,done:false};neonWorldBowlingRender();return true;}
  if(!player.car&&dist(player,arcadeSpot)<11){neonArcade={round:0,score:0,done:false};neonWorldArcadeRender();return true;}
  if(dist(player,coralSpot)<18){
    if(!player.car||!player.car.watercraft){say("Mercan Adacığı'na ulaşmak için tekne veya jet ski kullan");return true;}
    neonWorldOpenCoral();return true;
  }
  if(dist(player,islandSpot)<22){
    if(!neonWorld.discovered.includes("island")){
      neonWorld.discovered.push("island");neonWorldPersist();neonWorldAddXP(80,"Saklı Fener Adası keşfedildi");
    }else if(!neonWorld.discovered.includes("ruins")){
      neonWorld.discovered.push("ruins");neonWorldPersist();neonWorldAddXP(55,"Eski fener kalıntıları bulundu");
    }
    neonWorldOpenIsland();return true;
  }
  if(!player.car&&dist(player,caveSpot)<10&&!neonWorld.discovered.includes("cave")){
    neonWorld.discovered.push("cave");neonWorldPersist();neonWorldAddXP(45,"Gizemli mağara keşfedildi");
  }
  return false;
}
// Add key J interactions before the original city interaction handler receives them.
document.addEventListener("keydown",event=>{
  if(event.repeat||event.code!=="KeyJ"||!playing)return;
  // Modal arayüzler açıkken dünya etkileşimleri arkadan tetiklenmesin.
  const blockedPanels=["lifePanel","cityPanel","missionPanel","settingsPanel","atlasPanel","neonGuidePanel"];
  if(blockedPanels.some(id=>{const panel=$(id);return panel&&!panel.hidden;}))return;
  if(activeSportMatch||sportsMiniGame)return;
  if(neonWorldInteract()){event.preventDefault();event.stopImmediatePropagation();}
},true);
// Sports league points are credited when the existing playable match ends.
const neonWorldEndSportBase=endPlayableSport;
endPlayableSport=function(){
  const match=activeSportMatch,kind=match?.kind,score=match?.score||0;
  neonWorldEndSportBase();
  if(match&&kind&&kind in neonWorld.league){
    neonWorld.league.matches++;
    const points=score>=3?3:score>0?1:0;
    neonWorld.league[kind]+=points;
    const cash=score*32+(points?75:25);player.cash+=cash;
    neonWorldAddXP(30+score*12,"Lig maçı tamamlandı");
    say("Lig puanı +"+points+" · Maç ödülü +"+cash+" $");neonWorldPersist();
  }
};
// Add the hidden island and new venues to the GPS list; the island is revealed only after discovery.
const neonWorldAtlasBase=atlasPlaces;
atlasPlaces=function(){
  const places=neonWorldAtlasBase();
  places.push({key:"bowling",spot:bowlingSpot,label:bowlingSpot.label,short:"Bowling",group:"culture"});
  places.push({key:"arcade",spot:arcadeSpot,label:arcadeSpot.label,short:"Oyun Salonu",group:"culture"});
  places.push({key:"development",spot:constructionSpot,label:constructionSpot.label,short:"Gelişim Alanı",group:"public"});
  if(neonWorld.discovered.includes("island"))places.push({key:"secret-island",spot:islandSpot,label:islandSpot.label,short:"Saklı Ada",group:"nature"});
  if(neonWorld.discovered.includes("coral"))places.push({key:"coral-islet",spot:coralSpot,label:coralSpot.label,short:"Mercan Adası",group:"nature"});
  if(neonWorldEvent)places.push({key:"city-event",spot:neonWorldEvent,label:neonWorldEvent.title+" · "+neonWorldEvent.label,short:"Şehir Olayı",group:"public"});
  return places;
};
// Apply a small driving skill bonus through a copy of the original vehicle profile.
const neonWorldDrivingBase=drivingProfile;
drivingProfile=function(car){
  const profile=neonWorldDrivingBase(car),bonus=(neonWorld?.skills?.driving||0)*.025;
  return bonus?{...profile,top:profile.top*(1+bonus),boost:profile.boost*(1+bonus),grip:profile.grip*(1+bonus*.5)}:profile;
};
// Keep all new progress in the existing cityFlags save object.
const neonWorldRestoreCityBase=restoreCity;
restoreCity=function(data){neonWorldRestoreCityBase(data);neonWorldLoad();};
const neonWorldRestoreProgressBase=restoreProgress;
restoreProgress=function(){neonWorldRestoreProgressBase();neonWorldLoad();};
const neonWorldUpdateBase=update;
update=function(dt){neonWorldUpdateBase(dt);neonWorldTick(dt);};
// Add the new keyboard hint to the on-screen help without changing existing bindings.
$("help").textContent+=" · F6 Şehir Yaşamı: Kariyer & Keşif sekmesi · J: Yakın şehir olayı / bowling / arcade / ada etkileşimi";
neonWorldLoad();
// ===== END NEON CITY · KEŞİF, KARİYER VE EĞLENCE PAKETİ =====


// ===== NEON CITY · GÜÇLÜ MİNİ BOSS, YOLDAŞ FİNALİ VE METRO DÜZENLEMESİ =====
const neonBossGuardUnits=[[],[],[],[]];
const neonBossColors=[rgb(64,126,145),rgb(105,92,145),rgb(60,126,119),rgb(128,89,58)];
const neonMemorialSpot={x:-370,z:286,label:"Neon Anıt Bahçesi"};
const metroPlatform={x:metroEntrance.x-9.6,z:metroEntrance.z+5.2,label:"Neon Metro · Yeraltı Peronu"};
let selectedFinalCompanion="",fallenCompanion="",funeralDone=false;
let finalChoiceOpen=false,funeralPanelOpen=false,companionLossScene=null;
let funeralMourners=[];

function neonCompanionByName(name){return [bahadir,omer,ramazan,yaman].find(p=>p&&p.name===name)||null;}
function neonAddBossCollision(x,z,w,d,h=2.35){
  const entry={x,z,w,d};walls.push(entry);
  const ax=Math.floor((x-w/2-wallCellMargin)/wallCellSize),bx=Math.floor((x+w/2+wallCellMargin)/wallCellSize);
  const az=Math.floor((z-d/2-wallCellMargin)/wallCellSize),bz=Math.floor((z+d/2+wallCellMargin)/wallCellSize);
  for(let ix=ax;ix<=bx;ix++)for(let iz=az;iz<=bz;iz++){
    const key=wallKey(ix,iz);if(!wallCells.has(key))wallCells.set(key,[]);wallCells.get(key).push(entry);
  }
  registerStaticSolid(x,0,z,w,h,d,0);
}
function neonBuildBossBases(){
  bossSites.forEach((site,i)=>{
    const x=site.x,z=site.z;
    neonAddBossCollision(x-14,z,.42,28);neonAddBossCollision(x+14,z,.42,28);
    neonAddBossCollision(x,z+14,28,.42);
    neonAddBossCollision(x-9.2,z-14,9.6,.42);neonAddBossCollision(x+9.2,z-14,9.6,.42);
    registerStaticSolid(x,0,z+5,10.8,5,8,0);
    for(let slot=0;slot<5;slot++){
      const angle=-Math.PI*.78+Math.PI*2*slot/5,gx=x+Math.sin(angle)*10.4,gz=z+Math.cos(angle)*10.4;
      const guard=npc(gx,gz,"guard",i*7+slot+.4);
      guard.name=site.title+" Muhafızı "+(slot+1);guard.hp=178;guard.maxHp=178;
      guard.bossGuardId=i;guard.guardSlot=slot;guard.bossGuard=true;guard.hit=false;
      guard.outfitColor=neonBossColors[i];guard.hairColor=rgb(35,39,44);guard.home={x:gx,z:gz};
      people.push(guard);neonBossGuardUnits[i].push(guard);
    }
  });
}
neonBuildBossBases();

function drawBossBases(dst,t){
  for(let i=0;i<bossSites.length;i++){
    const site=bossSites[i];if(dist(site,player)>92)continue;
    const x=site.x,z=site.z,c=neonBossColors[i],dark=lightCycle(simTime).darkness>.30;
    plane(dst,x,z,27.4,27.4,.035,rgb(85,91,91),1);
    box(dst,x-14,.02,z,.42,2.25,28,c,2);box(dst,x+14,.02,z,.42,2.25,28,c,2);
    box(dst,x,.02,z+14,28,2.25,.42,c,2);
    box(dst,x-9.2,.02,z-14,9.6,2.25,.42,c,2);box(dst,x+9.2,.02,z-14,9.6,2.25,.42,c,2);
    box(dst,x,.03,z+5,10.8,5,8,rgb(64,75,83),2);
    box(dst,x,5.05,z+5,11.3,.30,8.5,c,2);
    box(dst,x,3.6,z+.86,7.4,.42,.10,rgb(32,43,52),3);
    box(dst,x,3.62,z+.78,5.9,.10,.06,gold,5);
    for(const side of [-1,1]){
      box(dst,x+side*3.65,2.55,z+.82,.08,1.05,.09,dark?gold:glass,5);
      box(dst,x+side*3.65,2.55,z+8.9,.08,1.05,.09,dark?gold:glass,5);
    }
    for(const sx of [-11,11])for(const sz of [-10,10]){
      box(dst,x+sx,.02,z+sz,1.65,3.75,1.65,rgb(48,58,67),2);
      box(dst,x+sx,3.78,z+sz,1.92,.20,1.92,c,2);
      box(dst,x+sx,4.03,z+sz,.38,.24,.38,dark?gold:teal,5);
    }
    for(let k=0;k<3;k++)box(dst,x-2.4+k*2.4,.06,z-14.5,.95,.08,.18,c,5);
  }
}

function neonSetCompanionFallen(){
  const person=neonCompanionByName(selectedFinalCompanion)||yaman;
  fallenCompanion=person.name;person.hp=0;person.companion=false;person.isFallen=true;
  person.companionMode="wait";person.activity="";person.stationary=true;person.waitPoint={x:person.x,z:person.z};
  for(const tag of tags)if(tag.textContent===person.name.toLocaleUpperCase("tr-TR"))tag.hidden=true;
  funeralMourners=[];
  for(let i=0;i<6;i++){
    const angle=i*Math.PI/3,guest=npc(neonMemorialSpot.x+Math.sin(angle)*3.6,neonMemorialSpot.z+Math.cos(angle)*3.6,"civilian",i+12);
    guest.stationary=true;guest.activity="mourning";guest.outfitColor=[rgb(51,61,75),rgb(66,70,82),rgb(75,76,87)][i%3];
    people.push(guest);funeralMourners.push(guest);
  }
  saveProgress(true);
}
function showFinalCompanionChoice(){
  if(finalChoiceOpen||selectedFinalCompanion||fallenCompanion||bossDefeated.length!==3||!playing||!$("cityPanel").hidden)return;
  const choices=[bahadir,omer,ramazan,yaman].filter(p=>p&&p.hp>0&&!p.isFallen);if(!choices.length)return;
  finalChoiceOpen=true;
  const markup="<p>Son mini boss'a gitmeden önce final görevinde yanında olacak yoldaşı seç.</p>"+
    "<p>Final, seçtiğin karakterin hikâyesini kalıcı olarak değiştirecek.</p>"+
    choices.map((p,i)=>"<button type='button' data-final-companion='"+i+"'>"+p.name+" ile devam et</button>").join(" ");
  panel("Final görevi · Yoldaş seçimi",markup,true);
  document.querySelectorAll("[data-final-companion]").forEach(button=>button.onclick=()=>{
    const person=choices[Number(button.getAttribute("data-final-companion"))];if(!person)return;
    selectedFinalCompanion=person.name;finalChoiceOpen=false;saveProgress(true);closePanel();say("Final yoldaşın: "+selectedFinalCompanion);
  });
}
function beginCompanionLossScene(){
  if(companionLossScene||fallenCompanion||funeralDone)return;
  if(!selectedFinalCompanion)selectedFinalCompanion="Yaman";
  companionLossScene={elapsed:0};keys.clear();aiming=false;
  const overlay=document.getElementById("neonCompanionLossOverlay");
  if(overlay){overlay.hidden=false;overlay.textContent="Final · Uzakta bir atış sesi duyulur. Görüntü kararır…";}
}
function showFuneralPanel(){
  if(funeralPanelOpen||funeralDone||!fallenCompanion)return;
  funeralPanelOpen=true;
  panel("Neon City · Veda ve cenaze töreni",
    "<p>Final çatışmasının ardından <b>"+fallenCompanion+"</b> geri dönemedi. Olay grafik biçimde gösterilmedi; ekip arkadaşları onu Neon Anıt Bahçesi'ne uğurladı.</p>"+
    "<p>Cenaze ve defin töreni burada tamamlanacak. Bu yoldaşın takip, destek, araca binme ve çağırma özellikleri kalıcı olarak kapatılacak.</p>"+
    "<p><button id='finishNeonFuneral' type='button'>Töreni tamamla ve anıtı ziyaret et</button></p>",true);
  $("finishNeonFuneral").onclick=()=>{funeralDone=true;funeralPanelOpen=false;saveProgress(true);closePanel();say(fallenCompanion+" Neon Anıt Bahçesi'ne defnedildi");beginMayorScene();};
}
function drawCompanionMemorial(dst,t){
  if(!fallenCompanion||dist(player,neonMemorialSpot)>65)return;
  const x=neonMemorialSpot.x,z=neonMemorialSpot.z;
  plane(dst,x,z,15,13,.045,rgb(54,84,70),1);box(dst,x,.05,z,4.6,.22,6.2,rgb(94,100,103),1);
  box(dst,x,.26,z-1.15,1.35,1.85,.40,rgb(177,181,178),2);
  box(dst,x,.88,z-1.15,1.48,.16,.49,gold,2);box(dst,x,.42,z-1.15,.20,.95,.16,rgb(75,90,102),2);
  for(const side of [-1,1]){
    box(dst,x+side*2.2,.16,z+1.1,.72,.28,.72,rgb(61,111,73),1);
    for(let i=0;i<3;i++)box(dst,x+side*(2.2+i*.16),.43,z+1.05,.13,.34,.13,i%2?rgb(211,126,160):rgb(235,190,103),5);
  }
  for(let i=0;i<6;i++)box(dst,x-3.8+i*1.52,.06,z+4.1,.50,.09,.50,rgb(74,100,77),1);
}
function neonMemorialPanel(){
  panel("Neon Anıt Bahçesi", "<p><b>"+fallenCompanion+"</b> burada anılıyor.</p><p>Bu yoldaşın takip, destek, araç yolculuğu ve çağırma özellikleri kalıcı olarak kaybedildi. Anıt bahçesini istediğin zaman ziyaret edebilirsin.</p>",true);
}
function neonMetroPanel(){
  const lines=railLines.slice().sort((a,b)=>Math.abs(a.z-metroPlatform.z)-Math.abs(b.z-metroPlatform.z));
  const line=lines.length?lines[0].line+1:1;
  const origin={x:metroPlatform.x,z:metroPlatform.z,kind:"train",line,label:"Neon Metro · Yeraltı Peronu"};
  const destinations=transitStops.filter(s=>s.kind==="train").sort((a,b)=>dist(a,origin)-dist(b,origin)).slice(0,14);
  panel("Neon Metro · Yeraltı Peronu", "<p>Hat M1 · Varış istasyonunu seç. Tren yolculuğu başlayınca seçtiğin istasyona ulaşacaksın.</p>"+
    "<label>Varış istasyonu <select id='neonMetroDestination'>"+destinations.map((s,i)=>"<option value='"+i+"'>"+s.label+"</option>").join("")+"</select></label> "+
    "<button id='neonMetroGo' type='button'>Trene bin</button>",true);
  $("neonMetroGo").onclick=()=>{
    const target=destinations[Number($("neonMetroDestination").value)];if(!target){say("İstasyon bulunamadı");return;}
    metroLevel=false;player.floorY=0;player.x=metroPlatform.x;player.z=metroPlatform.z;boardTransit(origin,target);
  };
}

// Persist companion selection, permanent loss and the completed burial in the existing save format.
const neonStoryRememberBase=rememberCity;
rememberCity=function(){return {...neonStoryRememberBase(),selectedFinalCompanion,fallenCompanion,funeralDone};};
const neonStoryRestoreBase=restoreCity;
restoreCity=function(data){
  neonStoryRestoreBase(data);
  selectedFinalCompanion=["Bahadır","Ömer","Ramazan","Yaman"].includes(data.selectedFinalCompanion)?data.selectedFinalCompanion:"";
  fallenCompanion=["Bahadır","Ömer","Ramazan","Yaman"].includes(data.fallenCompanion)?data.fallenCompanion:"";
  funeralDone=data.funeralDone===true;
  if(fallenCompanion){const person=neonCompanionByName(fallenCompanion);if(person){person.hp=0;person.companion=false;person.isFallen=true;person.stationary=true;person.companionMode="wait";}}
  for(let i=0;i<neonBossGuardUnits.length;i++)if(bossDefeated.includes(i))for(const guard of neonBossGuardUnits[i]){guard.hp=0;guard.hit=false;}
};

const neonBossCrowdBase=crowd;
crowd=function(dt){
  for(let i=0;i<neonBossGuardUnits.length;i++){
    const active=!bossDefeated.includes(i)&&dist(player,bossSites[i])<38&&Math.abs(player.floorY||0)<1.5;
    for(const guard of neonBossGuardUnits[i])if(guard.hp)guard.hit=active||Boolean(guard.playerAggro);
  }
  neonBossCrowdBase(dt);
};
const neonBossApplyAttackBase=applyAttack;
applyAttack=function(hit,damage,armed,heavy){if(hit&&hit.bossGuard)hit.playerAggro=true;return neonBossApplyAttackBase(hit,damage,armed,heavy);};

const neonStorySpecialTickBase=specialTick;
specialTick=function(dt){
  if(companionLossScene){
    companionLossScene.elapsed+=dt;
    const elapsed=companionLossScene.elapsed,overlay=document.getElementById("neonCompanionLossOverlay");
    if(overlay){overlay.hidden=false;overlay.textContent=elapsed<2.4?"Final · Uzakta bir atış sesi duyulur…":elapsed<4.2?"Ekip arkadaşların yanına koşuyor…":"Görüntü kararır · Neon City'de bir veda";}
    if(elapsed>=5.4){companionLossScene=null;if(overlay)overlay.hidden=true;neonSetCompanionFallen();showFuneralPanel();}
    return true;
  }
  return neonStorySpecialTickBase(dt);
};
const neonStoryUpdateBase=update;
update=function(dt){
  neonStoryUpdateBase(dt);
  if(finalChoiceOpen&&$("cityPanel").hidden)finalChoiceOpen=false;
  if(funeralPanelOpen&&$("cityPanel").hidden)funeralPanelOpen=false;
  if(!playing)return;
  if(bossDefeated.length===3&&!selectedFinalCompanion&&!fallenCompanion){showFinalCompanionChoice();return;}
  if(bossDefeated.length===4&&!fallenCompanion&&!funeralDone&&!companionLossScene&&!mayorScene){beginCompanionLossScene();return;}
  if(fallenCompanion&&!funeralDone&&!funeralPanelOpen)showFuneralPanel();
};

const neonStoryDrawTagBase=drawTag;
drawTag=function(){
  neonStoryDrawTagBase();
  if(fallenCompanion){const person=neonCompanionByName(fallenCompanion),idx=[ramazan,bahadir,omer,yaman].indexOf(person);if(idx>=0)tags[idx].hidden=true;}
  if(playing&&metroLevel&&!player.car&&dist(player,metroPlatform)<5.5){hintTag.textContent="J: Metro hatlarını ve varış istasyonlarını aç";hintTag.hidden=false;}
  if(playing&&fallenCompanion&&!player.car&&!player.plane&&dist(player,neonMemorialSpot)<5.5){hintTag.textContent="J: Anıt bahçesini ziyaret et";hintTag.hidden=false;}
};
const neonStoryCityInteractBase=cityInteract;
cityInteract=function(){
  if(!player.car&&!player.plane&&metroLevel&&dist(player,metroPlatform)<5.5){neonMetroPanel();return;}
  if(!player.car&&!player.plane&&fallenCompanion&&dist(player,neonMemorialSpot)<5.5){neonMemorialPanel();return;}
  return neonStoryCityInteractBase();
};
const neonStoryCompanionPanelBase=companionPanel;
companionPanel=function(person){if(person&&(person.isFallen||person.name===fallenCompanion)){neonMemorialPanel();return;}return neonStoryCompanionPanelBase(person);};

const neonStoryDrawMetroBase=drawMetroScene;
drawMetroScene=function(dst,t){
  neonStoryDrawMetroBase(dst,t);
  if(!metroLevel&&!metroLiftRide&&dist(player,metroEntrance)>75)return;
  const floor=metroUnderground.floor,x=metroPlatform.x,z=metroPlatform.z,accent=rgb(47,158,190);
  box(dst,x,floor+.02,z,4.0,.16,18,rgb(83,91,96),1);
  for(const side of [-1,1]){
    box(dst,x+side*1.83,floor+.12,z,.12,.18,18,gold,5);
    for(let k=-7;k<=7;k+=3.5)box(dst,x+side*1.35,floor+2.7,z+k,.13,.13,.13,accent,5);
  }
  for(const dz of [-7,-2,3,8]){
    box(dst,x-1.85,floor+.35,z+dz,.42,.65,1.4,woodColor(),1);
    box(dst,x-1.85,floor+.70,z+dz,.44,.10,1.42,steel,2);
  }
  box(dst,x,floor+3.2,z-9,7.2,.20,.34,steel,2);
  box(dst,x,floor+3.33,z-9,5.9,.10,.08,accent,5);
  box(dst,x+4.6,floor+1.6,z,.24,3.2,.24,steel,2);
  box(dst,x+4.6,floor+3.25,z,.76,.18,.76,gold,5);
};
const neonStoryAtlasBase=atlasPlaces;
atlasPlaces=function(){
  const places=neonStoryAtlasBase();
  places.push({key:"metro-platform",spot:metroPlatform,label:metroPlatform.label,short:"Metro Peronu",group:"ramp"});
  if(fallenCompanion)places.push({key:"companion-memorial",spot:neonMemorialSpot,label:neonMemorialSpot.label,short:"Anıt Bahçesi",group:"nature"});
  return places;
};

// Non-graphic story transition: sound/text only, with no depiction of injury.
const neonLossOverlay=document.createElement("div");
neonLossOverlay.id="neonCompanionLossOverlay";
neonLossOverlay.style.cssText="position:fixed;inset:0;z-index:30;display:grid;place-items:center;padding:30px;background:rgba(4,8,14,.94);color:#fff;text-align:center;font:600 clamp(18px,3vw,30px) system-ui;letter-spacing:.02em;text-shadow:0 2px 12px #000;pointer-events:none";
neonLossOverlay.hidden=true;document.body.appendChild(neonLossOverlay);
$("help").textContent+=" · Boss karargâhları: 4 mini boss + 5 muhafız · Metro peronu: J · Anıt Bahçesi: J";
// ===== END NEON CITY · GÜÇLÜ MİNİ BOSS, YOLDAŞ FİNALİ VE METRO DÜZENLEMESİ =====



// ===== NEON CITY · GERÇEK ŞEHİR, ULAŞIM, SERVİSLER VE HİKÂYE PAKETİ =====
const neonCivicDefaults=()=>({v:1,carWashCount:0,restaurantVisits:0,cafeVisits:0,hotelVisits:0,tramRides:0,ferryRides:0,taxiRides:0,npcGreetings:0,yamanMessages:0,roadworkDays:0,storyPath:"",lastBonusDay:-1});
let neonCivic=neonCivicDefaults(),neonWashEffectUntil=0;
function neonCivicLoad(){
  let saved=null;try{saved=JSON.parse(cityFlags?.neonCivic||"null");}catch(_){saved=null;}
  const base=neonCivicDefaults();neonCivic={...base,...(saved&&typeof saved==="object"?saved:{})};
  for(const key of ["carWashCount","restaurantVisits","cafeVisits","hotelVisits","tramRides","ferryRides","taxiRides","npcGreetings","yamanMessages","roadworkDays"])
    neonCivic[key]=clamp(Math.floor(Number(neonCivic[key])||0),0,999999);
  neonCivic.lastBonusDay=clamp(Math.floor(Number.isFinite(Number(neonCivic.lastBonusDay))?Number(neonCivic.lastBonusDay):-1),-1,999999);
  if(!["","park","industry"].includes(neonCivic.storyPath))neonCivic.storyPath="";
}
function neonCivicSave(){
  try{cityFlags.neonCivic=JSON.stringify(neonCivic);saveProgress(true);}catch(error){console.warn("Neon Civic save",error);say("Şehir hizmetleri kaydedilemedi");}
}
function neonRoadworkFactor(car){
  if(!car||!neonRoadworkZones)return 1;
  let factor=1;
  for(const zone of neonRoadworkZones){const d=Math.hypot(car.x-zone.x,car.z-zone.z);if(d<zone.r)factor=Math.min(factor,d<5?.38:.62);}
  return factor;
}
function neonIsPavedRoad(car){
  if(!car)return false;
  if(roadAt(car))return true;
  const alongX=xs.some((x,i)=>Math.abs(car.x-x)<=widthsX[i]/2+1.25);
  const alongZ=zs.some((z,i)=>Math.abs(car.z-z)<=widthsZ[i]/2+1.25);
  return alongX||alongZ;
}
function neonPedestrianAhead(car){
  if(!car||!Array.isArray(people))return false;
  const s=Math.sin(car.a),c=Math.cos(car.a);
  return people.some(a=>{
    if(!a||a.hp<=0||a.role!=="civilian"||a.sportAI)return false;
    if(Math.abs(streetHeight(a)-streetHeight(car))>1.35)return false;
    const dx=a.x-car.x,dz=a.z-car.z,forward=dx*s+dz*c,lateral=Math.abs(dx*c-dz*s);
    return forward>.5&&forward<6.2&&lateral<1.22;
  });
}

// Dirt accumulates while driving off the paved road; the 3D body is tinted until washed.
const neonVehicleBase=vehicle;
vehicle=function(...args){const c=neonVehicleBase(...args);c.dirt=0;return c;};
for(const c of cars)if(c&&c.dirt===undefined)c.dirt=0;
const neonGroundCarMeshBase=groundCarMesh;
groundCarMesh=function(dst,c){
  const original=c&&c.color;
  if(c&&!c.watercraft&&Array.isArray(original)&&Number(c.dirt)>1){
    const shade=clamp(Number(c.dirt)/100,0,.9)*.28;
    c.color=original.map(v=>Math.max(0,Number(v)*(1-shade)+.012*shade));
  }
  try{return neonGroundCarMeshBase(dst,c);}finally{if(c&&original)c.color=original;}
};
function neonCivicTick(dt){
  if(!playing||ending)return;
  const c=player.car;
  if(c&&c.hp>0&&!c.watercraft&&Math.abs(c.speed||0)>4){
    const offRoad=!neonIsPavedRoad(c),rain=weatherAt(simTime).rain;
    c.dirt=clamp((Number(c.dirt)||0)+dt*(offRoad?1.35:rain>.25?.18:.035),0,100);
  }
  const day=Math.floor(simTime/600);
  if(neonCivic.storyPath==="industry"&&day>neonCivic.lastBonusDay){
    neonCivic.lastBonusDay=day;player.cash+=55;neonCivicSave();say("Sanayi enerji anlaşması · günlük +55 $");
  }
}
const neonCivicUpdateBase=update;
update=function(dt){neonCivicUpdateBase(dt);neonCivicTick(dt);};

function carWashPanel(){
  const c=player.car;
  if(!c){panel("Neon Oto Yıkama","<p>Yıkama tüneline aracınla gel. Burada dış temizlik ve hızlı bakım yapabilirsin.</p><p>Ücret: 35 $</p>",true);return;}
  const dirt=Math.round(clamp(Number(c.dirt)||0,0,100)),missing=Math.max(0,vehicleLimit(c)-Math.ceil(c.hp)),repairCost=Math.ceil(missing*.68);
  panel("Neon Oto Yıkama · Bakım Merkezi",`<p><b>Araç:</b> ${missionUiEsc(c.kind||"Araç")}<br><b>Kir seviyesi:</b> ${dirt}%<br><b>Motor / gövde durumu:</b> ${Math.ceil(c.hp)} / ${vehicleLimit(c)}</p>
    <button id="neonWashNow">Dış yıkama · 35 $</button> <button id="neonWashRepair" ${missing<=0?'disabled':''}>Yıkama + hızlı bakım · ${Math.max(35,repairCost+35)} $</button>`,true);
  $("neonWashNow").onclick=()=>{if(player.cash<35){say("Yıkama için 35 $ gerekiyor");return;}player.cash-=35;c.dirt=0;neonCivic.carWashCount++;neonWashEffectUntil=simTime+2.5;for(let i=0;i<12;i++)sparks.push({x:c.x+(Math.random()-.5)*3,y:1+Math.random()*1.2,z:c.z+(Math.random()-.5)*4,vx:0,vy:1+Math.random(),vz:0,life:.45});neonCivicSave();closePanel();sound(330,690,.25,.08);say("Aracın yıkandı · Parlak görünüm yenilendi");};
  $("neonWashRepair").onclick=()=>{const cost=Math.max(35,repairCost+35);if(player.cash<cost){say("Yıkama ve bakım için "+cost+" $ gerekiyor");return;}player.cash-=cost;c.dirt=0;c.hp=vehicleLimit(c);if(c.registered)collection[c.registered]=c.hp;neonCivic.carWashCount++;neonWashEffectUntil=simTime+2.5;neonCivicSave();saveProgress(true);closePanel();say("Yıkama ve hızlı bakım tamamlandı");};
}
function neonRestaurantPanel(){
  panel("Neon Restoran · Menü","<p>Şehrin restoranında oturup yemek yiyebilirsin.</p><p><button id='neonMealBasic'>Günün yemeği · 45 $ · +30 sağlık</button> <button id='neonMealSpecial'>Şefin menüsü · 75 $ · +55 sağlık</button></p>",true);
  for(const [id,cost,heal] of [["neonMealBasic",45,30],["neonMealSpecial",75,55]])$(id).onclick=()=>{if(player.cash<cost){say("Bu yemek için "+cost+" $ gerekiyor");return;}player.cash-=cost;player.hp=Math.min(healthLimit(),player.hp+heal);neonCivic.restaurantVisits++;neonCivicSave();if(typeof neonWorldAddXP==="function")neonWorldAddXP(10,"Restoran ziyareti");closePanel();say("Yemeğini yedin · +"+heal+" sağlık");};
}
function neonCafePanel(){
  panel("Kafe Sokağı · Kahve ve Sohbet","<p>Bir içecek al, biraz dinlen ve şehir haberlerini dinle.</p><button id='neonCafeCoffee'>Kahve al · 18 $ · +12 sağlık</button><button id='neonCafeTea'>Çay al · 12 $ · +8 sağlık</button>",true);
  for(const [id,cost,heal] of [["neonCafeCoffee",18,12],["neonCafeTea",12,8]])$(id).onclick=()=>{if(player.cash<cost){say("Bakiye yetersiz");return;}player.cash-=cost;player.hp=Math.min(healthLimit(),player.hp+heal);neonCivic.cafeVisits++;neonCivicSave();closePanel();say("Kafede mola verdin · +"+heal+" sağlık");};
}
function neonHotelPanel(){
  panel("Neon Otel · Resepsiyon","<p>Oda kiralayarak dinlenebilir ve yeni güne geçebilirsin.</p><p>Oda ücreti: 90 $</p><button id='neonHotelRent'>Oda kirala ve dinlen · 90 $</button>",true);
  $("neonHotelRent").onclick=()=>{if(player.cash<90){say("Oda için 90 $ gerekiyor");return;}player.cash-=90;neonCivic.hotelVisits++;neonCivicSave();homeSleep();};
}

function neonTramPanel(){
  const stops=[{x:-171,label:"Batı Tramvay Durağı"},{x:-81,label:"Park Tramvay Durağı"},{x:0,label:"Merkez Tramvay Durağı"},{x:54,label:"Doğu Tramvay Durağı"}];
  panel("Neon Tramvay · Sefer Bilgisi",`<p>Hat T1 · Batı ile doğu mahallelerini birbirine bağlar.</p><p>Yaklaşık sefer aralığı: 45 oyun saniyesi · Biniş ücreti: 5 $</p><p>Duraklar: ${stops.map(s=>s.label).join(" · ")}</p><button id="neonTramBoard">Tramvaya bin · 5 $</button>`,true);
  $("neonTramBoard").onclick=()=>{if(stars){say("Tramvaya binmeden önce aranma seviyesinin düşmesini bekle");return;}if(player.cash<5){say("Tramvay bileti 5 $");return;}player.cash-=5;lf.ride=true;neonCivic.tramRides++;neonCivicSave();closePanel();say("T1 tramvayına bindin · İnmek için J");};
}
const neonLifeInteractBase=lifeInteract;
lifeInteract=function(){
  if(player.car||player.plane||activeSportMatch)return false;
  if(lf.ride){lf.ride=false;const candidates=[{x:player.x+2.8,z:player.z+1.4},{x:player.x-2.8,z:player.z+1.4},{x:player.x+2.8,z:player.z-1.4}];const spot=candidates.find(p=>clear(p.x,p.z,.45));if(spot){player.x=spot.x;player.z=spot.z;}say("Tramvaydan indin");return true;}
  if(dist(player,lf.tram)<6){neonTramPanel();return true;}
  return neonLifeInteractBase();
};
const neonFerryPanelBase=ferryPanel;
ferryPanel=function(station){
  const next=ferryDocks.find(point=>point!==station);if(!next)return;
  const wait=Math.max(0,Math.ceil(38-(simTime%38)));
  panel(station.label+" · Vapur Saatleri",`<p>Boğaz hattı: ${station.label} → ${next.label}</p><p>Bir sonraki sefer: yaklaşık ${wait} oyun saniyesi · Bilet: 12 $</p><button id="ferryGo">Vapura bin · 12 $</button>`,true);
  $("ferryGo").onclick=()=>{if(stars){say("Vapura binmeden önce aranma seviyesinin düşmesini bekle");return;}if(player.cash<12){say("Vapur bileti 12 $");return;}player.cash-=12;neonCivic.ferryRides++;neonCivicSave();const points=[{x:player.x,z:player.z},{x:station.x,z:station.z},{x:station.x,z:0},{x:next.x,z:0},{x:next.x,z:next.z}];const distances=[0];for(let i=1;i<points.length;i++)distances.push(distances[i-1]+dist(points[i-1],points[i]));transit={time:7.5,total:7.5,next,kind:"ferry",points,distances,camera:null};keys.clear();closePanel();say("Vapur kalktı · Boğaz yolculuğu başladı");sound(84,145,.38,.10);};
};

function neonNpcTalkPanel(person){
  const name=person.name||person.job||"Mahalle sakini";
  panel(name+" · Sohbet",`<p>${name} ile kısa bir sohbet edebilirsin.</p><p><button id="neonNpcHello">Selam ver</button> <button id="neonNpcNews">Şehir hakkında konuş</button></p>`,true);
  $("neonNpcHello").onclick=()=>{neonCivic.npcGreetings++;person.socialUntil=simTime+3.2;person.socialMate=player;person.socialAt=simTime+20;neonCivicSave();closePanel();if(neonCivic.npcGreetings%5===0)earn(1);say(name+": Merhaba! Şehirde iyi vakit geçir.");};
  $("neonNpcNews").onclick=()=>{person.socialUntil=simTime+3.2;person.socialMate=player;person.socialAt=simTime+20;closePanel();say(name+": Tramvay, vapur ve yeni şehir etkinlikleri bugün hareketli.");};
}
const neonYamanPanelBase=yamanPanel;
yamanPanel=function(){
  if(yaman.isFallen||yaman.name===fallenCompanion){neonMemorialPanel();return;}
  neonYamanPanelBase();
  $("cityContent").insertAdjacentHTML("beforeend",`<div class="controlGroup"><h3>Yaman ile sohbet</h3><p>Dostluk seviyesi: ${Math.floor((neonLife.yamanBond||0)/10)+1}/11 · ${neonLife.yamanBond||0}/100</p><button id="neonYamanChat">Biraz sohbet et</button><button id="neonYamanGift">Küçük hediye ver · 50 $</button></div>`);
  $("neonYamanChat").onclick=()=>{neonLife.yamanBond=clamp((neonLife.yamanBond||0)+2,0,100);neonCivic.yamanMessages++;neonLifePersist();neonCivicSave();say("Yaman: İyi ki aynı ekipteyiz. Dostluğun arttı.");yamanPanel();};
  $("neonYamanGift").onclick=()=>{if(player.cash<50){say("Hediye için 50 $ gerekiyor");return;}player.cash-=50;neonLife.yamanBond=clamp((neonLife.yamanBond||0)+8,0,100);neonCivic.yamanMessages++;neonLifePersist();neonCivicSave();say("Yaman hediyeni beğendi · Dostluğun arttı");yamanPanel();};
};

function neonCivicStoryPanel(){
  if(neonCivic.storyPath){
    const branch=neonCivic.storyPath==="park"?"Sahil Parkı": "Sanayi Enerji Hattı";
    panel("Şehir Konseyi · Hikâye Kararı",`<p>Kararını verdin: <b>${branch}</b>.</p><p>${neonCivic.storyPath==="park"?"Sahil parkının aydınlatması yenilendi. Bölge sakinleri akşamları parkı daha çok kullanıyor.":"Sanayi enerji hattı güçlendirildi. Şirketlerin için günlük 55 $ ek gelir sağlanıyor."}</p>`,true);return;
  }
  panel("Şehir Konseyi · Enerji Kaynağı",`<p>Şehrin enerji ağına ayrılacak sınırlı kaynağı nereye yönlendirelim? Bu karar kalıcıdır ve hikâyenin epilogunu değiştirir.</p><p><button id="neonChoicePark">Sahil parkını aydınlat · 250 $</button><button id="neonChoiceIndustry">Sanayi hattını güçlendir · 250 $</button></p>`,true);
  $("neonChoicePark").onclick=()=>neonCivicChooseStory("park");
  $("neonChoiceIndustry").onclick=()=>neonCivicChooseStory("industry");
}
function neonCivicChooseStory(path){
  if(!["park","industry"].includes(path)||neonCivic.storyPath)return;
  if(player.cash<250){say("Şehir yatırımı için 250 $ gerekiyor");return;}
  player.cash-=250;neonCivic.storyPath=path;
  if(path==="park"){cityFlags.storyParkPower=true;cityFlags.repKuzey=(cityFlags.repKuzey||0)+15;}
  else{cityFlags.storyIndustryPower=true;cityFlags.repMerkez=(cityFlags.repMerkez||0)+15;neonCivic.lastBonusDay=Math.floor(simTime/600);}
  neonCivicSave();if(typeof neonWorldAddXP==="function")neonWorldAddXP(90,"Şehir Konseyi kararı");
  closePanel();say(path==="park"?"Sahil Parkı yolu seçildi · +15 Kuzey itibarı":"Sanayi Enerji Hattı seçildi · Günlük ek gelir açıldı");
}
const neonStoryPanelBase=storyPanel;
storyPanel=function(){neonStoryPanelBase();$("cityContent").insertAdjacentHTML("beforeend",`<p><button id="neonStoryChoiceOpen">Şehir Konseyi · Hikâye kararı</button></p><p>Mevcut karar: ${neonCivic.storyPath==="park"?"Sahil Parkı":neonCivic.storyPath==="industry"?"Sanayi Enerji Hattı":"Henüz verilmedi"}</p>`);$("neonStoryChoiceOpen").onclick=neonCivicStoryPanel;};

function neonTaxiPanel(){
  if(player.car||player.plane||transit){say("Taksi çağırmak için yaya olmalı ve başka yolculukta olmamalısın");return;}
  if(stars){say("Aranma seviyesi varken taksi hizmeti kullanılamaz");return;}
  const dests=[hospital,mall,marinaSpot,stadiumSpot,airportControl,hotel].map(p=>({x:p.x,z:p.z,label:p.label||p.name}));
  panel("Neon Taksi · Yolculuk Çağır",`<p>Şoför seni seçtiğin noktaya götürecek. Ücret mesafeye göre hesaplanır.</p><label>Varış noktası <select id="neonTaxiDestination">${dests.map((p,i)=>`<option value="${i}">${missionUiEsc(p.label)}</option>`).join("")}</select></label><p><button id="neonTaxiGo">Taksi çağır</button></p>`,true);
  $("neonTaxiGo").onclick=()=>{const next=dests[Number($("neonTaxiDestination").value)];if(!next)return;const from={x:player.x,z:player.z,kind:"taxi",label:"Mevcut konum"};const target={...next,kind:"taxi"};const fee=clamp(Math.ceil(dist(from,target)*.12)+12,18,115);if(player.cash<fee){say("Bu yolculuk için "+fee+" $ gerekiyor");return;}const journey=makeJourney(from,target);journey.kind="taxi";player.cash-=fee;transit=journey;neonCivic.taxiRides++;neonCivicSave();keys.clear();closePanel();say("Taksi yolculuğu başladı · "+fee+" $");sound(150,240,.18,.07);};
}
const neonDrawJourneyBase=drawJourney;
drawJourney=function(dst){if(transit?.kind==="taxi"&&transit.camera){groundCarMesh(dst,{...transit.camera,kind:"sedan",color:rgb(225,190,55),hp:100,dirt:0});return;}neonDrawJourneyBase(dst);};

function neonTransitInfoPanel(){
  const nearest=nearestTransit(9999),nextFerry=Math.max(0,Math.ceil(38-(simTime%38)));
  panel("Neon Ulaşım · Sefer Bilgileri",`<p><b>Tramvay T1:</b> Batı, Park, Merkez ve Doğu durakları · 5 $.</p><p><b>Metro:</b> Yeraltı peronundan varış istasyonu seçebilirsin.</p><p><b>Vapur:</b> Kuzey ve Güney iskeleleri arasında · Bilet 12 $ · Sonraki sefer yaklaşık ${nextFerry} oyun saniyesi.</p><p><b>En yakın toplu taşıma durağı:</b> ${nearest?missionUiEsc(nearest.label):"Yakında durak yok"}</p><button id="neonTransitMap">Durakları haritada göster</button>`,true);
  $("neonTransitMap").onclick=()=>{closePanel();openAtlas();};
}
function neonCarLocationPanel(){
  const c=player.car||cars.find(v=>v&&v.hp>0&&v.registered);
  panel("Neon Araç Bulucu",c?`<p><b>Araç:</b> ${missionUiEsc(c.kind||"Araç")}<br><b>Konum:</b> X ${c.x.toFixed(1)} · Z ${c.z.toFixed(1)}<br><b>Durum:</b> ${player.car===c?"Şu anda kullandığın araç":"Garajdaki / şehirdeki aracın"}<br><b>Temizlik:</b> ${Math.round(c.dirt||0)}%</p><p>Yakındaki oto yıkama: Neon Oto Yıkama · Şehir merkezinin doğusu.</p>`:"Kayıtlı bir aracın görünmüyor. Garajdan araç satın alabilirsin.",true);
}
function neonYamanMessagePanel(){
  if(yaman.isFallen||yaman.name===fallenCompanion){say("Yaman artık mesajlara cevap veremiyor");return;}
  panel("Neon Mesajlar · Yaman",`<p>Yaman'a kısa bir mesaj gönder.</p><button id="neonMsgMeet">Birlikte şehir turu yapalım</button><button id="neonMsgPark">Parkta buluşalım</button>`,true);
  for(const [id,message] of [["neonMsgMeet","Yaman: Tamam, birazdan yanına geliyorum!"],["neonMsgPark","Yaman: Parkta buluşalım, orada bekliyorum."]])$(id).onclick=()=>{neonCivic.yamanMessages++;neonLife.yamanBond=clamp((neonLife.yamanBond||0)+1,0,100);if(id==="neonMsgMeet"){yaman.x=player.x+1.4;yaman.z=player.z+1.2;setStreet(yaman,undefined);yaman.companionMode="follow";}else{yaman.companionMode="follow";yaman.waitPoint=null;}neonLifePersist();neonCivicSave();closePanel();say(message);};
}

const neonPhonePanelBase=phonePanel;
phonePanel=function(){
  neonPhonePanelBase();
  $("cityContent").insertAdjacentHTML("beforeend",`<div class="controlGroup"><h3>Şehir uygulamaları</h3><button id="neonPhoneTaxi">Taksi çağır</button><button id="neonPhoneTransit">Tramvay / metro / vapur saatleri</button><button id="neonPhoneCar">Araç konumum</button><button id="neonPhoneStory">Şehir Konseyi kararı</button><button id="neonPhoneYaman">Yaman'a mesaj</button><button id="neonPhoneNews">Şehir haberleri</button></div>`);
  $("neonPhoneTaxi").onclick=neonTaxiPanel;$("neonPhoneTransit").onclick=neonTransitInfoPanel;$("neonPhoneCar").onclick=neonCarLocationPanel;
  $("neonPhoneStory").onclick=neonCivicStoryPanel;$("neonPhoneYaman").onclick=neonYamanMessagePanel;$("neonPhoneNews").onclick=neonNetPanel;
};

// Small tram-stop signs are drawn in the existing dynamic street pass.
const neonDrawLifeBase=drawLife;
drawLife=function(dst){
  neonDrawLifeBase(dst);
  for(const x of [-171,-81,0,54]){
    if(Math.abs(x-player.x)>54||Math.abs(56.5-player.z)>40)continue;
    box(dst,x,.62,56.5,.12,1.24,.12,steel,2);box(dst,x,1.30,56.5,.85,.10,.40,teal,5);
    box(dst,x,1.20,56.5,.60,.05,.24,white,5);
  }
};

// Add a compact services tab to the existing city-life menu; all original tabs remain.
const neonLifeTabBarBaseCivic=neonLifeTabBar;
neonLifeTabBar=function(){return neonLifeTabBarBaseCivic()+`<button type="button" data-life-tab="Şehir Hizmetleri" class="${neonLifeTab==="Şehir Hizmetleri"?"active":""}">Şehir Hizmetleri</button>`;};
const neonLifeRenderBaseCivic=neonLifeRender;
neonLifeRender=function(){
  if(neonLifeTab!=="Şehir Hizmetleri"){neonLifeRenderBaseCivic();return;}
  const content=$("lifeContent");if(!content)return;$("lifeTabs").innerHTML=neonLifeTabBar();
  content.innerHTML=`<div class="lifeGrid">
    <section class="lifeCard"><h3>Oto yıkama ve bakım</h3><p>Yıkama: ${neonCivic.carWashCount} · Oto Yıkama binasına aracınla git ve J'ye bas.</p><button data-civic-action="wash">Oto yıkama konumunu göster</button></section>
    <section class="lifeCard"><h3>Restoran ve otel</h3><p>Restoran ziyaretleri: ${neonCivic.restaurantVisits} · Kafe: ${neonCivic.cafeVisits} · Otel: ${neonCivic.hotelVisits}</p><button data-civic-action="story">Şehir Konseyi hikâye kararı</button></section>
    <section class="lifeCard"><h3>Ulaşım</h3><p>Tramvay: ${neonCivic.tramRides} · Vapur: ${neonCivic.ferryRides} · Taksi: ${neonCivic.taxiRides}</p><button data-civic-action="transit">Sefer bilgileri</button><button data-civic-action="taxi">Taksi çağır</button></section>
    <section class="lifeCard"><h3>Sosyal şehir</h3><p>NPC sohbetleri: ${neonCivic.npcGreetings} · Yaman mesajları: ${neonCivic.yamanMessages}</p><button data-civic-action="yaman">Yaman'a mesaj gönder</button></section>
  </div>`;
  content.querySelectorAll("[data-civic-action]").forEach(button=>button.addEventListener("click",()=>{const action=button.dataset.civicAction;neonLifeSafeClose();if(action==="wash"){openAtlas();selectAtlas("neon-carwash");}else if(action==="story")neonCivicStoryPanel();else if(action==="transit")neonTransitInfoPanel();else if(action==="taxi")neonTaxiPanel();else if(action==="yaman")neonYamanMessagePanel();}));
};

// Keep story epilogues distinct based on the player's one-time city decision.
const neonEndingFrameBase=endingFrame;
endingFrame=function(dt){neonEndingFrameBase(dt);if(ending&&ending.time>10&&neonCivic.storyPath){$("subtitle").textContent=neonCivic.storyPath==="park"?"Sahil Parkı ışıkları yeniden yandı. Şehrin sakinleri yeni başlangıcı kutluyor.":"Sanayi Enerji Hattı güçlendi. Neon City'nin işletmeleri yeni bir döneme giriyor.";}};

const neonAtlasPlacesBaseCivic=atlasPlaces;
atlasPlaces=function(){
  const places=neonAtlasPlacesBaseCivic();
  places.push(
    {key:"neon-carwash",spot:carWashVenue,label:carWashVenue.label,short:"Oto Yıkama",group:"public"},
    {key:"neon-restaurant",spot:restaurant,label:restaurant.label,short:"Restoran",group:"public"},
    {key:"neon-hotel",spot:hotel,label:hotel.label,short:"Otel",group:"public"},
    {key:"neon-cafe",spot:cafeVenue,label:cafeVenue.label,short:"Kafe",group:"public"},
    ...ferryDocks.map((spot,i)=>({key:"neon-ferry-"+i,spot,label:spot.label,short:"Vapur İskelesi",group:"coast"}))
  );
  return places;
};

// In heavy rain, a few nearby civilians walk toward a covered entrance; normal crowd AI resumes when it clears.
let neonWeatherThinkAt=0;
function neonWeatherShelter(dt){
  if(!playing||ending)return;
  const rain=weatherAt(simTime).rain;
  if(rain<.58){
    for(const a of people)if(a&&a.neonShelter){a.neonShelter=null;a.activity="";}
    return;
  }
  if(simTime<neonWeatherThinkAt)return;
  neonWeatherThinkAt=simTime+1.35;
  const shelters=[restaurant,hotel,mall,hospital,market,workshop].map(v=>({x:v.x,z:v.front-2.15,label:v.label}));
  for(const a of people){
    if(!a||a.hp<=0||a.role!=="civilian"||a.companion||a.sportAI||a.bossId)continue;
    if(a.neonShelter){if(dist(a,a.neonShelter)<1.9){a.activity="shelter";continue;}steer(a,a.neonShelter,1.05,Math.min(dt,.25));continue;}
    if(rand()>.20)continue;
    const target=shelters.map(p=>({p,gap:dist(a,p)})).filter(v=>v.gap<34).sort((x,y)=>x.gap-y.gap)[0];
    if(target){a.neonShelter=target.p;a.activity="shelter";}
  }
}
const neonCivicCrowdBase=crowd;
crowd=function(dt){neonCivicCrowdBase(dt);neonWeatherShelter(dt);};

function neonCivicSelfTest(){
  const ok=Boolean(restaurant&&hotel&&carWashVenue&&typeof neonCivicStoryPanel==="function"&&typeof neonTaxiPanel==="function"&&typeof neonTramPanel==="function"&&typeof neonNpcTalkPanel==="function");
  if(!ok)console.warn("Neon Civic self-check: bazı bileşenler hazır değil");
  return ok;
}
const neonCivicRestoreCityBase=restoreCity;
restoreCity=function(data){neonCivicRestoreCityBase(data);neonCivicLoad();};
const neonCivicRestoreProgressBase=restoreProgress;
restoreProgress=function(){neonCivicRestoreProgressBase();neonCivicLoad();};
neonCivicLoad();
$("help").textContent+=" · Oto yıkama/restoran/otel: J · Telefon: taksi, sefer, araç, Yaman mesajı · Şehir Konseyi: telefon";
// ===== END NEON CITY · GERÇEK ŞEHİR, ULAŞIM, SERVİSLER VE HİKÂYE PAKETİ =====


// ===== NEON CITY · YAĞMUR, PERFORMANS, ADA, YÜZME VE EK KONTROLLER =====
// 64 KB server body cap and auto-backup are handled by the Python wrapper.

// Key remapping: movement aliases are kept compatible with the existing controls logic.
const neonKeyDefaults={forward:"KeyW",backward:"KeyS",left:"KeyA",right:"KeyD",jump:"Space"};
let neonKeyBindings={...neonKeyDefaults};
function neonLoadKeyBindings(){
  let raw=cityFlags&&cityFlags.neonKeyBindings;
  try{
    if(!raw){raw=localStorage.getItem("neonCityKeyBindings");}
    const value=typeof raw==="string"?JSON.parse(raw):raw;
    if(value&&typeof value==="object"){
      for(const action of Object.keys(neonKeyDefaults)){
        const code=value[action];
        if(typeof code==="string"&&(/^(Key[A-Z]|Space)$/.test(code))) neonKeyBindings[action]=code;
      }
    }
  }catch(_){neonKeyBindings={...neonKeyDefaults};}
}
neonLoadKeyBindings();
function neonCanonicalKey(code){
  for(const [action,physical] of Object.entries(neonKeyBindings)) if(physical===code) return neonKeyDefaults[action];
  // When an action is rebound, its old default physical key must stop triggering that action.
  if(Object.values(neonKeyDefaults).includes(code)) return "Unbound:"+code;
  return code;
}
function neonCodeLabel(code){return code==="Space"?"Space":code.startsWith("Key")?code.slice(3):code;}

const neonSettingsRenderBase=renderSettingsPanel;
renderSettingsPanel=function(){
  neonSettingsRenderBase();
  const section=document.createElement("section");section.className="controlGroup";
  section.innerHTML="<h3>Tuş atamaları</h3><p>Hareket ve zıplama tuşlarını değiştirmek için bir düğmeye bas, ardından yeni tuşa bas. Menü ve görev tuşları sabit kalır.</p>"+
    Object.entries({forward:"İleri",backward:"Geri",left:"Sola",right:"Sağa",jump:"Zıpla"}).map(([action,label])=>
      "<div class='controlRow'><kbd>"+label+"</kbd><span><button type='button' data-neon-bind='"+action+"'>"+neonCodeLabel(neonKeyBindings[action])+" tuşunu değiştir</button></span></div>").join("")+"<button id='neonResetBindings' type='button'>Varsayılan tuşlara dön</button><p id='neonBindStatus' aria-live='polite'></p>";
  $("settingsContent").appendChild(section);
  section.querySelectorAll("[data-neon-bind]").forEach(button=>button.addEventListener("click",()=>{
    const action=button.dataset.neonBind,status=section.querySelector("#neonBindStatus");
    status.textContent="Yeni tuşa bas (Esc: iptal)";
    const reserved=new Set(["Escape","Tab","Enter","KeyJ","KeyE","KeyN","KeyM","KeyK","KeyU","KeyR","KeyV","KeyX","KeyZ","KeyY","KeyO","KeyL","KeyC","KeyH","KeyP","KeyT","KeyF","KeyQ","KeyB","KeyG","KeyI","F5","F6","F8","F9"]);
    const capture=e=>{
      e.preventDefault();e.stopImmediatePropagation();
      if(e.code==="Escape"){document.removeEventListener("keydown",capture,true);status.textContent="Değişiklik iptal edildi";return;}
      if(!/^(Key[A-Z]|Space)$/.test(e.code)||reserved.has(e.code)||(e.code==="Space"&&action!=="jump")) {status.textContent="Bu tuş menü veya oyun işlevi için ayrılmış; başka tuş dene.";return;}
      if(Object.entries(neonKeyBindings).some(([other,code])=>other!==action&&code===e.code)){status.textContent="Bu tuş başka bir harekete atanmış.";return;}
      neonKeyBindings[action]=e.code;
      cityFlags.neonKeyBindings=JSON.stringify(neonKeyBindings);
      try{localStorage.setItem("neonCityKeyBindings",cityFlags.neonKeyBindings);}catch(_){}
      saveProgress(true);document.removeEventListener("keydown",capture,true);
      renderSettingsPanel();
    };
    document.addEventListener("keydown",capture,true);
  }));
  section.querySelector("#neonResetBindings").addEventListener("click",()=>{
    neonKeyBindings={...neonKeyDefaults};cityFlags.neonKeyBindings=JSON.stringify(neonKeyBindings);
    try{localStorage.setItem("neonCityKeyBindings",cityFlags.neonKeyBindings);}catch(_){}
    saveProgress(true);renderSettingsPanel();
  });
};
const neonKeyRestoreCityBase=restoreCity;
restoreCity=function(data){neonKeyRestoreCityBase(data);neonLoadKeyBindings();};
const neonKeyRestoreProgressBase=restoreProgress;
restoreProgress=function(){neonKeyRestoreProgressBase();neonLoadKeyBindings();};

// Event handlers store the canonical action key. Sports mini-game listeners still use physical Space.

// Local radio streaming: users may place their own radio1.ogg/radio2.ogg/radio3.ogg in the music folder.
let neonRadioStream=null;
const neonStopRadioBase=stopRadio;
stopRadio=function(){
  if(neonRadioStream){try{neonRadioStream.pause();neonRadioStream.currentTime=0;}catch(_){} }
  neonStopRadioBase();
};
const neonToneRadioBase=toggleRadio;
toggleRadio=function(){
  if(!player.car){stopRadio();station=-1;say("Radyo yalnızca araçtayken çalışır");return;}
  if(radioOn){
    stopRadio();
    if(station>=2){station=-1;say("Radyo kapatıldı");return;}
    station++;
  }else if(station<0) station=0;
  const files=[["radio1.ogg","radio1.mp3"],["radio2.ogg","radio2.mp3"],["radio3.ogg","radio3.mp3"]],names=["Synthwave yayını","Lo-Fi Boğaz","Haber / ambiyans"];
  if(!neonRadioStream) neonRadioStream=new Audio();
  neonRadioStream.loop=true;neonRadioStream.volume=.18;radioOn=true;
  let sourceTry=0;
  const tryLocalTrack=()=>{
    if(!radioOn||!neonRadioStream)return;
    if(sourceTry>=files[station].length){
      neonRadioStream=null;radioOn=false;station=-1;neonToneRadioBase();
      say("Yerel MP3/OGG bulunamadı · Oyun içi radyo tonu kullanılıyor");return;
    }
    neonRadioStream.src="./music/"+files[station][sourceTry++];
    neonRadioStream.play().then(()=>say("Radyo · "+names[station])).catch(()=>tryLocalTrack());
  };
  tryLocalTrack();
};

// Soft rain ambience indoors; keep the old exterior ambience but at a much lower level.
const neonExpandBase=expand;
expand=function(dt){
  neonExpandBase(dt);
  if(ex&&ex.noise){
    const interior=Boolean(metroLevel||floorRoom(player.x,player.z));
    ex.noise.gain.value=muted?0:weatherAt(simTime).rain*.014*(interior?.12:1);
  }
};

// Screen-space night ambience and light cones. These are non-interactive overlays, not full-screen blockers.
const neonAtmosphere=document.createElement("canvas");
neonAtmosphere.id="neonAtmosphereOverlay";
neonAtmosphere.style.cssText="position:fixed;inset:0;width:100vw;height:100vh;pointer-events:none;z-index:2";
document.body.appendChild(neonAtmosphere);
for(const id of ["hud","map","help","notice","hint","aim","scope","subtitle"]) if($(id)) $(id).style.zIndex="6";
const neonAtmosCtx=neonAtmosphere.getContext("2d",{alpha:true,desynchronized:true});
const neonStars=Array.from({length:92},(_,i)=>({x:((i*7919)%997)/997,y:((i*3571+91)%523)/1046,r:.45+((i*17)%10)/10,phase:(i*13)%31}));
let neonAtmosphereNext=0;
function neonDrawAtmosphere(t){
  if(!neonAtmosCtx||t<neonAtmosphereNext)return;
  neonAtmosphereNext=t+1/15;
  const w=window.innerWidth,h=window.innerHeight,dpr=.5;
  const bw=Math.max(1,Math.floor(w*dpr)),bh=Math.max(1,Math.floor(h*dpr));
  if(neonAtmosphere.width!==bw||neonAtmosphere.height!==bh){neonAtmosphere.width=bw;neonAtmosphere.height=bh;}
  const c=neonAtmosCtx;c.setTransform(dpr,0,0,dpr,0,0);c.clearRect(0,0,w,h);
  const night=lightCycle(simTime).darkness,inside=Boolean(metroLevel||floorRoom(player.x,player.z));
  if(night>.40&&!inside){
    c.save();c.globalAlpha=clamp((night-.35)*.78,0,.52);
    for(let starIndex=0;starIndex<neonStars.length;starIndex+=2){const star=neonStars[starIndex];c.fillStyle="#f4f8ff";c.globalAlpha*=1; c.beginPath();c.arc(star.x*w,star.y*h,star.r*(.85+.15*Math.sin(t*1.3+star.phase)),0,Math.PI*2);c.fill();}
    c.globalAlpha=clamp((night-.35)*.70,0,.48);
    const mx=w*.82,my=h*.17,mr=Math.min(w,h)*.030;
    const glow=c.createRadialGradient(mx,my,mr*.25,mx,my,mr*2.7);glow.addColorStop(0,"rgba(247,244,214,.34)");glow.addColorStop(1,"rgba(247,244,214,0)");
    c.fillStyle=glow;c.beginPath();c.arc(mx,my,mr*2.7,0,Math.PI*2);c.fill();
    c.fillStyle="rgba(245,242,215,.72)";c.beginPath();c.arc(mx,my,mr,0,Math.PI*2);c.fill();
    const horizon=c.createLinearGradient(0,h*.40,0,h);
    horizon.addColorStop(0,"rgba(40,75,125,0)");
    horizon.addColorStop(.62,"rgba(29,54,92,.045)");
    horizon.addColorStop(1,"rgba(9,18,36,.13)");
    c.globalAlpha=clamp(night*.48,0,.38);c.fillStyle=horizon;c.fillRect(0,h*.40,w,h*.60);
    c.restore();
  }
  if(night>.28&&player.car&&!player.car.watercraft){
    c.save();c.globalAlpha=clamp(night*.42,0,.34);
    const g=c.createRadialGradient(w*.5,h*.88,4,w*.5,h*.72,Math.max(w,h)*.65);
    g.addColorStop(0,"rgba(255,239,184,.22)");g.addColorStop(.55,"rgba(255,231,159,.095)");g.addColorStop(1,"rgba(255,231,159,0)");
    c.fillStyle=g;c.beginPath();c.moveTo(w*.5,h*.94);c.lineTo(w*.17,h*.29);c.lineTo(w*.83,h*.29);c.closePath();c.fill();c.restore();
  }
  if(stars>=4&&helicopter.searchlight&&!inside){
    c.save();c.globalAlpha=.18+.05*Math.sin(t*2.1);
    const beam=c.createLinearGradient(w*.50,0,w*.50,h*.72);beam.addColorStop(0,"rgba(230,245,255,.02)");beam.addColorStop(.72,"rgba(230,245,255,.15)");beam.addColorStop(1,"rgba(230,245,255,.02)");
    c.fillStyle=beam;c.beginPath();c.moveTo(w*.46,0);c.lineTo(w*.54,0);c.lineTo(w*.70,h*.72);c.lineTo(w*.30,h*.72);c.closePath();c.fill();
    const pool=c.createRadialGradient(w*.5,h*.72,2,w*.5,h*.72,Math.min(w,h)*.22);pool.addColorStop(0,"rgba(238,248,255,.20)");pool.addColorStop(1,"rgba(238,248,255,0)");
    c.fillStyle=pool;c.beginPath();c.ellipse(w*.5,h*.72,Math.min(w,h)*.22,Math.min(w,h)*.08,0,0,Math.PI*2);c.fill();c.restore();
  }
}
const neonRenderAtmosBase=render;
render=function(t){neonRenderAtmosBase(t);neonDrawAtmosphere(t);};

// Slightly lower frame workload by avoiding unnecessary high-DPI redraw when unfocused.
const neonOriginalFrame=frame;
// The original adaptive-resolution controller remains active; static street props are now bucket-culled.

// Expose an in-game status hint for swimming and bike handling.
$("help").textContent+=" · Yüzme: suya girince WASD (yavaş) · Motosiklet: garajdan satın al, Shift hız, Space fren";
// ===== END NEON CITY · YAĞMUR, PERFORMANS, ADA, YÜZME VE EK KONTROLLER =====

</script>
</body>
</html>

"""
def integer(value, low, high, default):
    if type(value) is not int:
        return default
    return max(low, min(high, value))


def normalize_state(data):
    if not isinstance(data, dict):
        raise ValueError("Invalid save")
    revision = data.get("revision")
    if type(revision) is not int or not 0 < revision < 9_000_000_000_000_000:
        raise ValueError("Invalid save revision")

    def inventory(name, defaults, maximums):
        value = data.get(name)
        if not isinstance(value, list) or len(value) not in (4, len(defaults)):
            return defaults
        value = value + defaults[len(value):]
        return [integer(item, 0, limit, default)
                for item, limit, default in zip(value, maximums, defaults)]

    raw_collection = data.get("collection")
    raw_flags = data.get("cityFlags")
    raw_bosses = data.get("bossDefeated")
    collection = {"sedan": 188}
    if isinstance(raw_collection, dict):
        for kind, cap in (("sedan", 188), ("sport", 166), ("supra",169), ("octavia",205), ("astra",175), ("insignia",212), ("motorcycle",138)):
            if kind in raw_collection and type(raw_collection[kind]) is int:
                collection[kind] = integer(raw_collection[kind], 0, cap, cap)
    flag_names = ("repaired", "sideCompleted", "train", "bus", "fiveRed", "tank",
                  "weapon2", "weapon3", "weapon4", "weapon5", "ferry", "mallCinema", "mallBook", "homeSofa", "homeTV", "homeBed", "forestSignal", "bankBusiness", "streetHelp", "nightRaceWon", "portDelivery", "convoyEscort", "secretPassage", "storyCinematicSeen", "appleDeviceOwned",
                  "shop", "rug", "lamp", "fish", "ramadanMissionStarted", "ramadanMissionComplete",
                  "ramadanTable0", "ramadanTable1", "ramadanTable2")
    flags = {key: True for key in flag_names
             if isinstance(raw_flags, dict) and raw_flags.get(key) is True}
    # Dynamic city flags must survive saving too: grid repairs, market shares,
    # and the fishing collection/cooldown were previously dropped here.
    if isinstance(raw_flags, dict):
        for key in ("gridKuzey", "gridGüney", "gridBatı"):
            if raw_flags.get(key) is True:
                flags[key] = True
        for index in range(3):
            key = f"share{index}"
            shares = integer(raw_flags.get(key), 0, 999_999, 0)
            if shares:
                flags[key] = shares
        flags["fishCaught"] = integer(raw_flags.get("fishCaught"), 0, 999_999, 0)
        fishing_time = raw_flags.get("lastFishingAt")
        if type(fishing_time) in (int, float) and math.isfinite(fishing_time):
            flags["lastFishingAt"] = max(0.0, min(31_536_000.0, float(fishing_time)))
        for hood in ("Kuzey", "Güney", "Batı", "Merkez"):
            rep_value = integer(raw_flags.get(f"rep{hood}"), 0, 999_999, 0)
            if rep_value:
                flags[f"rep{hood}"] = rep_value
        neon = integer(raw_flags.get("neon"), 0, 2, 0)
        if neon:
            flags["neon"] = neon
        phone_key = raw_flags.get("phoneKey")
        if isinstance(phone_key, str) and 0 < len(phone_key) <= 16 and not any(ord(ch) < 32 for ch in phone_key):
            flags["phoneKey"] = phone_key
        life_data = raw_flags.get("neonLife")
        if isinstance(life_data, str) and len(life_data) <= 1800 and not any(ord(ch) < 32 for ch in life_data):
            flags["neonLife"] = life_data
        world_data = raw_flags.get("neonWorld")
        if isinstance(world_data, str) and len(world_data) <= 5000 and not any(ord(ch) < 32 for ch in world_data):
            flags["neonWorld"] = world_data
        civic_data = raw_flags.get("neonCivic")
        if isinstance(civic_data, str) and len(civic_data) <= 3500 and not any(ord(ch) < 32 for ch in civic_data):
            flags["neonCivic"] = civic_data
        key_data = raw_flags.get("neonKeyBindings")
        if isinstance(key_data, str) and len(key_data) <= 600 and not any(ord(ch) < 32 for ch in key_data):
            flags["neonKeyBindings"] = key_data
    bosses = sorted({n for n in raw_bosses if type(n) is int and 0 <= n < 4}) if isinstance(raw_bosses, list) else []
    fitness = integer(data.get("fitness"), 0, 5, 0)
    def saved_color(name, default):
        value = data.get(name)
        if not isinstance(value, list) or len(value) != 3:
            return default
        result = []
        for component in value:
            if type(component) not in (int, float) or not 0 <= component <= 1.25:
                return default
            result.append(float(component))
        return result
    hair_color = saved_color("hairColor", [66/255, 49/255, 42/255])
    gender_value = data.get("gender") if data.get("gender") in ("male", "female") else None
    pink_default = [231/255, 91/255, 158/255] if gender_value == "female" else [48/255, 103/255, 140/255]
    outfit_color = saved_color("outfitColor", pink_default)
    hair_style = integer(data.get("hairStyle"), 0, 3, 0)
    outfit_style = integer(data.get("outfitStyle"), 0, 6, 0)
    raw_owned = data.get("ownedOutfits")
    owned_outfits = sorted({n for n in raw_owned if type(n) is int and 0 <= n <= 6}) if isinstance(raw_owned, list) else [0]
    if 0 not in owned_outfits: owned_outfits.insert(0, 0)
    raw_sport = data.get("sportProgress") if isinstance(data.get("sportProgress"), dict) else {}
    sport_progress = {key: integer(raw_sport.get(key), 0, 99, 0) for key in ("football", "volleyball", "basketball")}
    career_track = data.get("careerTrack") if data.get("careerTrack") in ("football", "volleyball", "basketball", "explorer") else "explorer"
    career_chosen = data.get("careerChosen") is True and data.get("careerTrack") in ("football", "volleyball", "basketball", "explorer")
    bahadir_mode = data.get("bahadirMode") if data.get("bahadirMode") in ("follow", "wait", "ride", "support") else "follow"
    omer_mode = data.get("omerMode") if data.get("omerMode") in ("follow", "wait", "ride", "support") else "follow"
    yaman_mode = data.get("yamanMode") if data.get("yamanMode") in ("follow", "wait", "ride", "support") else "follow"
    raw_yaman_wait = data.get("yamanWaitPoint")
    yaman_wait = None
    if isinstance(raw_yaman_wait, dict):
        yx, yz = raw_yaman_wait.get("x"), raw_yaman_wait.get("z")
        if type(yx) in (int, float) and type(yz) in (int, float) and math.isfinite(yx) and math.isfinite(yz):
            yaman_wait = {"x": max(-400.0, min(400.0, float(yx))), "z": max(-400.0, min(400.0, float(yz)))}
    ramazan_mode = data.get("ramazanMode") if data.get("ramazanMode") in ("follow", "wait") else "follow"
    raw_ramazan_wait = data.get("ramazanWaitPoint")
    ramazan_wait = None
    if isinstance(raw_ramazan_wait, dict):
        rx, rz = raw_ramazan_wait.get("x"), raw_ramazan_wait.get("z")
        if type(rx) in (int, float) and type(rz) in (int, float):
            ramazan_wait = {"x": max(-400.0, min(400.0, float(rx))), "z": max(-400.0, min(400.0, float(rz)))}
    raw_omer_wait = data.get("omerWaitPoint")
    omer_wait = None
    if isinstance(raw_omer_wait, dict):
        ox, oz = raw_omer_wait.get("x"), raw_omer_wait.get("z")
        if type(ox) in (int, float) and type(oz) in (int, float):
            omer_wait = {"x": max(-400.0, min(400.0, float(ox))), "z": max(-400.0, min(400.0, float(oz)))}
    raw_wait = data.get("bahadirWaitPoint")
    bahadir_wait = None
    if isinstance(raw_wait, dict):
        wx, wz = raw_wait.get("x"), raw_wait.get("z")
        if type(wx) in (int, float) and type(wz) in (int, float):
            bahadir_wait = {"x": max(-400.0, min(400.0, float(wx))), "z": max(-400.0, min(400.0, float(wz)))}
    raw_homes = data.get("ownedHomes")
    owned_homes = sorted({home for home in raw_homes if home in ("central", "waterfront", "garden")}) if isinstance(raw_homes, list) else []
    return {
        "fitness": fitness,
        "hairColor": hair_color, "outfitColor": outfit_color,
        "hairStyle": hair_style, "outfitStyle": outfit_style,
        "ownedOutfits": owned_outfits, "equippedOutfitId": integer(data.get("equippedOutfitId"), 0, 6, 0), "sportProgress": sport_progress,
        "careerTrack": career_track, "careerChosen": career_chosen,
        "bahadirMode": bahadir_mode,
        "bahadirWaitPoint": bahadir_wait,
        "omerMode": omer_mode,
        "omerWaitPoint": omer_wait,
        "yamanMode": yaman_mode,
        "yamanWaitPoint": yaman_wait,
        "ramazanMode": ramazan_mode,
        "ramazanWaitPoint": ramazan_wait,
        "gender": gender_value,
        "jobsCompleted": integer(data.get("jobsCompleted"), 0, 9999, 0),
        "ownedHomes": owned_homes,
        "collection": collection, "customCars": {
            key: integer(data["customCars"].get(key),0,31,0)
            for key in collection if isinstance(data.get("customCars"),dict)
        },
        "customPaints": {
            key: integer(data["customPaints"].get(key),0,4,0)
            for key in collection if isinstance(data.get("customPaints"),dict) and key in data["customPaints"]
        }, "cityFlags": flags, "bossDefeated": bosses,
        "mayor": data.get("mayor") is True and len(bosses) == 4,
        "selectedFinalCompanion": data.get("selectedFinalCompanion") if data.get("selectedFinalCompanion") in ("Bahadır", "Ömer", "Ramazan", "Yaman") else "",
        "fallenCompanion": data.get("fallenCompanion") if data.get("fallenCompanion") in ("Bahadır", "Ömer", "Ramazan", "Yaman") else "",
        "funeralDone": data.get("funeralDone") is True and data.get("fallenCompanion") in ("Bahadır", "Ömer", "Ramazan", "Yaman"),
        "revision": revision,
        "stage": integer(data.get("stage"), 0, 20, 0),
        "cash": integer(data.get("cash"), 0, 9_999_999, 500),
        "hp": integer(data.get("hp"), 1, 100 + fitness * 12, 100 + fitness * 12),
        "weapon": integer(data.get("weapon"), 0, 5, 1),
        "ammo": inventory("ammo", [0, 10, 24, 4, 6, 14], [0, 10, 24, 4, 6, 14]),
        "stash": inventory("stash", [0, 70, 140, 28, 36, 84], [0, 999, 999, 999, 999, 999]),
        "simTime": integer(data.get("simTime"), 0, 31_536_000, 0),
        "x": max(-450.0, min(450.0, float(data.get("x")))) if type(data.get("x")) in (int, float) and math.isfinite(data.get("x")) else 0.0,
        "z": max(-450.0, min(450.0, float(data.get("z")))) if type(data.get("z")) in (int, float) and math.isfinite(data.get("z")) else 0.0,
        "yaw": max(-1000.0, min(1000.0, float(data.get("yaw")))) if type(data.get("yaw")) in (int, float) and math.isfinite(data.get("yaw")) else 0.0,
        "finalCheckpoint": 2 if data.get("stage")==19 and data.get("finalCheckpoint")==2 else 0,
    }


class Progress:
    def __init__(self, directory):
        self.file = Path(directory) / "progress.json"
        self.backup = Path(directory) / "progress.bak.json"
        self.lock = Lock()
        self.state = None
        self.recovered_from_backup = False
        for index, candidate in enumerate((self.file, self.backup)):
            try:
                self.state = normalize_state(json.loads(candidate.read_text(encoding="utf-8")))
                self.recovered_from_backup = index == 1
                break
            except (OSError, ValueError):
                continue

    def save(self, data):
        state = normalize_state(data)
        with self.lock:
            if self.state and self.state["revision"] >= state["revision"]:
                return
            self.file.parent.mkdir(parents=True, exist_ok=True)
            with NamedTemporaryFile(
                mode="w", encoding="utf-8", prefix="save-", suffix=".json",
                dir=self.file.parent, delete=False,
            ) as output:
                temporary = Path(output.name)
                json.dump(state, output, ensure_ascii=False)
            try:
                if self.file.exists() and self.state is not None and not self.recovered_from_backup:
                    # Write backup atomically before replacing the primary save.
                    with NamedTemporaryFile(
                        mode="wb", prefix="backup-", suffix=".json",
                        dir=self.file.parent, delete=False,
                    ) as backup_output:
                        backup_temp = Path(backup_output.name)
                        backup_output.write(self.file.read_bytes())
                    try:
                        backup_temp.replace(self.backup)
                    finally:
                        backup_temp.unlink(missing_ok=True)
                temporary.replace(self.file)
            finally:
                temporary.unlink(missing_ok=True)
            self.state = state
            self.recovered_from_backup = False


def create_server(page, directory, token=None):
    progress = Progress(directory)
    slot_progress = {number: Progress(Path(directory) / f"slot{number}") for number in range(1, 4)}
    prefix = "/" + (token or secrets.token_urlsafe(18)) + "/"

    class GameHandler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def respond(self, status, payload=b"", content_type="text/plain; charset=utf-8"):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            if payload:
                self.wfile.write(payload)

        def do_GET(self):
            request_path = urlsplit(self.path).path
            music_prefix = prefix + "music/"
            if request_path.startswith(music_prefix):
                name = request_path[len(music_prefix):]
                safe_name = Path(name).name
                if safe_name != name or Path(safe_name).suffix.lower() not in (".mp3", ".ogg"):
                    self.respond(404)
                    return
                music_file = Path(directory) / "music" / safe_name
                try:
                    payload = music_file.read_bytes()
                except OSError:
                    self.respond(404)
                    return
                content_type = mimetypes.guess_type(safe_name)[0] or ("audio/ogg" if safe_name.lower().endswith(".ogg") else "audio/mpeg")
                range_header = self.headers.get("Range", "")
                if range_header.startswith("bytes=") and "," not in range_header:
                    try:
                        first, last = range_header[6:].split("-", 1)
                        start = int(first) if first else max(0, len(payload) - int(last))
                        end = int(last) if first and last else (len(payload)-1 if not last else len(payload)-1)
                        if start < 0 or end < start or start >= len(payload):
                            self.send_response(416)
                            self.send_header("Content-Range", f"bytes */{len(payload)}")
                            self.send_header("Content-Length", "0")
                            self.end_headers()
                            return
                        end = min(end, len(payload)-1)
                        partial = payload[start:end+1]
                        self.send_response(206)
                        self.send_header("Content-Type", content_type)
                        self.send_header("Content-Length", str(len(partial)))
                        self.send_header("Content-Range", f"bytes {start}-{end}/{len(payload)}")
                        self.send_header("Accept-Ranges", "bytes")
                        self.send_header("Cache-Control", "no-store")
                        self.send_header("X-Content-Type-Options", "nosniff")
                        self.end_headers()
                        if partial:
                            self.wfile.write(partial)
                        return
                    except (ValueError, TypeError):
                        pass
                self.send_response(200)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(len(payload)))
                self.send_header("Accept-Ranges", "bytes")
                self.send_header("Cache-Control", "no-store")
                self.send_header("X-Content-Type-Options", "nosniff")
                self.end_headers()
                if payload:
                    self.wfile.write(payload)
                return
            if request_path != prefix:
                self.respond(404)
                return
            saved = json.dumps(progress.state, ensure_ascii=True).replace("<", r"\u003c")
            slots = json.dumps({number: store.state for number, store in slot_progress.items()}, ensure_ascii=True).replace("<", r"\u003c")
            boot = f"<script>window.NEON_BOOT_SAVE={saved};window.NEON_SLOT_SAVES={slots};</script>\n"
            html = page.replace("<body>", "<body>\n" + boot, 1)
            self.respond(200, html.encode("utf-8"), "text/html; charset=utf-8")

        def do_POST(self):
            request_path = urlsplit(self.path).path
            target = progress if request_path == prefix + "save" else None
            if target is None:
                for number, store in slot_progress.items():
                    if request_path == prefix + f"slot{number}/save":
                        target = store
                        break
            if target is None:
                self.respond(404)
                return
            if self.headers.get_content_type() != "application/json":
                self.respond(415)
                return
            try:
                count = int(self.headers.get("Content-Length", "0"))
                if not 0 < count <= 65536:
                    self.respond(413)
                    return
                self.connection.settimeout(3)
                target.save(json.loads(self.rfile.read(count)))
            except (ValueError, UnicodeError):
                self.respond(400)
            except OSError:
                self.respond(503)
            else:
                self.respond(204)

    server = ThreadingHTTPServer(("127.0.0.1", 0), GameHandler)
    return server, f"http://127.0.0.1:{server.server_port}{prefix}"


def main():
    directory = Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "NeonCitySkyline"
    music_directory = directory / "music"
    music_directory.mkdir(parents=True, exist_ok=True)
    music_readme = music_directory / "README.txt"
    if not music_readme.exists():
        music_readme.write_text(
            "Neon City radyo dosyalari\n"
            "Kendi kullanimina uygun MP3/OGG dosyalarini buraya koyabilirsin:\n"
            "Her istasyon icin .ogg veya .mp3 kullanabilirsin: radio1, radio2, radio3.\n"
            "Bu paket telifli muzik dosyasi icermez. Dosya yoksa eski oyun ici radyo tonu kullanilir.\n",
            encoding="utf-8",
        )
    server, url = create_server(PAGE, directory)
    print("Neon City – yerel şehir ağı ve çevrim dışı yoldaş sistemiyle açılıyor.")
    print("Tarayıcı açılmazsa bu adresi aç:", url)
    print("Kayıtların çalışması için oyun sırasında bu program açık kalsın.")
    webbrowser.open(url)
    try:
        with server:
            server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()