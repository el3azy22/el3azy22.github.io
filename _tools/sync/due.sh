#!/usr/bin/env bash
# هل مزامنة اليوم باقية؟ اليوم يبدا 1:23 UTC (5:23 الصبح بالإمارات)، وGitHub يأخّر الجدول لين 19 ساعة (17 ديسمبر).
#   due.sh start : تستخدمها السلسلة (fans-live) كل دورة: تشغّل sync.yml لو ما نجحت اليوم ولا هي شغالة، و3 محاولات بالكثير
#                  ولو المزامنة نجحت وشبكة الدوري ما تحدثت بعدها (grid.yml)، يشغّلها
#   due.sh done  : يستخدمها تشغيل الجدول المتأخر: يرجع 0 لو مزامنة اليوم خلصت بنجاح (فيوقف بدون تكرار)
# يحتاج GH_TOKEN وGH_REPO. لو GitHub ما رد: start ما يشغّل شي (يجرب الدورة الجاية)، وdone يرجع 1 (المزامنة تكمل).
NOW=${NOW:-$(date -u +%s)}
since=$(date -u -d "$(date -u -d "@$NOW" +%F) 01:23" +%s)
[ "$NOW" -lt "$since" ] && since=$(( since - 86400 ))
runs=$(gh api "repos/$GH_REPO/actions/workflows/sync.yml/runs?per_page=50&created=%3E%3D$(date -u -d "@$since" +%FT%TZ)" \
  --jq '.workflow_runs[]|"\(.id) \(.created_at) \(.status) \(.conclusion)"') || { echo "ما قدرنا نقرا تشغيلات المزامنة"; exit 1; }
runs=$(echo "$runs" | grep -v "^${GITHUB_RUN_ID:-x} " | grep .)
ok=$(echo "$runs" | grep -c " completed success$")
live=$(echo "$runs" | grep . | grep -vc " completed ")
all=$(echo "$runs" | grep -c .)
echo "المزامنة من $(date -u -d "@$since" +%FT%TZ): نجحت $ok · شغالة $live · الكل $all"
case "$1" in
  done) [ "$ok" -gt 0 ] ;;
  start)
    if [ "$ok" -gt 0 ]; then
      at=$(echo "$runs" | grep " completed success$" | head -1 | cut -d' ' -f2)
      [ $(( NOW - $(date -u -d "$at" +%s) )) -lt 1800 ] && exit 0     # المزامنة حوالي 10 دقايق، والشبكة تنطلق بعدها بروحها
      g=$(gh api "repos/$GH_REPO/actions/workflows/grid.yml/runs?per_page=1&created=%3E%3D$at" --jq .total_count) || exit 1
      [ "$g" = 0 ] && gh workflow run grid.yml --ref main && echo "شغّلنا الشبكة بعد المزامنة"
      exit 0
    fi
    if [ "$live" -gt 0 ] || [ "$all" -ge 3 ]; then exit 0; fi
    gh workflow run sync.yml --ref main && echo "شغّلنا المزامنة اليومية" ;;
  *) echo "start أو done"; exit 2 ;;
esac
