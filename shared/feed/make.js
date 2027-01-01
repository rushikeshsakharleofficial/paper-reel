// Carousel (1080x1350) and stories (1080x1920) as PNG. usage, from the day folder: node src/make.js
const fs = require("fs"), path = require("path"), {chromium} = require("playwright");
const nm = path.resolve(__dirname, "../../../node_modules/@fontsource");
const img = (n) => "data:image/png;base64," + fs.readFileSync(path.join(__dirname, "cast", n + ".png")).toString("base64");
const font = (f, w) => `@font-face{font-family:${f};font-weight:${w};src:url(data:font/woff2;base64,${fs.readFileSync(`${nm}/${f.toLowerCase()}/files/${f.toLowerCase()}-latin-${w}-normal.woff2`).toString("base64")})}`;
const css = `${font("Fraunces", 900)}${font("Inter", 600)}${font("Inter", 800)}
*{box-sizing:border-box;margin:0}body{width:1080px}
.s{position:relative;width:1080px;height:1350px;overflow:hidden;background:#d9cbb0;color:#101522;font:600 40px/1.35 Inter}
.story{height:1920px}
.wall{position:absolute;left:0;right:0;background:#c49a6c;border-top:12px solid #8a5a3b}
.desk{position:absolute;left:0;right:0;bottom:0;background:#6f4a37;border-top:26px solid #8f6146;box-shadow:0 -10px 24px rgba(40,20,5,.35)}
.grain{position:absolute;inset:0;mix-blend-mode:multiply;pointer-events:none;background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence baseFrequency='.8' numOctaves='3'/></filter><rect width='300' height='300' filter='url(%23n)' opacity='.16'/></svg>")}
.p{position:absolute;filter:drop-shadow(10px 12px 10px rgba(50,28,8,.4))}
.card{position:absolute;left:60px;right:60px;background:#F5F0E6;border-radius:18px;padding:40px 42px;box-shadow:0 14px 26px rgba(40,20,5,.35)}
h1{font:900 98px/1.04 Fraunces}h2{font:900 78px/1.06 Fraunces}.red{color:#c2402c}
.sub{margin-top:20px;font:600 42px/1.32 Inter}
.path{display:inline-block;background:#44E3B3;font:800 46px/1 "DejaVu Sans Mono";padding:16px 26px;border-radius:12px;margin-bottom:24px}
.term{position:absolute;left:60px;right:60px;background:#101a2e;border:10px solid #2a2320;border-radius:22px;color:#F5F0E6;font:400 38px/1.55 "DejaVu Sans Mono";padding:72px 34px 26px;box-shadow:0 14px 26px rgba(40,20,5,.4);white-space:pre}
.term:before{content:"";position:absolute;left:26px;top:24px;width:20px;height:20px;border-radius:50%;background:#e5533d;box-shadow:32px 0 #FFC36C,64px 0 #44E3B3}
.g{color:#44E3B3}.a{color:#FFC36C}
.n{position:absolute;top:44px;right:60px;font:800 34px Inter;background:#101522;color:#F5F0E6;border-radius:30px;padding:10px 24px}
.h{position:absolute;left:60px;bottom:36px;font:800 34px Inter;color:#F5F0E6}
.next{position:absolute;right:60px;bottom:36px;font:800 34px Inter;color:#FFC36C}
table{width:100%;border-collapse:collapse;font:600 41px/1.2 Inter}td{padding:18px 0;border-bottom:3px dashed #c9bda3}td:last-child{text-align:right;font:700 42px "DejaVu Sans Mono";color:#0d6b52}tr:last-child td{border:0}`;
const TOTAL = 9;
const P = (n, x, bottom, w) => `<img class="p" src="${img(n)}" style="left:${x}px;bottom:${bottom - .14 * w}px;width:${w}px">`;
const desk = (h) => `<div class="desk" style="height:${h}px"></div>`;
const slide = (i, body) => `<div class="s"><div class="wall" style="top:760px;bottom:0"></div>${body}<div class="n">${i}/${TOTAL}</div><div class="h">@sysupdate</div>${i < TOTAL ? '<div class="next">Swipe &rarr;</div>' : ""}<div class="grain"></div></div>`;
const step = (i, p, title, sub, term, who, x) => slide(i, `<div class="card" style="top:110px"><div class="path">${p}</div><h2>${title}</h2><div class="sub">${sub}</div></div>${P(who, x, 330, 530)}${desk(330)}<div class="term" style="bottom:112px">${term}</div>`);
const slides = [
  slide(1, `<div class="card" style="top:130px"><h1>SERVER DOWN.<br><span class="red">KAUN SA FOLDER?</span></h1><div class="sub">Linux mein C: drive nahi hoti. 6 folders yaad rakho.</div></div>${P("m_panic", 0, 170, 620)}${P("p_one", 480, 170, 590)}${desk(170)}`),
  slide(2, `<div class="card" style="top:130px"><h2>C: DRIVE NAHI.<br><span class="red">BAS EK TREE.</span></h2><div class="sub">Sab kuch <b>/</b> se shuru hota hai. Galat folder mein dhoondoge, toh raat wahin nikal jaayegi.</div></div><div class="term" style="top:610px;right:600px"><span class="a">/</span>\n├─ var\n├─ etc\n├─ proc\n├─ home\n├─ tmp\n└─ boot</div>${P("m_think", 460, 170, 640)}${desk(170)}`),
  step(3, "/var/log", "KYA TOOTA?", "Pehle yahin dekho. Sabse naya log sabse upar.", `<span class="g">$ ls -lt /var/log | head</span>`, "p_calm", 480),
  step(4, "/etc", "SETTING KISNE BADLI?", "Services ki config yahan hai. Pichle 24 ghante ki changes nikalo.", `<span class="g">$ sudo find /etc -type f -mtime -1</span>`, "m_doubt", 275),
  step(5, "/proc", "ABHI KYA CHAL RAHA HAI?", "Yeh files disk par nahi hain. Kernel live banata hai.", `<span class="g">$ cat /proc/loadavg</span>\n6.07 2.68 1.02 7/311 23484`, "p_one", 480),
  step(6, "/home &nbsp;vs&nbsp; /root", "DO ROOT? CONFUSE MAT HONA.", "<b>/</b> poore system ka root hai.<br><b>/root</b> sirf root user ka ghar hai.", `/home/meera  <span class="a">normal user</span>\n/root        <span class="a">root user</span>`, "m_happy", 20),
  step(7, "/boot", "<span class='red'>RUKO!</span> ISKO MAT CHHUO.", "Kernel yahan rehta hai. Haath se delete kiya, toh agli baar server start nahi hoga.", `<span class="g">$ ls /boot</span>   <span class="a"># sirf dekho</span>`, "p_stop", 275),
  slide(8, `<div class="card" style="top:130px"><h2>SCREENSHOT LE LO</h2><table style="margin-top:24px"><tr><td>Error / logs</td><td>/var/log</td></tr><tr><td>Config</td><td>/etc</td></tr><tr><td>Live system info</td><td>/proc</td></tr><tr><td>Users ki files</td><td>/home</td></tr><tr><td>Root user ka ghar</td><td>/root</td></tr><tr><td>Temporary files</td><td>/tmp</td></tr><tr><td>Kernel (mat chhuo)</td><td>/boot</td></tr></table></div>${P("m_laugh", 90, 170, 300)}${P("p_happy", 680, 170, 300)}${desk(170)}`),
  slide(9, `<div class="card" style="top:130px"><h2>US DOST KO BHEJO</h2><div class="sub" style="font-size:48px">jo Linux mein aaj bhi <b class="red">C: drive</b> dhoondta hai 😅</div></div>${P("m_laugh", -30, 170, 760)}${P("p_happy", 420, 170, 720)}${desk(170)}`),
];
const story = (title, sub, cast) => `<div class="s story"><div class="wall" style="top:940px;bottom:0"></div><div class="card" style="top:270px"><h1 style="font-size:88px">${title}</h1><div class="sub" style="font-size:46px">${sub}</div></div>${cast}${desk(800)}<div class="grain"></div></div>`;
const stories = [
  story("SUBAH 10 BAJE.<br><span class='red'>SERVER DOWN.</span>", "Pehle kaun sa folder khologe?", P("m_panic", 220, 800, 640)),
  story("ROOT LOCKED.<br><span class='red'>GRUB LOCKED.</span>", "Dono password bhool gaye. Reinstall karoge?", P("m_doubt", -20, 800, 590) + P("p_stop", 500, 800, 590)),
  story("PASSWORD SAHI.<br><span class='red'>LOGIN FAIL?</span>", "Screen par: Login incorrect. Culprit kaun?", P("m_think", -10, 800, 600) + P("p_one", 490, 800, 600)),
  story("SABSE DARAWNA<br><span class='red'>SERVER ERROR?</span>", "Mujhe batao. Agla reel usi par banega.", P("m_happy", -10, 800, 600) + P("p_happy", 490, 800, 600)),
];
(async () => {
  const b = await chromium.launch(), pg = await b.newPage({viewport: {width: 1080, height: 1920}});
  await pg.setContent(`<style>${css}</style>${slides.join("")}${stories.join("")}`);
  await pg.evaluate(() => document.fonts.ready);
  // text must stay inside its card, and the card must not cover the terminal
  const bad = await pg.evaluate(() => [...document.querySelectorAll(".s")].flatMap((s, i) => {
    const c = s.querySelector(".card"), t = s.querySelector(".term");
    const out = [...s.querySelectorAll(".card,.term")].filter((e) => e.scrollWidth > e.clientWidth + 1).map(() => `overflow ${i + 1}`);
    const low = c.getBoundingClientRect().bottom - 36;  // heads start about 11% down the cut-out
    for (const e of s.querySelectorAll(".p")) { const q = e.getBoundingClientRect(); if (q.top + .11 * q.height < low) out.push(`head on text ${i + 1}`); }
    return t && c.getBoundingClientRect().bottom > t.getBoundingClientRect().top ? [...out, `overlap ${i + 1}`] : out;
  }));
  const el = await pg.$$(".s");
  for (let i = 0; i < el.length; i++) await el[i].screenshot({path: i < slides.length ? `carousel/${i + 1}.png` : `stories/${i - slides.length + 1}.png`});
  await b.close();
  console.log(bad.length ? bad.join("\n") : `OK ${el.length}`);
  process.exit(bad.length ? 1 : 0);
})();
