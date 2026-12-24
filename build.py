"""Build the 주말숙소 link page (index.html) from stays.json. Newest stay is shown first.

usage: python build.py            (run inside this folder)
To add a stay: add an entry to stays.json (+ a photo in photos/), then run again.
"""
import json, html
from pathlib import Path

here = Path(__file__).parent
d = json.loads((here / "stays.json").read_text(encoding="utf-8"))
stays = sorted(d["stays"], key=lambda s: (s.get("pin", False), s["no"]), reverse=True)  # "pin": true puts a stay on top
assert all(s["link"].startswith("https://") for s in stays), "every stay needs an https link"
nos = [s["no"] for s in stays if "rank" not in s]  # a ranking video lists several stays under one number
assert len(set(nos)) == len(nos), "stay numbers must be unique"
e = html.escape

cards = "\n".join(f"""
  <a class="card{' new' if i == 0 else ''}" data-no="{s['no']}" data-q="{s['no']} {e(s['name'])} {e(s['region'])} {e(s['hook'])} {e(s.get('keywords',''))}"
     href="{e(s['link'])}" rel="sponsored">
    <span class="no">{s['no']}</span>
    <img src="photos/{e(s['photo'])}" alt="{e(s['name'])}" loading="lazy">
    <div class="txt"><span class="region">{e(s['region'])}</span>
      <b>{e(s['name'])}</b><span class="hook">{e(s['hook'])}</span></div>
    <span class="go">할인가 보기 ›</span>
  </a>""" for i, s in enumerate(stays))

page = f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(d['title'])} · 숙소 모아보기</title>
<meta name="description" content="{e(d['bio'])}">
<link rel="icon" href="photos/profile.png">
<style>
@font-face{{font-family:P;src:url(https://cdn.jsdelivr.net/gh/projectnoonnu/pretendard@1.0/Pretendard-Bold.woff2);font-weight:700}}
@font-face{{font-family:P;src:url(https://cdn.jsdelivr.net/gh/projectnoonnu/pretendard@1.0/Pretendard-ExtraBold.woff2);font-weight:800}}
@font-face{{font-family:P;src:url(https://cdn.jsdelivr.net/gh/projectnoonnu/pretendard@1.0/Pretendard-Regular.woff2);font-weight:400}}
*{{box-sizing:border-box}}
body{{margin:0;font-family:P,system-ui,sans-serif;background:linear-gradient(180deg,#dff4ff,#fff7ea);color:#14212b;min-height:100vh}}
main{{max-width:480px;margin:0 auto;padding:36px 18px 40px}}
header{{text-align:center;margin-bottom:24px}}
header img{{width:92px;height:92px;border-radius:50%;box-shadow:0 6px 20px #0002}}
h1{{font-weight:800;font-size:26px;margin:12px 0 4px}}
header p{{margin:0;color:#4a5a66;font-size:15px}}
.card{{display:flex;align-items:center;gap:12px;background:#fff;border-radius:18px;padding:10px;margin:12px 0;
  text-decoration:none;color:inherit;box-shadow:0 4px 14px #0b3a5a14;transition:transform .15s}}
.card:active,.card:hover{{transform:translateY(-2px)}}
.card img{{width:84px;height:84px;object-fit:cover;border-radius:12px;flex:none}}
.txt{{display:flex;flex-direction:column;gap:2px;flex:1;min-width:0}}
.region{{font-size:12px;color:#0a84c6;font-weight:700}}
.txt b{{font-size:17px;font-weight:800}}
.hook{{font-size:13px;color:#56656f}}
.go{{font-size:13px;font-weight:700;color:#fff;background:#0aa3ef;border-radius:99px;padding:7px 11px;flex:none}}
.new{{outline:3px solid #ffd400}}
.new .region::after{{content:" · NEW";color:#e0a800}}
.yt{{display:block;text-align:center;margin:22px 0 0;padding:14px;border-radius:14px;background:#ff2d2d;color:#fff;font-weight:800;text-decoration:none}}
.card{{position:relative}}
.no{{position:absolute;left:4px;top:4px;z-index:1;min-width:30px;height:30px;padding:0 8px;border-radius:99px;background:#14212b;
  color:#fff;font-weight:800;font-size:15px;display:flex;align-items:center;justify-content:center;box-shadow:0 2px 6px #0004}}
.search{{position:sticky;top:10px;z-index:5;display:flex;gap:8px;background:#fff;border-radius:16px;padding:8px 8px 8px 14px;
  box-shadow:0 6px 18px #0b3a5a22;margin-bottom:6px}}
.search input{{flex:1;border:0;outline:0;font:700 17px P,system-ui,sans-serif;min-width:0}}
.search button{{border:0;border-radius:12px;background:#0aa3ef;color:#fff;font:800 15px P,system-ui,sans-serif;padding:0 16px}}
.hint{{text-align:center;font-size:13px;color:#4a5a66;margin:0 0 4px}}
.hit{{outline:3px solid #0aa3ef;animation:pop .5s}}
@keyframes pop{{50%{{transform:scale(1.03)}}}}
.empty{{display:none;text-align:center;color:#7a8790;padding:20px 0}}
.ad{{background:#fff3cd;border:2px solid #ff8a00;border-radius:14px;padding:12px 14px;margin:0 0 18px;font-size:16px;font-weight:800;color:#222;line-height:1.45;text-align:center}}
.ad span{{display:inline-block;background:#e8340c;color:#fff;border-radius:6px;padding:1px 8px;margin-right:6px}}
footer{{margin-top:22px;font-size:11.5px;color:#7a8790;text-align:center;line-height:1.5}}
</style></head>
<body><main>
<p class="ad"><span>광고</span>{e(d['disclosure'])}</p>
<header><img src="photos/profile.png" alt=""><h1>{e(d['title'])}</h1><p>{e(d['bio'])}</p></header>
<p class="hint">영상에서 본 <b>숙소 번호</b>나 이름을 검색하세요</p>
<form class="search" onsubmit="go();return false">
  <input id="q" type="search" inputmode="search" placeholder="번호 · 숙소명 · 지역 · 키워드 (예: {stays[0]['no']}, 제주, 오션뷰)" aria-label="숙소 번호 또는 이름 검색" oninput="filter()">
  <button>검색</button>
</form>
<div id="list">{cards}
</div>
<p class="empty" id="empty">찾는 숙소가 없어요. 번호를 다시 확인해 주세요.</p>
<a class="yt" href="{e(d['youtube'])}">▶ 주말숙소 유튜브 구독하기</a>
<footer>가격·객실 운영은 날짜에 따라 달라질 수 있어요.</footer>
</main>
<script>
const cards=[...document.querySelectorAll('.card')], q=document.getElementById('q');
function filter(){{
  const t=q.value.trim().replace(/번$/,'');
  let n=0;
  cards.forEach(c=>{{
    // a bare number matches that stay number exactly; words match name/region/description
    const ok=!t || (/^\\d+$/.test(t) ? c.dataset.no===t : c.dataset.q.includes(t));
    c.style.display=ok?'':'none'; c.classList.remove('hit'); if(ok)n++;
  }});
  document.getElementById('empty').style.display=n?'none':'block';
  return n;
}}
function go(){{
  if(filter()===1){{const c=cards.find(c=>c.style.display!=='none'); c.classList.add('hit'); c.scrollIntoView({{block:'center',behavior:'smooth'}});}}
  q.blur();
}}
// direct link: .../#2 or ?n=2 opens with stay 2 found
const pre=(location.hash.slice(1)||new URLSearchParams(location.search).get('n')||'').replace(/^n/,'');
if(pre){{q.value=pre; go();}}
</script>
</body></html>
"""
(here / "index.html").write_text(page, encoding="utf-8")
missing = [s["photo"] for s in stays if not (here / "photos" / s["photo"]).exists()]
print(f"index.html: {len(stays)} stays", "| missing photos: " + ", ".join(missing) if missing else "")
