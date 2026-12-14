"""RoleFit — Flask rebuild with the exact live Streamlit UI.

The templates below copy the approved RoleFit design from rolefit/app.py:
same colors, fonts (Fraunces + Inter), tape strips, cards, chips, buttons,
spacing and result presentation. Only the framework changed (Flask instead
of Streamlit); all matching logic is matcher.compute_match, unchanged.

Standalone run:  python3 flask_app.py   (http://127.0.0.1:5002)
WSGI:            application = app  (see wsgi.py)
Under the combined app it is mounted at /rolefit/ (SCRIPT_NAME=/rolefit).
"""
from __future__ import annotations

import html
import os
import random

from flask import Flask, redirect, request, url_for

from matcher import (
    MAX_FILE_MB,
    MIN_WORDS,
    band_for_score,
    compute_match,
    count_words,
    extract_text_from_pdf_bytes,
    validate_file_size,
    validate_word_count,
)
from sample_data import SAMPLE_PAIRS

try:
    from ai_analysis import analyze_with_gemini, ai_configured
except Exception:  # pragma: no cover - AI layer is optional
    def ai_configured():
        return bool(os.getenv("GEMINI_API_KEY", "").strip())

    def analyze_with_gemini(cv_text, job_text):
        raise RuntimeError("AI is not configured. Add GEMINI_API_KEY to enable it.")

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_FILE_MB * 1024 * 1024 + 1024 * 1024

_CSS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "atelier.css")
with open(_CSS_PATH, encoding="utf-8") as _f:
    ATELIER_CSS = _f.read()

_LOCK_SVG = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="flex:none"><rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>'

# Flask adaptations of the Streamlit widget styles (same visual values).
_EXTRA_CSS = """
.btn-row { display: flex; gap: 16px; margin-bottom: 12px; }
.btn + .btn { margin-top: 12px; }
.btn-row .btn { flex: 1 1 0; }
.btn { border-radius: 6px; font-weight: 600; min-height: 48px; font-size: 16px; display: inline-flex; align-items: center; justify-content: center; text-decoration: none; cursor: pointer; box-sizing: border-box; width: 100%; padding: 0 16px; }
.btn-default { background: transparent; color: #1B1713; border: 1.5px solid #1B1713; box-shadow: 0 2px 0 #1B1713; }
.btn-default:hover { background: rgba(27,23,19,.04); }
.btn-default:active { transform: translateY(2px); box-shadow: none; }
.btn-primary { background: #8B1E3F; border: 1.5px solid #8B1E3F; color: #FFFDF8; box-shadow: 0 2px 0 #5E132C; }
.btn-primary:hover { background: #741836; border-color: #741836; }
.btn-primary:active { transform: translateY(2px); box-shadow: none; }
.btn-primary:disabled { background: #E4DCCB; border-color: transparent; color: #6F6556; box-shadow: none; cursor: not-allowed; }
.btn:focus-visible, .seg button:focus-visible, textarea:focus-visible, summary:focus-visible { outline: 3px solid #1B1713; outline-offset: 2px; }
.back-link a, .back-link button { background: transparent; border: none; color: #8B1E3F; text-decoration: underline; text-decoration-thickness: 1.5px; text-underline-offset: 3px; font-weight: 500; min-height: 44px; padding: 14px 8px; line-height: 24px; font-size: 16px; cursor: pointer; display: inline-block; }
.back-link a:hover, .back-link button:hover { color: #5E132C; }
.seg { display: flex; gap: 0; border: 1.5px solid #1B1713; border-radius: 6px; overflow: hidden; background: transparent; margin: 0 0 12px 0; }
.seg button { flex: 1 1 0; border: none; border-radius: 0; background: transparent; color: #1B1713; min-height: 44px; height: 44px; font-weight: 600; font-size: 16px; display: flex; align-items: center; justify-content: center; padding: 0 8px; cursor: pointer; font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
.seg button + button { border-left: 1.5px solid #1B1713; }
.seg button:hover:not(.on) { background: rgba(27,23,19,.05); }
.seg button.on { background: #1B1713; color: #FFFDF8; }
textarea.ta { width: 100%; height: 200px; background-color: #FFFDF8; border: 1px solid #8F8472; border-radius: 6px; color: #1B1713; font-size: 16px; padding: 10px 12px; box-sizing: border-box; font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
textarea.ta::placeholder { color: #6F6556; }
textarea.ta:focus { border-color: #1B1713; box-shadow: 0 0 0 1px #1B1713; outline: none; }
.uploader { background-color: #FFFDF8; border: 1.5px dashed #8F8472; border-radius: 6px; padding: 24px 16px; box-sizing: border-box; }
.uploader label { font-size: 16px; font-weight: 600; display: block; margin-bottom: 12px; }
details.expander { background-color: #FFFDF8; border: 1px solid #D8CDB8; border-radius: 8px; margin: 16px 0; }
details.expander summary { min-height: 44px; display: flex; align-items: center; font-size: 16px; font-weight: 600; padding: 0 16px; cursor: pointer; }
details.expander .exp-body { padding: 0 16px 16px; }
.copy-btn { white-space: nowrap; text-align: center; background: transparent; border: 1.5px solid #1B1713; color: #1B1713; border-radius: 6px; box-shadow: 0 2px 0 #1B1713; min-height: 44px; height: 44px; min-width: 168px; width: 168px; padding: 10px 18px; font-weight: 600; font-size: 16px; cursor: pointer; box-sizing: border-box; font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
.copy-btn:active { transform: translateY(2px); box-shadow: none; }
.panel { display: none; }
.panel.on { display: block; }
.field { margin: 0 0 16px 0; }
/* Responsive fixes (Flask only; loaded after atelier.css; approved design unchanged) */
*, *::before, *::after { box-sizing: border-box; }
html, body { margin: 0; padding: 0; max-width: 100%; overflow-x: hidden; }
body { background: #F4EEE3; }
.block-container { margin: 0 auto; width: 100%; }
input[type="file"], textarea.ta, .chip, .copy-btn, .uploader, .rolefit-card, details.expander, .panel, .field { max-width: 100%; }
input[type="file"] { width: 100%; font-size: 16px; }
.chip, .summary-text, .small-note, .note-ok, .amber-note, .exp-body li, .exp-body p { overflow-wrap: anywhere; }
.how-row .rolefit-card { min-width: 0; }
@media (max-width: 640px) {
  .block-container { padding: 1.25rem 16px 40px 16px !important; }
  .btn-row { flex-direction: column; gap: 0; }
  .btn-row .btn { flex: none; width: 100%; }
  .how-row .rolefit-card { width: 100% !important; padding: 16px; }
  .score-numeral { font-size: 56px !important; }
}
@media (max-width: 400px) { .nw { display: inline; } }
@media (max-width: 380px) { .copy-btn { width: 100%; min-width: 0; } }
/* Busy feedback while a form submits (the AI check can take a few seconds) */
.busy-note { display: none; margin: 12px 0; padding: 12px 16px; border-radius: 10px; background: #FFF3E0; border: 1.5px solid #1B1713; font-weight: 600; }
.busy-note.on { display: block; }
.busy-spinner { display: inline-block; width: 16px; height: 16px; margin-right: 8px; vertical-align: -3px; border-radius: 50%; border: 3px solid rgba(27,23,19,.25); border-top-color: #1B1713; animation: rolefit-spin .8s linear infinite; }
@keyframes rolefit-spin { to { transform: rotate(360deg); } }
@media (prefers-reduced-motion: reduce) { .busy-spinner { animation: none; } }
.btn[disabled] { opacity: .65; cursor: wait; }
"""

_TABS_JS = """
<script>
function segInit(group){
  var btns = document.querySelectorAll('#'+group+' .seg button');
  var panels = document.querySelectorAll('#'+group+' .panel');
  btns.forEach(function(b, i){
    b.addEventListener('click', function(){
      btns.forEach(function(x){ x.classList.remove('on'); });
      panels.forEach(function(x){ x.classList.remove('on'); });
      b.classList.add('on'); panels[i].classList.add('on');
    });
  });
}
function countInit(taId, countId){
  var ta = document.getElementById(taId), el = document.getElementById(countId);
  if(!ta || !el) return;
  function upd(){
    var w = ta.value.trim() ? ta.value.trim().split(/\\s+/).length : 0;
    if(w === 0){ el.textContent = ''; el.className = 'count'; return; }
    if(w < 100){ el.textContent = w + ' words \\u2014 add at least ' + (100 - w) + ' more.'; el.className = 'count warn'; }
    else { el.textContent = w + ' words'; el.className = 'count'; }
  }
  ta.addEventListener('input', upd); upd();
}
segInit('cvGroup'); segInit('jobGroup');
countInit('cv_paste', 'cv_count'); countInit('job_paste', 'job_count');
function busyInit(){
  document.querySelectorAll('form').forEach(function(form){
    form.addEventListener('submit', function(e){
      var submitter = e.submitter || form.querySelector('button[type="submit"].btn-primary');
      if(!submitter) return;
      var action = submitter.value || '';
      // Preserve the clicked action even though buttons are disabled below:
      // a disabled submit button is omitted from the submitted form data.
      if(submitter.name && action && !form.querySelector('input[name="'+submitter.name+'"][data-busy-action]')){
        var hiddenAction = document.createElement('input');
        hiddenAction.type = 'hidden'; hiddenAction.name = submitter.name; hiddenAction.value = action;
        hiddenAction.setAttribute('data-busy-action', '1');
        form.insertBefore(hiddenAction, form.firstChild);
      }
      var note = form.querySelector('.busy-note');
      if(!note){
        note = document.createElement('p');
        note.className = 'busy-note';
        note.setAttribute('role', 'status');
        note.setAttribute('aria-live', 'polite');
        submitter.parentNode.insertBefore(note, submitter);
      }
      var msg = action === 'ai' ? 'Analyzing with AI - this can take a few seconds. Please keep this page open...'
              : action === 'analyze' ? 'Analyzing your match...'
              : 'Working...';
      note.innerHTML = '<span class="busy-spinner" aria-hidden="true"></span> ' + msg;
      note.classList.add('on');
      form.setAttribute('aria-busy', 'true');
      form.querySelectorAll('button[type="submit"]').forEach(function(b){
        if(!b.dataset.origText) b.dataset.origText = b.textContent;
        b.disabled = true;
      });
      submitter.textContent = action === 'ai' ? 'Analyzing with AI...' : 'Working...';
      if(note.scrollIntoView) note.scrollIntoView({behavior: 'smooth', block: 'nearest'});
    });
  });
}
busyInit();
window.addEventListener('pageshow', function(){
  document.querySelectorAll('button[type="submit"][disabled]').forEach(function(b){
    b.disabled = false;
    if(b.dataset.origText) b.textContent = b.dataset.origText;
  });
  document.querySelectorAll('.busy-note.on').forEach(function(n){ n.classList.remove('on'); });
  document.querySelectorAll('form[aria-busy="true"]').forEach(function(f){ f.removeAttribute('aria-busy'); });
});
</script>
"""


def _page(body: str) -> str:
    return (
        "<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        "<title>RoleFit - See how your CV fits the role.</title>\n"
        f"<style>{ATELIER_CSS}</style>\n<style>{_EXTRA_CSS}</style>\n</head>\n"
        f"<body><div class=\"block-container\">{body}</div>{_TABS_JS}</body>\n</html>"
    )


def _chips(skills, css_class):
    if not skills:
        return '<span class="small-note">None found yet.</span>'
    prefix = "✓ " if css_class == "chip-matched" else "+ "
    return "".join(
        f'<span class="chip {css_class}">{prefix}{html.escape(s)}</span>' for s in skills
    )


def _band_class(band: str):
    if band == "Strong match":
        return "band-strong", "score-bar-fill-strong"
    if band == "Good potential":
        return "band-good", "score-bar-fill-good"
    return "band-early", "score-bar-fill-early"


def _read_upload(upload, label: str):
    """Mirror rolefit/app.py _read_upload_text. Returns (text, error)."""
    if upload is None or not getattr(upload, "filename", ""):
        return None, "Please upload a PDF or switch to Paste text."
    fname = upload.filename
    label_text = "CV" if label == "CV" else "job"
    size_err = validate_file_size(len(upload.read()))
    upload.seek(0)
    if size_err:
        return None, size_err
    try:
        pdf_bytes = upload.read()
        try:
            text = extract_text_from_pdf_bytes(pdf_bytes)
        except RuntimeError:
            # Fallback when PyMuPDF is unavailable (e.g. not installed on the host).
            from io import BytesIO

            from pypdf import PdfReader

            reader = PdfReader(BytesIO(pdf_bytes))
            text = "\n".join((p.extract_text() or "") for p in reader.pages)
    except Exception:
        return None, f"We couldn't read the {label_text} PDF ({fname}). Please try another file or paste the text instead."
    if not text or len(text.strip()) < 20:
        return None, f"We couldn't read any text in the {label_text} PDF ({fname}). Use Paste text above instead."
    if len(text.split()) < 50:
        return None, f"We couldn't read enough text from the {label_text} PDF ({fname}, only {len(text.split())} words). Use Paste text above instead."
    err = validate_word_count(text, MIN_WORDS)
    if err:
        return None, f"That text is quite short ({len(text.split())} words in {fname}). Please add at least {MIN_WORDS} words so the match is meaningful."
    return text, None


def _home() -> str:
    body = f"""
<div class="tape-strip" aria-hidden="true"></div>
<div class="rolefit-hero">
<p class="wordmark">Role<b>Fit</b></p>
<h1 class="home-h1">See how your CV <span class="nw">fits the role.</span></h1>
<p class="lede">Free, private, no sign-up. Add your CV and the job post, and see exactly where you line up.</p>
</div>
<div class="btn-row">
<a class="btn btn-primary" href="{url_for('input_screen')}">Match my CV</a>
<a class="btn btn-default" href="{url_for('input_screen', sample=1)}">Try sample data</a>
</div>
<p class="helper">Try sample data fills a random sample CV and job so you can see them, then press Analyze match.</p>
<p class="privacy">{_LOCK_SVG}<span>Files are processed in memory during your session and never stored.</span></p>
<div class="tape-divider" aria-hidden="true"></div>
<h2>How it works</h2>
<div class="how-row">
<div class="rolefit-card"><span class="how-num">1</span><div class="how-body"><span class="how-title">Add your CV</span><p class="how-text">Upload a PDF or paste your CV text.</p></div></div>
<div class="rolefit-card"><span class="how-num">2</span><div class="how-body"><span class="how-title">Add the job post</span><p class="how-text">Paste the job post or upload its PDF.</p></div></div>
<div class="rolefit-card"><span class="how-num">3</span><div class="how-body"><span class="how-title">See where you stand</span><p class="how-text">Your score, what you already have, and what to add.</p></div></div>
</div>
"""
    return body


def _input(cv_text="", job_text="", cv_error=None, job_error=None, sample_title=None,
           cv_file_note=None, job_file_note=None, sample_index=None) -> str:
    cv_esc = html.escape(cv_text)
    job_esc = html.escape(job_text)
    cv_err = f'<div class="amber-note">⚠ {html.escape(cv_error)}</div>' if cv_error else ""
    job_err = f'<div class="amber-note">⚠ {html.escape(job_error)}</div>' if job_error else ""
    cv_note = f'<div class="note-ok">✓ {html.escape(cv_file_note)}</div>' if cv_file_note else ""
    job_note = f'<div class="note-ok">✓ {html.escape(job_file_note)}</div>' if job_file_note else ""
    sample_note = (
        f'<div class="note-ok">✓ {html.escape(sample_title)} added — review it, then press Analyze match.</div>'
        if sample_title else ""
    )
    sample_href = url_for("input_screen", sample=1, exclude=sample_index) if sample_index is not None else url_for("input_screen", sample=1)
    body = f"""
<div class="tape-strip" aria-hidden="true"></div>
<p class="wordmark">Role<b>Fit</b></p>
<h1 class="screen-title">Add your CV and <span class="nw">the job post</span></h1>
<p class="privacy">{_LOCK_SVG}<span>Files are processed in memory during your session and never stored.</span></p>
<p class="helper">Paste text or upload a PDF. Pasting is easiest on a phone.</p>
<form method="post" action="{url_for('analyze')}" enctype="multipart/form-data">
<h2>Your CV</h2>
<div class="field" id="cvGroup">
  <div class="seg" role="tablist"><button type="button" class="on">Paste text</button><button type="button">Upload PDF</button></div>
  <div class="panel on">
    <textarea class="ta" id="cv_paste" name="cv_paste" placeholder="Paste your CV text here...">{cv_esc}</textarea>
    <p class="count" id="cv_count"></p>
    {cv_err}
  </div>
  <div class="panel">
    <div class="uploader"><label for="cv_file">CV PDF</label><input type="file" id="cv_file" name="cv_file" accept=".pdf,application/pdf"></div>
    {cv_note}
  </div>
</div>
<h2>Job post</h2>
<div class="field" id="jobGroup">
  <div class="seg" role="tablist"><button type="button" class="on">Paste text</button><button type="button">Upload PDF</button></div>
  <div class="panel on">
    <textarea class="ta" id="job_paste" name="job_paste" placeholder="Paste the job description here...">{job_esc}</textarea>
    <p class="count" id="job_count"></p>
    {job_err}
  </div>
  <div class="panel">
    <div class="uploader"><label for="job_file">Job PDF</label><input type="file" id="job_file" name="job_file" accept=".pdf,application/pdf"></div>
    {job_note}
  </div>
</div>
{sample_note}
<button class="btn btn-primary" type="submit" name="action" value="analyze">Analyze match</button>
<a class="btn btn-default" href="{sample_href}">Try sample data</a>
</form>
<div class="back-link"><a href="{url_for('home')}">← Back</a></div>
"""
    return body


def _results(result, cv_text, job_text, ai_result=None, ai_error=None) -> str:
    score = int(result["score"])
    band = str(result["band"])
    band_cls, bar_cls = _band_class(band)
    matched_list = result["matched_skills"]
    preview_count = min(8, len(matched_list))
    rest = matched_list[preview_count:]
    summary = html.escape(result["summary"])

    missing_html = (
        _chips(result["missing_skills"], "chip-missing")
        if result["missing_skills"]
        else '<div class="note-ok">✓ Nothing missing — every skill the post lists is in your CV.</div>'
    )
    show_all = ""
    if rest:
        show_all = f"""
<div class="back-link"><button type="button" id="showAllBtn">Show all {len(matched_list)} matched skills</button></div>
<div id="moreMatched" style="display:none;">{_chips(rest, "chip-matched")}</div>
<script>
(function(){{
  var b = document.getElementById('showAllBtn'), m = document.getElementById('moreMatched');
  b.addEventListener('click', function(){{
    var open = m.style.display === 'none';
    m.style.display = open ? 'block' : 'none';
    b.textContent = open ? 'Show fewer' : 'Show all {len(matched_list)} matched skills';
  }});
}})();
</script>
"""

    try:
        ai_on = ai_configured()
    except Exception:
        ai_on = False
    if ai_on:
        if ai_result is None:
            ai_html = f"""
<p class="small-note">Your CV and job text are sent to Google Gemini when you use AI. Offline mode sends nothing.</p>
<form method="post" action="{url_for('analyze')}">
  <input type="hidden" name="cv_paste" value="{html.escape(cv_text, quote=True)}">
  <input type="hidden" name="job_paste" value="{html.escape(job_text, quote=True)}">
  <button class="btn btn-primary" type="submit" name="action" value="ai">Run AI check</button>
</form>
"""
        else:
            ai_score = int(ai_result.get("overall_percent", 0))
            ai_band = band_for_score(ai_score)
            ai_band_cls, ai_bar_cls = _band_class(ai_band)
            ai_html = f"""
<div class="rolefit-card">
<p class="eyebrow">AI fit</p>
<div class="score-numeral {ai_band_cls}">{ai_score}%</div>
<div class="band-label {ai_band_cls}">{ai_band}</div>
<div class="verdict">{html.escape(str(ai_result.get("summary", "")))}</div>
<div class="score-bar-track" role="progressbar" aria-valuenow="{ai_score}" aria-valuemin="0" aria-valuemax="100" aria-label="AI fit"><div class="{ai_bar_cls}" style="width: {ai_score}%;"></div></div>
<div class="tape-scale"><span>0</span><span>50</span><span>100</span></div>
</div>
"""
            if ai_result.get("matched"):
                ai_html += "<h4>AI: skills matched</h4>" + _chips(ai_result["matched"][:15], "chip-matched")
            if ai_result.get("missing"):
                ai_html += "<h4>AI: worth adding</h4>" + _chips(ai_result["missing"][:15], "chip-missing")
            if ai_result.get("tailored_bullets"):
                ai_html += "<h4>AI: tailored CV bullets (copy-ready)</h4><ul>" + "".join(
                    f"<li>{html.escape(str(b))}</li>" for b in ai_result["tailored_bullets"]
                ) + "</ul>"
            ai_html += '<p class="small-note">AI result is an estimate. Keep the offline score above as your baseline.</p>'
            ai_html += f"""
<form method="post" action="{url_for('analyze')}">
  <input type="hidden" name="cv_paste" value="{html.escape(cv_text, quote=True)}">
  <input type="hidden" name="job_paste" value="{html.escape(job_text, quote=True)}">
  <button class="btn btn-primary" type="submit" name="action" value="ai">Run AI check again</button>
</form>
"""
    else:
        ai_html = '<p class="small-note">AI check is not switched on for this deployment right now. Offline scoring above still works.</p>'
    ai_err = f'<div class="amber-note">{html.escape(ai_error)}</div>' if ai_error else ""
    ai_scroll = """<script>(function(){var t=document.getElementById('ai-check'); if(t && t.scrollIntoView){ try{ t.scrollIntoView({behavior:'smooth', block:'start'}); }catch(e){ t.scrollIntoView(); } }})();</script>""" if (ai_result is not None or ai_error) else ""

    body = f"""
<div class="tape-strip" aria-hidden="true"></div>
<p class="wordmark">Role<b>Fit</b></p>
<h1 class="screen-title">Your match</h1>
<div class="rolefit-card">
<p class="eyebrow">Overall fit</p>
<div class="score-numeral {band_cls}">{score}%</div>
<div class="band-label {band_cls}">{band}</div>
<div class="verdict">{html.escape(result["verdict"])}</div>
<div class="score-bar-track" role="progressbar" aria-valuenow="{score}" aria-valuemin="0" aria-valuemax="100" aria-label="Overall fit"><div class="{bar_cls}" style="width: {score}%;"></div></div>
<div class="tape-scale"><span>0</span><span>50</span><span>100</span></div>
<p class="helper" style="margin-top: 8px;">Skills covered {result["matched_count"]} of {result["job_skill_count"]} — overall fit blends skills covered and how closely your wording matches the post.</p>
</div>
<h2>Worth adding to your CV</h2>
{missing_html}
<h2>Skills you already have</h2>
{_chips(matched_list[:preview_count], "chip-matched")}
{show_all}
<div class="rolefit-card" style="margin-bottom:12px;"><p style="font-weight:600; margin:0 0 8px 0;">Quick summary (copy this)</p><p class="summary-text">{summary}</p></div>
<button class="copy-btn" id="rolefit-copy">Copy summary</button>
<script>
(function(){{
  var b = document.getElementById('rolefit-copy'), t = {__import__("json").dumps(result["summary"])};
  function done(){{ b.textContent = 'Copied'; }}
  function fb(){{ var ta = document.createElement('textarea'); ta.value = t; ta.style.position = 'fixed'; ta.style.opacity = '0'; document.body.appendChild(ta); ta.select(); try{{ document.execCommand('copy'); }}catch(e){{}} document.body.removeChild(ta); done(); }}
  b.addEventListener('click', function(){{
    if (navigator.clipboard && navigator.clipboard.writeText) {{ navigator.clipboard.writeText(t).then(done, fb); }} else {{ fb(); }}
  }});
}})();
</script>
<h2 id="ai-check">Improve with AI (optional)</h2>
{ai_html}
{ai_err}
{ai_scroll}
<details class="expander"><summary>How this score works</summary><div class="exp-body">
<p>RoleFit compares your CV and the job post word by word (TF-IDF cosine similarity) and checks a built-in list of skills. Raw text similarity on its own runs low (usually 0.1–0.4), so we calibrate it to a 0–100 score: raw similarity {result["raw_cosine"]:.2f} and skill overlap {int(round(result["skill_overlap"] * 100))}% combine into {score}%. Green skills are in both texts. Amber skills are in the job post but not your CV — add real evidence for them rather than just listing the words.</p>
<p class="small-note">Offline scoring uses word matching plus a built-in skills list. Optional AI (Gemini), when switched on for this deployment, sends your CV and job text to Google Gemini only when you press Run AI check.</p>
</div></details>
<form method="post" action="{url_for('analyze')}">
  <input type="hidden" name="cv_paste" value="{html.escape(cv_text, quote=True)}">
  <input type="hidden" name="job_paste" value="{html.escape(job_text, quote=True)}">
  <button class="btn btn-primary" type="submit" name="action" value="try_another">Try another job</button>
</form>
<div class="back-link"><a href="{url_for('home')}">Start over</a></div>
"""
    return body


@app.route("/", methods=["GET"])
def home():
    return _page(_home())


@app.route("/input", methods=["GET"])
def input_screen():
    cv_text = job_text = ""
    sample_title = None
    sample_index = None
    # "action=sample" also accepted: older cached pages submitted the input
    # form as a GET, which drops the ?sample=1 from the formaction URL.
    if request.args.get("sample") or request.args.get("action") == "sample":
        try:
            exclude = int(request.args.get("exclude"))
        except (TypeError, ValueError):
            exclude = None
        choices = [i for i in range(len(SAMPLE_PAIRS)) if i != exclude] or list(range(len(SAMPLE_PAIRS)))
        sample_index = random.choice(choices)
        pair = SAMPLE_PAIRS[sample_index]
        cv_text, job_text = pair["cv"], pair["job"]
        sample_title = f"Sample {sample_index + 1}/{len(SAMPLE_PAIRS)} — {pair['title']}"
    return _page(_input(cv_text=cv_text, job_text=job_text, sample_title=sample_title, sample_index=sample_index))


@app.route("/analyze", methods=["POST"])
def analyze():
    action = request.form.get("action", "analyze")
    cv_text = (request.form.get("cv_paste") or "").strip()
    job_text = (request.form.get("job_paste") or "").strip()
    cv_file_note = job_file_note = None

    if action == "try_another":
        return _page(_input(cv_text=cv_text, job_text=""))
    if action == "start_over":
        return redirect(url_for("home"))

    # Resolve uploads exactly like the Streamlit app (upload wins over paste
    # only when a file is actually present, matching _read_upload_text flow).
    cv_file = request.files.get("cv_file")
    if cv_file is not None and getattr(cv_file, "filename", ""):
        t, err = _read_upload(cv_file, "CV")
        if err:
            return _page(_input(cv_text=cv_text, job_text=job_text, cv_error=err))
        cv_text = t
        cv_file_note = f"CV read: about {len(t.split())} words."
    job_file = request.files.get("job_file")
    if job_file is not None and getattr(job_file, "filename", ""):
        t, err = _read_upload(job_file, "Job")
        if err:
            return _page(_input(cv_text=cv_text, job_text=job_text, job_error=err))
        job_text = t
        job_file_note = f"Job post read: about {len(t.split())} words."

    errors = []
    if not cv_text:
        errors.append("Add your CV first (upload a PDF or paste text).")
    else:
        werr = validate_word_count(cv_text, MIN_WORDS)
        if werr:
            src = "Pasted text" if request.form.get("cv_paste", "").strip() else "Upload PDF"
            errors.append(f"CV ({src}, {count_words(cv_text)} words): {werr}")
    if not job_text:
        errors.append("Add the job post first (paste text or upload a PDF).")
    else:
        werr = validate_word_count(job_text, MIN_WORDS)
        if werr:
            src = "Pasted text" if request.form.get("job_paste", "").strip() else "Upload PDF"
            errors.append(f"Job post ({src}, {count_words(job_text)} words): {werr}")

    if errors:
        cv_error = next((e for e in errors if e.startswith("CV") or e.startswith("Add your CV")), None)
        job_error = next((e for e in errors if e.startswith("Job post") or e.startswith("Add the job post")), None)
        return _page(_input(cv_text=cv_text, job_text=job_text, cv_error=cv_error, job_error=job_error))

    try:
        result = compute_match(cv_text, job_text)
    except ValueError as ve:
        return _page(_input(cv_text=cv_text, job_text=job_text, cv_error=str(ve)))

    ai_result = ai_error = None
    if action == "ai":
        try:
            ai_result = analyze_with_gemini(cv_text, job_text)
        except RuntimeError as e:
            ai_error = str(e)
    return _page(_results(result, cv_text, job_text, ai_result=ai_result, ai_error=ai_error))


# WSGI alias for combined/standalone wsgi files
application = app

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5002")))
