"""현재 Git 브랜치의 개발 활동 보고서를 만들어 브라우저에서 엽니다."""
from collections import Counter
from datetime import datetime, timedelta, timezone
from html import escape
from pathlib import Path
import subprocess
import sys
import tempfile
import webbrowser

KST = timezone(timedelta(hours=9))


def git(*args):
    return subprocess.run(['git', *args], check=True, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, text=True, encoding='utf-8').stdout.strip()


def main():
    try:
        root = Path(git('rev-parse', '--show-toplevel'))
        branch = git('rev-parse', '--abbrev-ref', 'HEAD')
        lines = git('log', '--format=%aI%x09%cI').splitlines()
        if not lines:
            raise ValueError('커밋 기록이 없습니다.')
        commits = [(datetime.fromisoformat(a), datetime.fromisoformat(c))
                   for a, c in (line.split('\t') for line in lines)]
        days = Counter(a.astimezone(KST).date() for a, _ in commits)
        today = datetime.now(KST).date()
        start = min(days)
        end = max(today, max(days))
        count_days = (end - start).days + 1
        peak_day = max(sorted(days), key=days.get)
        anomalies = sum(1 for a, c in commits if a.astimezone(KST).date() > today or abs((c-a).total_seconds()) >= 86400)
        chart_width, chart_height, baseline = 820, 255, 278
        step = chart_width / count_days
        max_count = max(days.values())
        bars = []
        for i in range(count_days):
            day = start + timedelta(days=i)
            value = days.get(day, 0)
            if value:
                height = value / max_count * chart_height
                bars.append(f'<rect x="{48+i*step:.2f}" y="{baseline-height:.2f}" width="{max(1,step-1):.2f}" height="{height:.2f}" rx="1" fill="#365fda"><title>{day}: {value}회</title></rect>')
        total = len(commits)
        date_format = lambda day: f'{day.year}. {day.month}. {day.day}.'
        page = f'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Git 개발 활동 보고서</title>
<style>body{{margin:0;background:#f2f5ff;color:#172136;font-family:Malgun Gothic,Segoe UI,sans-serif}}main{{max-width:1150px;margin:40px auto;padding:0 24px}}.eyebrow{{color:#4264c8;font-size:12px;letter-spacing:2px;font-weight:bold}}h1{{margin:8px 0;font-size:36px}}.muted{{color:#748098;font-size:13px}}.top{{display:flex;justify-content:space-between;align-items:end}}button{{border:0;border-radius:9px;background:#e9efff;color:#3156ae;padding:11px 17px;cursor:pointer}}.stats{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:25px 0 18px}}.card,.panel{{background:white;border-radius:17px;padding:21px;box-shadow:0 5px 20px #243a7110}}.label{{color:#7f899d;font-size:12px;font-weight:bold}}.value{{font-size:26px;font-weight:800;margin-top:8px}}.content{{display:grid;grid-template-columns:2fr 1fr;gap:16px}}.panel h2{{font-size:17px;margin:0 0 16px}}svg{{width:100%;height:auto}}.item{{background:#f8faff;border:1px solid #e8ecf3;border-radius:10px;padding:13px;margin:9px 0}}.item strong{{display:block;margin-top:4px}}.foot{{font-size:12px;line-height:1.6;color:#748098}}@media(max-width:700px){{.stats{{grid-template-columns:repeat(2,1fr)}}.content{{grid-template-columns:1fr}}}}@media print{{button{{display:none}}body{{background:white}}main{{margin:0}}}}</style></head>
<body><main><div class="top"><div><div class="eyebrow">GIT REPOSITORY AUDIT</div><h1>Git 개발 활동 보고서</h1><div class="muted">{escape(root.name)} · {escape(branch)} 브랜치 · 한국 시간 기준</div></div><button onclick="window.print()">PDF / 인쇄</button></div>
<div class="stats"><div class="card"><div class="label">첫 커밋</div><div class="value">{date_format(start)}</div></div><div class="card"><div class="label">보고서 기준일</div><div class="value">{date_format(today)}</div></div><div class="card"><div class="label">관찰 기간</div><div class="value">{count_days}일</div></div><div class="card"><div class="label">전체 커밋</div><div class="value">{total}회</div></div></div>
<div class="content"><section class="panel"><h2>일별 커밋 추이 <span class="muted">　0회 날짜 포함</span></h2><svg viewBox="0 0 900 320" role="img" aria-label="일별 커밋 수 막대그래프"><line x1="48" y1="278" x2="868" y2="278" stroke="#d8dfea"/><text x="5" y="24" font-size="12" fill="#7e899e">{max_count}</text><text x="25" y="282" font-size="12" fill="#7e899e">0</text>{''.join(bars)}<text x="48" y="305" font-size="12" fill="#7e899e">{start}</text><text x="790" y="305" font-size="12" fill="#7e899e">{end}</text></svg><div class="foot">막대에 마우스를 올리면 해당 날짜와 커밋 수를 볼 수 있습니다.</div></section>
<section class="panel"><h2>활동 요약</h2><div class="item"><span class="label">가장 활발한 날</span><strong>{peak_day} · {days[peak_day]}회</strong></div><div class="item"><span class="label">활동일</span><strong>{len(days)}일 ({len(days)/count_days*100:.1f}%)</strong><span class="muted">전체 관찰 기간 대비</span></div><div class="item"><span class="label">하루 / 활동일 평균</span><strong>{total/count_days:.2f} / {total/len(days):.2f}회</strong></div><div class="item"><span class="label">시각 이상 신호</span><strong>{anomalies}건</strong><span class="foot">미래 작성 또는 작성·반영 시각이 24시간 이상 차이. 이상 신호가 곧 조작을 의미하지는 않습니다.</span></div></section></div><p class="foot">현재 브랜치에서 도달 가능한 커밋의 작성 시각을 한국 시간으로 집계했습니다. 관찰 기간은 첫 커밋일부터 기준일까지 양 끝을 포함합니다. 커밋의 작성자 전체가 포함됩니다.</p></main></body></html>'''
        output = root / 'git-audit-report.html'
        output.write_text(page, encoding='utf-8')
        print(f'보고서: {output}\n브랜치: {branch} | 커밋: {total}회 | 첫 커밋: {start}')
        if max(days) > today:
            print('주의: 미래 날짜의 커밋이 있어 그래프 범위를 마지막 커밋일까지 확장했습니다.')
        webbrowser.open(output.as_uri())
    except (subprocess.CalledProcessError, FileNotFoundError, ValueError) as exc:
        print(f'보고서를 만들지 못했습니다. Git 저장소 폴더와 Git 설치를 확인하세요: {exc}', file=sys.stderr)
        guide = Path(tempfile.gettempdir()) / 'git-audit-안내.html'
        guide.write_text('''<!doctype html><html lang="ko"><meta charset="utf-8">
<title>Git 저장소 확인 안내</title><body style="font-family:Malgun Gothic,sans-serif;line-height:1.8;margin:3em">
<h1>Git 저장소를 확인해 주세요</h1>
<p>보고서를 만들 수 없습니다. 프로젝트의 Git 저장소 폴더에서 PowerShell을 열었는지 확인하세요.</p>
<ol><li>프로젝트 폴더에 audit.py를 넣고 해당 폴더에서 PowerShell을 엽니다.</li>
<li>Python과 Git이 설치되어 있는지 확인합니다.</li>
<li><code>python audit.py</code>를 다시 실행합니다.</li></ol>
<p>저장소에 커밋이 없는 경우에도 보고서를 만들 수 없습니다.</p></body></html>''', encoding='utf-8')
        webbrowser.open(guide.as_uri())
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
