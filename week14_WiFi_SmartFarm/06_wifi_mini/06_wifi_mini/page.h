#pragma once
const char PAGE[] PROGMEM = R"WEBPAGE(
<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ESP32 Wi-Fi 미니 제어기</title>
<style>
body{font-family:system-ui,sans-serif;background:#edf5f0;color:#173d2b;margin:16px}
main{max-width:640px;margin:auto}.card{background:#fff;border-radius:12px;padding:16px;margin:12px 0}
.row{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:12px 0}
.lamp{width:22px;height:22px;border-radius:50%;background:#9ca3af;display:inline-block}
.lamp.on{background:#22c55e;box-shadow:0 0 9px #22c55e}
button{font-size:17px;padding:12px 20px;border:0;border-radius:8px;background:#166b47;color:white}
button.off{background:#475569}#status{font-size:14px}
</style></head><body><main>
<h1>ESP32 Wi-Fi 미니 제어기</h1><p id="status">연결 확인 중</p>
<section class="card"><h2>LED 3개 제어</h2>
<div class="row"><span id="lamp1" class="lamp"></span><b id="led1">LED 1 OFF</b><button onclick="led(1,true)">ON</button><button class="off" onclick="led(1,false)">OFF</button></div>
<div class="row"><span id="lamp2" class="lamp"></span><b id="led2">LED 2 OFF</b><button onclick="led(2,true)">ON</button><button class="off" onclick="led(2,false)">OFF</button></div>
<div class="row"><span id="lamp3" class="lamp"></span><b id="led3">LED 3 OFF</b><button onclick="led(3,true)">ON</button><button class="off" onclick="led(3,false)">OFF</button></div>
<p>실물 BTN1~3을 누르면 해당 LED가 반전됩니다.</p></section>
<section class="card"><h2>수동 부저 멜로디</h2><p id="music">정지</p>
<button onclick="music(true)">시작</button><button class="off" onclick="music(false)">정지</button></section>
</main><script>
const demo=location.protocol==='file:';
let state={led:[false,false,false],playing:false};
function draw(){
 state.led.forEach((on,i)=>{document.querySelector('#lamp'+(i+1)).classList.toggle('on',on);document.querySelector('#led'+(i+1)).textContent='LED '+(i+1)+' '+(on?'ON':'OFF');});
 document.querySelector('#music').textContent=state.playing?'재생 중':'정지';
 document.querySelector('#status').textContent=demo?'PC 미리보기 (실물 동작 없음)':'ESP32 연결됨';
}
let queue=Promise.resolve(),pending=0;
function send(path,method='GET'){
 if(method==='GET'&&pending)return;
 pending++;
 queue=queue.then(async()=>{
 try{const r=await fetch(path,{method,cache:'no-store'});if(!r.ok)throw Error(r.status);state=await r.json();draw();}
 catch(e){document.querySelector('#status').textContent='연결 오류: '+e.message;}
 finally{pending--;}
 });
 return queue;
}
function led(n,on){if(demo){state.led[n-1]=on;draw();}else send('/api/led?n='+n+'&on='+(on?1:0),'POST');}
function music(on){if(demo){state.playing=on;draw();}else send('/api/music?on='+(on?1:0),'POST');}
draw();if(!demo){send('/api/state');setInterval(()=>send('/api/state'),750);}
</script></body></html>
)WEBPAGE";
