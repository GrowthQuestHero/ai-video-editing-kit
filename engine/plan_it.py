#!/usr/bin/env python3
"""Plan it helpers (cheap pre-production analysis; never transcribes or watches whole videos).
  plan_it.py scan INBOX_DIR WORK_DIR   -> WORK/00_sheets/<clip>.jpg (max 24 frames each) + WORK/PLAN_inventory.md (ffprobe table)
  plan_it.py pdf PLAN.md               -> PLAN.pdf next to it (easy to read on a phone)"""
import html, json, os, re, shutil, subprocess, sys

# Prefer the full ffmpeg build (drawtext/libass) when it is installed; the plain Homebrew one lacks them.
for _d in ("/usr/local/opt/ffmpeg-full/bin", "/opt/homebrew/opt/ffmpeg-full/bin"):
    if os.path.isdir(_d):
        os.environ["PATH"] = _d + os.pathsep + os.environ.get("PATH", "")

FF = "ffmpeg"
CHROME = next((c for c in ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", shutil.which("google-chrome"), shutil.which("chromium"))
               if c and os.path.exists(c)), "google-chrome")
VID = (".mp4", ".mov", ".m4v", ".mkv")


def probe(p):
    j = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
        "format=duration:stream=codec_type,width,height,r_frame_rate", "-of", "json", p]))
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), {})
    a = any(s["codec_type"] == "audio" for s in j["streams"])
    n, d = (v.get("r_frame_rate", "0/1") + "/1").split("/")[:2]
    return float(j["format"].get("duration", 0)), v.get("width"), v.get("height"), round(float(n) / float(d or 1), 2), a


def scan(inbox, work):
    sheets = os.path.join(work, "00_sheets"); os.makedirs(sheets, exist_ok=True)
    rows = ["| # | File | Length | Size | fps | Audio | Sheet |", "|---|---|---|---|---|---|---|"]
    files = sorted(f for f in os.listdir(inbox) if f.lower().endswith(VID))
    for i, f in enumerate(files, 1):
        p = os.path.join(inbox, f)
        D, w, h, fps, a = probe(p)
        every = max(1.0, D / 24)
        out = os.path.join(sheets, os.path.splitext(f)[0] + ".jpg")
        if not os.path.exists(out):
            # 24 single-frame seeks (fast), never a full decode of long or 4K files
            tmp = os.path.join(sheets, "_f"); os.makedirs(tmp, exist_ok=True)
            n = 0
            for k in range(24):
                t = min(D - 0.2, k * every + every / 2)
                if t < 0 or (k and t <= (k - 1) * every):
                    break
                fr = os.path.join(tmp, f"f{k:02d}.jpg")
                subprocess.run([FF, "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", p, "-frames:v", "1",
                                "-vf", f"scale=240:-2,drawtext=text='{int(t)}s':x=4:y=4:fontsize=18:fontcolor=yellow:box=1:boxcolor=black@0.6",
                                fr], check=True)
                n += 1
            subprocess.run([FF, "-v", "error", "-y", "-framerate", "1", "-i", os.path.join(tmp, "f%02d.jpg"),
                            "-vf", f"tile=8x{(n + 7) // 8}:padding=4", "-frames:v", "1", out], check=True)
            for f2 in os.listdir(tmp):
                os.remove(os.path.join(tmp, f2))
        rows.append(f"| {i} | {f} | {int(D//60)}:{D%60:04.1f} | {w}x{h} | {fps} | {'yes' if a else 'no'} | 00_sheets/{os.path.basename(out)} (every {every:.0f} s) |")
    open(os.path.join(work, "PLAN_inventory.md"), "w").write("\n".join(rows) + "\n")
    print("\n".join(rows))


def md2html(md):
    out, table = [], False
    for ln in md.splitlines():
        if ln.startswith("<!--"):
            continue
        s = html.escape(ln)
        s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
        s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
        if ln.startswith("|"):
            if re.match(r"^\|[-| ]+\|$", ln):
                continue
            cells = [c.strip() for c in s.strip("|").split("|")]
            tag = "th" if not table else "td"
            if not table:
                out.append("<table>"); table = True
            out.append("<tr>" + "".join(f"<{tag}>{c}</{tag}>" for c in cells) + "</tr>")
            continue
        if table:
            out.append("</table>"); table = False
        if ln.startswith("# "):
            out.append(f"<h1>{s[2:]}</h1>")
        elif ln.startswith("## "):
            out.append(f"<h2>{s[3:]}</h2>")
        elif re.match(r"^\s*([-*]|\d+\.) ", ln):
            out.append(f"<p class=li>{s.strip()}</p>")
        elif ln.strip():
            out.append(f"<p>{s}</p>")
    if table:
        out.append("</table>")
    css = ("body{font-family:-apple-system,Helvetica;font-size:10.5pt;margin:0;color:#111}h1{font-size:17pt;border-bottom:4px solid #FFD400}"
           "h2{font-size:12.5pt;margin:12px 0 4px;color:#b06000}table{border-collapse:collapse;width:100%;font-size:9pt}"
           "td,th{border:1px solid #ccc;padding:3px 5px;text-align:left}th{background:#FFF3B0}p{margin:3px 0}.li{margin-left:12px}")
    return f"<html><head><meta charset=utf-8><style>@page{{size:A4;margin:12mm}}{css}</style></head><body>{''.join(out)}</body></html>"


def pdf(md_path):
    h = os.path.splitext(md_path)[0] + "_print.html"
    open(h, "w").write(md2html(open(md_path).read()))
    out = os.path.splitext(md_path)[0] + ".pdf"
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={out}", "file://" + os.path.abspath(h)],
                   check=True, capture_output=True)
    print("saved", out)


if __name__ == "__main__":
    {"scan": lambda: scan(sys.argv[2], sys.argv[3]), "pdf": lambda: pdf(sys.argv[2])}[sys.argv[1]]()
