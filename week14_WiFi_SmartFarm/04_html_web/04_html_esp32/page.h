#pragma once
const char PAGE[] PROGMEM = R"WEBPAGE(
<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ESP32 LED 제어</title>
<style>
body{font-family:system-ui,sans-serif;background:#eef5ef;padding:24px;color:#18382d}
main{max-width:460px;margin:auto;background:white;border-radius:16px;padding:24px}
button{padding:12px 20px;margin:4px;border:0;border-radius:8px;background:#176b4b;color:white;font-size:16px}
#lamp{display:inline-block;width:25px;height:25px;border-radius:50%;background:#888;vertical-align:middle;margin-right:10px}
#lamp.on{background:#32c65e;box-shadow:0 0 10px #32c65e}
</style>
</head>
<body>
<main>
<h1>ESP32 LED 제어</h1>
<p id="mode">연결 확인 중</p>
<p><span id="lamp"></span>LED 상태: <strong id="state">OFF</strong></p>
<button onclick="setLED(true)">ON</button>
<button onclick="setLED(false)">OFF</button>
<p id="message">버튼을 눌러 보세요.</p>
</main>
<script>
const demo = location.protocol === 'file:';
const show = on => {
  document.querySelector('#state').textContent = on ? 'ON' : 'OFF';
  document.querySelector('#lamp').classList.toggle('on', on);
};
document.querySelector('#mode').textContent = demo ? 'PC 화면 연습 (실물 LED 연결 안 됨)' : 'ESP32 웹서비스';
async function setLED(on){
  if(demo){show(on); return;}
  try{
    const r = await fetch(on ? '/on' : '/off', {method:'POST'});
    if(!r.ok) throw Error(r.status);
    show((await r.json()).on);
    document.querySelector('#message').textContent='실제 보드 응답 확인';
  }catch(e){document.querySelector('#message').textContent='연결 오류: '+e.message;}
}
if(!demo) fetch('/state').then(r=>r.json()).then(d=>show(d.on))
  .catch(()=>document.querySelector('#message').textContent='상태 조회 실패');
</script>
</body>
</html>
)WEBPAGE";
