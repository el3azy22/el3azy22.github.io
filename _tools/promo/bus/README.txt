فيديو إطلاق «باص الفريق» (35.5 ث · 1080x1920 · 30fps) — 16 ديسمبر 2026
التشغيل (مجلد العمل /home/claude/promo_bus فيه node_modules/gsap):
  1) سيرفر للمستودع: (من جذر المستودع) python3 -m http.server 8765
     وسيرفر ثاني من /home/claude على 8766 (stage.html يقرا /el3azy22.github.io/...)
  2) لقطات اللعب الحقيقية بوقت مُتحكم فيه (سائق آلي يلتزم بالسرعة ويوقف في المحطات):
     python3 cap.py ain_A ain 190 c1 0.30
     python3 cap.py wasl_A wasl 200 c2 0.45
     python3 cap.py khorfakkan_A khorfakkan 200 c3 0.30
     python3 cap.py jazira_A jazira 230 c4 0.955 '#sq{visibility:hidden!important}'
  3) sh rend.sh  ← يصوّر stage.html إطار إطار ويركّب الموسيقى (the-emirati-football-story من 6.1 ث لين نهايتها الطبيعية)
