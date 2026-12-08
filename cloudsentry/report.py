import html, time
from .core import SEV_ORDER

ICON = {"CRITICAL": "🟥", "HIGH": "🟧", "MEDIUM": "🟨", "LOW": "🟦"}

def pr_comment(sha, new, existing, fixed, expl, threshold="HIGH"):
    fail = any(SEV_ORDER[f["severity"]] >= SEV_ORDER[threshold] for f in new)
    l = [f"## 🛡️ CloudSentry scan — commit `{sha[:7]}`",
         f"**Check result: {'❌ FAILED' if fail else '✅ PASSED'}** · {len(new)} new · {len(existing)} existing · {len(fixed)} fixed", ""]
    if new:
        l += ["| Severity | Where | Issue |", "|---|---|---|"]
        for f in new:
            loc = f["file"] + (f":{f['line_start']}" if f["line_start"] else "")
            l.append(f"| {ICON[f['severity']]} {f['severity']} | `{loc}` | {f['message']} |")
        l.append("")
        for f in new[:3]:
            e = expl(f)
            l += [f"<details><summary>How to fix: {f['rule_id']}</summary>", "",
                  f"- **What:** {e['what_is_wrong']}", f"- **Why:** {e['why_it_matters']}", f"- **Fix:** {e['how_to_fix']}"]
            if e.get("fixed_code"): l += ["```", e["fixed_code"], "```"]
            l += [f"_{e['label']}_", "</details>", ""]
    else:
        l.append("No new findings introduced by this change. 🎉")
    l.append(f"_Existing findings are not repeated here (new-only comments to reduce noise)._")
    return "\n".join(l), fail

def fmt_dur(s):
    return f"{int(s//86400)}d {int(s%86400//3600)}h" if s >= 3600 else f"{int(s//60)}m"

def dashboard_html(repo, scans, incidents, findings, expl):
    e = html.escape
    last = scans[-1]
    open_inc = [i for i in incidents if i["status"] != "RESOLVED"]
    res = [i for i in incidents if i["status"] == "RESOLVED"]
    mttr = (sum(i["resolved_ts"] - i["opened_ts"] for i in res) / len(res)) if res else None
    col = {"CRITICAL": "#b91c1c", "HIGH": "#ea580c", "MEDIUM": "#ca8a04", "LOW": "#2563eb"}
    rows = ""
    for f in findings:
        x = expl(f)
        loc = e(f["file"]) + (f":{f['line_start']}" if f["line_start"] else "")
        rows += (f"<tr><td><span class=b style='background:{col[f['severity']]}'>{f['severity']}</span></td><td>{e(f['category'])}</td>"
                 f"<td><code>{loc}</code></td><td>{e(f['message'])}<details><summary>Explain &amp; fix</summary>"
                 f"<p><b>What:</b> {e(x['what_is_wrong'])}</p><p><b>Why:</b> {e(x['why_it_matters'])}</p><p><b>Fix:</b> {e(x['how_to_fix'])}</p>"
                 + (f"<pre>{e(x['fixed_code'])}</pre>" if x.get('fixed_code') else "") + f"<i>{e(x['label'])}</i></details></td></tr>")
    inc = "".join(f"<tr><td>#{i['id']}</td><td>{e(i['title'])}</td><td><span class=b style='background:{col[i['severity']]}'>{i['severity']}</span></td>"
                  f"<td class='st {i['status']}'>{i['status']}</td><td>{fmt_dur((i['resolved_ts'] or time.time()) - i['opened_ts'])}</td></tr>" for i in incidents)
    hist = "".join(f"<tr><td>{e(s['commit_sha'][:7])}</td><td>{s['score']}</td><td>{s['n_new']}</td><td>{s['n_existing']}</td><td>{s['n_fixed']}</td></tr>" for s in scans)
    return f"""<!doctype html><meta charset=utf-8><title>CloudSentry — {e(repo)}</title>
<style>body{{font:14px system-ui;margin:0;background:#0f172a;color:#e2e8f0}}main{{max-width:1050px;margin:auto;padding:24px}}
h1{{margin:0}}.cards{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:18px 0}}.card{{background:#1e293b;border-radius:10px;padding:14px}}
.card b{{display:block;font-size:28px}}table{{width:100%;border-collapse:collapse;background:#1e293b;border-radius:10px;margin-bottom:22px}}
td,th{{padding:8px 10px;border-bottom:1px solid #334155;text-align:left;vertical-align:top}}.b{{color:#fff;padding:2px 8px;border-radius:99px;font-size:12px}}
code,pre{{background:#0f172a;padding:2px 5px;border-radius:4px}}pre{{padding:8px}}.st.OPEN{{color:#f87171}}.st.RESOLVED{{color:#4ade80}}.st.ACKNOWLEDGED{{color:#facc15}}
summary{{cursor:pointer;color:#93c5fd}}h2{{margin:22px 0 8px}}</style><main>
<h1>🛡️ CloudSentry <small style=color:#94a3b8>— {e(repo)}</small></h1>
<div class=cards><div class=card>Security score<b>{last['score']}/100</b></div><div class=card>Open incidents<b>{len(open_inc)}</b></div>
<div class=card>Findings (latest scan)<b>{len(findings)}</b></div><div class=card>MTTR<b>{fmt_dur(mttr) if mttr else '—'}</b></div></div>
<h2>Incidents</h2><table><tr><th>ID<th>Title<th>Severity<th>Status<th>Age / time to resolve</tr>{inc or '<tr><td colspan=5>None</td></tr>'}</table>
<h2>Findings in latest scan</h2><table><tr><th>Severity<th>Type<th>Where<th>Issue</tr>{rows}</table>
<h2>Scan history</h2><table><tr><th>Commit<th>Score<th>New<th>Existing<th>Fixed</tr>{hist}</table>
<p style=color:#64748b>Prototype build — SAST by Semgrep (local rules), SCA/secrets via built-in stand-ins.</p></main>"""
