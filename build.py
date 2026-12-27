#!/usr/bin/env python3
"""Rebuild README.md, index.html, the CSV files and llms.txt from data.json.

Usage: python3 build.py "26 December 2026"   (the date shown as "Updated")
"""
import csv, html, json, sys
from datetime import date

UPDATED = sys.argv[1] if len(sys.argv) > 1 else date.today().strftime("%d %B %Y").lstrip("0")
D = json.load(open("data.json", encoding="utf-8"))
orgs, progs, chaps = D["orgs"], D["programs"], D["chapters"]
REGIONS = list(dict.fromkeys(r["region"] for r in orgs))
SITE = "https://anshug.github.io/women-in-cybersecurity-organizations/"
E = html.escape
slug = lambda s: "".join(c if c.isalnum() else "-" for c in s.lower())
hq = lambda r: "" if not r["hq"] else ("HQ not published" if r["hq"] == "Not published" else "HQ: " + r["hq"])
chap = lambda r: "Chapters: not published" if r["chapters"] == "Not published" else r["chapters"]
where = lambda r: [x for x in (r["country"], hq(r), chap(r)) if x]
md_l = lambda r: "<br>".join(f"[{n}]({u}), {t}" if u else f"{n}, {t}" for n, t, u in r["leaders"]) or "Not published"
ht_l = lambda r: "<br>".join((f'<a href="{E(u)}" rel="noopener">{E(n)}</a>' if u else E(n)) + f", {E(t)}" for n, t, u in r["leaders"]) or "Not published"

md = ht = ""
for g in REGIONS:
    rs = [r for r in orgs if r["region"] == g]
    md += f"### {g}\n\n| Organization | Region and chapters | Primary focus | Target audience | Membership | Leaders |\n|---|---|---|---|---|---|\n"
    ht += f'<section class="rg" id="{slug(g)}"><h3>{E(g)} <small>{len(rs)}</small></h3><div class="tw"><table><thead><tr><th>Organization</th><th>Region and chapters</th><th>Primary focus</th><th>Target audience</th><th>Membership</th><th>Leaders</th></tr></thead><tbody>\n'
    for r in rs:
        md += f'| [**{r["name"]}**]({r["website"]}) | {"<br>".join(where(r))} | {r["focus"]} | {r["audience"]} | {r["membership"]} | {md_l(r)} |\n'
        w = where(r)
        ht += (f'<tr><td data-l="Organization"><a class="tn" href="{E(r["website"])}" rel="noopener">{E(r["name"])}</a></td>'
               f'<td data-l="Region and chapters"><b>{E(w[0])}</b>' + "".join(f"<br>{E(x)}" for x in w[1:]) + "</td>"
               f'<td data-l="Primary focus">{E(r["focus"])}</td><td data-l="Target audience">{E(r["audience"])}</td>'
               f'<td data-l="Membership">{E(r["membership"])}</td><td data-l="Leaders">{ht_l(r)}</td></tr>\n')
    md += "\n"
    ht += "</tbody></table></div></section>\n"
CH = [("Women4Cyber", "Women4Cyber National Chapters", "https://women4cyber.eu/chapters/", "links go to the chapter's website, or its LinkedIn page if it has no website"),
      ("WiCyS", "WiCyS Affiliates", "https://www.wicys.org/initiatives/affiliate-and-industry/", "from the WiCyS affiliate list, August 2025"),
      ("WoSEC", "WoSEC City Chapters", "https://www.womenofsecurity.com/", "from the WoSEC website"),
      ("Hacker Women Council", "Hacker Women Council Chapters", "https://hackerwomen.org/", "from its website"),
      ("Leading Cyber Ladies", "Leading Cyber Ladies Chapters", "https://www.leadingcyberladies.com/", "some may be less active")]
c_md = c_ht = ""
for k, t, u, note in CH:
    v = chaps[k]
    c_md += f"<details><summary><b>{t}</b> ({len(v)})</summary>\n\n[Official list]({u}), {note}.\n\n" + " | ".join(f"[{n}]({x})" if x else n for n, x in v) + "\n\n</details>\n\n"
    c_ht += f'<details><summary>{E(t)} ({len(v)})</summary><p><a href="{E(u)}" rel="noopener">Official list</a>, {E(note)}.</p><ul class="ch">' + "".join("<li>" + (f'<a href="{E(x)}" rel="noopener">{E(n)}</a>' if x else E(n)) + "</li>" for n, x in v) + "</ul></details>\n"
p_md = "| Program | Region | Primary focus | Target audience | How to join |\n|---|---|---|---|---|\n" + "\n".join(f'| [**{p["name"]}**]({p["website"]}) | {p["country"]} | {p["focus"]} | {p["audience"]} | {p["access"]} |' for p in progs)
p_ht = '<table class="pt"><thead><tr><th>Program</th><th>Region</th><th>Primary focus</th><th>Target audience</th><th>How to join</th></tr></thead><tbody>\n' + "\n".join(f'<tr><td><a class="tn" href="{E(p["website"])}" rel="noopener">{E(p["name"])}</a></td><td data-l="Region">{E(p["country"])}</td><td data-l="Primary focus">{E(p["focus"])}</td><td data-l="Target audience">{E(p["audience"])}</td><td data-l="How to join">{E(p["access"])}</td></tr>' for p in progs) + "\n</tbody></table>"

ld = {"@context": "https://schema.org", "@graph": [
    {"@type": "Dataset", "name": "Women in Cybersecurity Organizations: Global Directory", "url": SITE,
     "description": f"{len(orgs)} women in cybersecurity organizations around the world, with location, chapters, focus, audience, membership and leaders.",
     "license": "https://creativecommons.org/licenses/by/4.0/", "isAccessibleForFree": True,
     "creator": {"@type": "Person", "name": "Anshu Gupta", "url": "https://www.linkedin.com/in/fromanshu/"},
     "sameAs": "https://github.com/anshug/women-in-cybersecurity-organizations",
     "distribution": [{"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": SITE + "organizations.csv"}]},
    {"@type": "ItemList", "numberOfItems": len(orgs), "itemListElement": [
        {"@type": "ListItem", "position": i, "item": {"@type": "Organization", "name": r["name"], "url": r["website"]}} for i, r in enumerate(orgs, 1)]}]}

for f, body, ch, pr in (("README.md", md, c_md, p_md), ("index.html", ht, c_ht, p_ht)):
    s = open("templates/" + f, encoding="utf-8").read()
    for k, v in {"LIST": body.rstrip(), "CHAPTERS": ch.rstrip(), "PROGRAMS": pr, "NPROG": str(len(progs)), "UPDATED": UPDATED, "COUNT": str(len(orgs)), "LD": json.dumps(ld, ensure_ascii=False)}.items():
        s = s.replace("{{" + k + "}}", v)
    open(f, "w", encoding="utf-8").write(s)

with open("organizations.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["group", "organization", "website", "region_country", "headquarters", "chapters", "primary_focus", "target_audience", "membership", "leaders", "source"])
    for r in orgs:
        w.writerow([r["region"], r["name"], r["website"], r["country"], r["hq"], r["chapters"], r["focus"], r["audience"], r["membership"],
                    "; ".join(f"{n} ({t})" + (f" {u}" if u else "") for n, t, u in r["leaders"]), r["source"]])

out = f"""# Women in Cybersecurity Organizations: Global Directory

> {len(orgs)} women in cybersecurity organizations on every inhabited continent, with location, chapters, primary focus, target audience, membership cost and leaders. Curated by Anshu Gupta. Updated {UPDATED}. Licensed under CC BY 4.0, attribution to Anshu Gupta required.

## Files

- [Web page]({SITE})
- [Spreadsheet (.csv)]({SITE}organizations.csv)
- [Source on GitHub](https://github.com/anshug/women-in-cybersecurity-organizations)
"""
for g in REGIONS:
    out += f"\n## {g}\n\n" + "\n".join(f'- [{r["name"]}]({r["website"]}): {"; ".join(where(r))}. Focus: {r["focus"]}. For: {r["audience"]}. Membership: {r["membership"]}.' for r in orgs if r["region"] == g) + "\n"
out += "\n## Programs and competitions\n\n" + "\n".join(f'- [{p["name"]}]({p["website"]}): {p["country"]}. Focus: {p["focus"]}. For: {p["audience"]}.' for p in progs) + "\n"
out += "\n## Related\n\n- [Global Cybersecurity Conferences](https://anshug.github.io/global-cybersecurity-conferences/)\n- [Tejas Cyber Network](https://www.tejascybernetwork.com/)\n- [Anshu Gupta](https://www.anshugupta.com/)\n- [Fixin Security](https://www.fixinsecurity.com/)\n"
open("llms.txt", "w", encoding="utf-8").write(out)
with open("programs.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f); w.writerow(["program", "website", "region", "primary_focus", "target_audience", "how_to_join"]); w.writerows(p.values() for p in progs)
with open("chapters.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f); w.writerow(["network", "chapter", "website"]); w.writerows([k, n, u] for k, v in chaps.items() for n, u in v)
print(len(orgs), "organizations,", len(progs), "programs,", sum(map(len, chaps.values())), "chapters")
