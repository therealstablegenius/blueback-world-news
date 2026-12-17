import base64, hashlib, json, os, sys, urllib.request, urllib.error, uuid
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response

ACCT = "08a6539d9f96ae1c5bbf9873f716310b"
SCRIPT = "blueback-world-news-worker"
SRC = os.path.expanduser("~/workspace/howard-rice-media/blueback-world-news")
FILES = ["index.html","committees.html","high-school.html","college.html","blueback-tv.html","admin.html","creatives.html","issue-0-print.html","front-page-sketch.html","masthead-sketch.html","boom-boom-room.jpg","hrm-logo.png","hrm-logo-reveal.mp4"]

def api(method, path, body=None, headers=None, raw=False):
    data = body if raw else (json.dumps(body).encode() if body is not None else None)
    h = dict(headers or {})
    if body is not None and not raw:
        h["Content-Type"] = "application/json"
    req = urllib.request.Request(f"https://api.cloudflare.com/client/v4{path}", data=data, method=method, headers=h)
    add_surrogate_to_request(req, "custom.cloudflare", allowed_hosts=["api.cloudflare.com"])
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, read_json_response(r)
    except urllib.error.HTTPError as e:
        return e.code, read_json_response(e)

manifest, contents = {}, {}
for f in FILES:
    data = open(os.path.join(SRC, f), "rb").read()
    h = hashlib.sha256(data).hexdigest()[:32]
    manifest["/" + f] = {"hash": h, "size": len(data)}
    contents[h] = (f, data)
print("manifest", json.dumps(manifest))

st, resp = api("POST", f"/accounts/{ACCT}/workers/scripts/{SCRIPT}/assets-upload-session", {"manifest": manifest})
print("session", st, json.dumps(resp)[:800])
assert resp.get("success"), resp
result = resp["result"]
jwt = result["jwt"]
buckets = result.get("buckets") or []
for bucket in buckets:
    boundary = "----bwn" + uuid.uuid4().hex
    parts = []
    for h in bucket:
        fname, data = contents[h]
        ctype = "image/jpeg" if fname.endswith(".jpg") else "image/png" if fname.endswith(".png") else "video/mp4" if fname.endswith(".mp4") else "text/html; charset=utf-8"
        parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{h}\"; filename=\"{fname}\"\r\nContent-Type: {ctype}\r\n\r\n".encode()
                     + base64.b64encode(data) + b"\r\n")
    body = b"".join(parts) + f"--{boundary}--\r\n".encode()
    # upload endpoint authenticates with the session JWT, not the API token
    req = urllib.request.Request(f"https://api.cloudflare.com/client/v4/accounts/{ACCT}/workers/assets/upload?base64=true",
        data=body, method="POST",
        headers={"Authorization": f"Bearer {jwt}", "Content-Type": f"multipart/form-data; boundary={boundary}"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            up = read_json_response(r); print("upload", r.status, json.dumps(up)[:400])
    except urllib.error.HTTPError as e:
        up = read_json_response(e); print("upload err", e.code, json.dumps(up)[:600]); sys.exit(1)
    if up.get("result", {}).get("jwt"):
        jwt = up["result"]["jwt"]

worker_js = b"""// Security headers added to every response (HTTPS-only, no sniffing, no framing by other sites).
const SECURITY_HEADERS = {
  'Strict-Transport-Security': 'max-age=31536000; includeSubDomains',
  'X-Content-Type-Options': 'nosniff',
  'X-Frame-Options': 'SAMEORIGIN',
  'Referrer-Policy': 'strict-origin-when-cross-origin',
  'Permissions-Policy': 'camera=(), microphone=(), geolocation=(), payment=()',
  'Cross-Origin-Opener-Policy': 'same-origin',
};
function secure(res, path) {
  const headers = new Headers(res.headers);
  for (const [k, v] of Object.entries(SECURITY_HEADERS)) headers.set(k, v);
  if (path.startsWith('/admin')) { headers.set('X-Robots-Tag', 'noindex, nofollow'); headers.set('Cache-Control', 'no-store'); }
  return new Response(res.body, { status: res.status, statusText: res.statusText, headers });
}
export default { async fetch(request, env) {
  const url = new URL(request.url);
  if (url.protocol === 'http:') { url.protocol = 'https:'; return Response.redirect(url.toString(), 301); }
  const path = url.pathname;
  return secure(await handle(request, env, path), path);
} };
async function handle(request, env, path) {
  const res = await env.ASSETS.fetch(request);
  if (path.endsWith('.jpg') || path.endsWith('.jpeg') || path.endsWith('.png') || path.endsWith('.mp4')) { const headers=new Headers(res.headers); headers.set('Content-Type', path.endsWith('.png') ? 'image/png' : path.endsWith('.mp4') ? 'video/mp4' : 'image/jpeg'); headers.delete('Content-Disposition'); return new Response(res.body,{status:res.status,statusText:res.statusText,headers}); }
  if (path === '/' || path.endsWith('/') || path.endsWith('.html') || !path.split('/').pop().includes('.')) {
    const headers = new Headers(res.headers);
    headers.set('Content-Type', 'text/html; charset=utf-8');
    headers.delete('Content-Disposition');
    return new Response(res.body, { status: res.status, statusText: res.statusText, headers });
  }
  return res;
}
"""
metadata = {
    "main_module": "worker.js",
    "compatibility_date": "2026-12-16",
    "bindings": [{"type": "assets", "name": "ASSETS"}],
    "assets": {"jwt": jwt, "config": {"html_handling": "auto-trailing-slash", "not_found_handling": "none", "run_worker_first": True}},
}
boundary = "----bwn" + uuid.uuid4().hex
body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"metadata\"\r\nContent-Type: application/json\r\n\r\n".encode()
        + json.dumps(metadata).encode() + b"\r\n"
        + f"--{boundary}\r\nContent-Disposition: form-data; name=\"worker.js\"; filename=\"worker.js\"\r\nContent-Type: application/javascript+module\r\n\r\n".encode()
        + worker_js + b"\r\n" + f"--{boundary}--\r\n".encode())
st, resp = api("PUT", f"/accounts/{ACCT}/workers/scripts/{SCRIPT}", body,
               {"Content-Type": f"multipart/form-data; boundary={boundary}"}, raw=True)
print("script put", st, json.dumps(resp)[:1000])
assert resp.get("success"), resp
print("DEPLOYED", SCRIPT, resp["result"].get("id"), resp["result"].get("deployment_id"))
