"""Post an episode to the Facebook Page through the Graph API. Standard library only.

  python scripts/fb_post.py 001-ma-da --check      test the token, show the Page; uploads nothing
  python scripts/fb_post.py 001-ma-da              upload as a DRAFT (nobody sees it)
  python scripts/fb_post.py 001-ma-da --status ID  show an uploaded video's state
  python scripts/fb_post.py 001-ma-da --publish    upload and post publicly (only after the user says yes)

The Page token is read from FB_PAGE_TOKEN in the project's .env file. A user token that can manage the Page works too. The user puts it there; never paste it in chat.
Posts made while the Meta app is in Development mode are seen only by people with a role on the app.
Checked 2027-01-01: this holds even when the API draft is published by hand in Business Suite. Do not post with this until the app is Live (privacy policy URL + business verification).
The API documents no AI label: that is set on facebook.com, by the user's choice.
"""
import argparse, json, os, sys, time, urllib.error, urllib.request, uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION = 'v27.0'
API = os.environ.get('FB_API', f'https://graph.facebook.com/{VERSION}')
VIDEO_API = os.environ.get('FB_VIDEO_API', f'https://graph-video.facebook.com/{VERSION}')
PAGE_NAME = 'Chuyện Ma Á Đông'


def token():
    f = ROOT / '.env'
    for line in f.read_text(encoding='utf-8-sig').splitlines() if f.exists() else []:
        k, _, v = line.partition('=')
        if k.strip() == 'FB_PAGE_TOKEN' and v.strip():
            return v.strip().strip('"\'')
    sys.exit(f'No FB_PAGE_TOKEN in {f}')


def call(url, tok, fields=None, files=None, tries=1):
    """GET without fields, multipart POST with them. The token goes in a header, never in the URL."""
    body, head = None, {'Authorization': f'Bearer {tok}'}
    if fields is not None:
        b = uuid.uuid4().hex
        body = b''.join(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k, v in fields.items())
        for k, (name, data, kind) in (files or {}).items():
            body += f'--{b}\r\nContent-Disposition: form-data; name="{k}"; filename="{name}"\r\nContent-Type: {kind}\r\n\r\n'.encode() + data + b'\r\n'
        body += f'--{b}--\r\n'.encode()
        head['Content-Type'] = f'multipart/form-data; boundary={b}'
    for n in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, body, head), timeout=300) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            msg = e.read().decode('utf-8', 'replace')[:600]
            if e.code < 500 or n == tries - 1:
                sys.exit(f'Facebook said {e.code}: {msg}')
        except OSError as e:
            if n == tries - 1:
                sys.exit(f'Network error: {e}')
        time.sleep(3 * (n + 1))


def main():
    p = argparse.ArgumentParser()
    p.add_argument('episode')
    p.add_argument('--check', action='store_true')
    p.add_argument('--publish', action='store_true')
    p.add_argument('--status', metavar='VIDEO_ID', help='show what Facebook holds for an uploaded video')
    p.add_argument('--set-text', metavar='VIDEO_ID', help='replace the post text of an uploaded video with facebook.txt')
    a = p.parse_args()
    ep = ROOT / 'episodes' / a.episode
    video, pub = ep / 'render/facebook.vi.mp4', ep / 'publishing/vi'
    title, text = ((pub / n).read_text(encoding='utf-8').strip() for n in ('title.txt', 'facebook.txt'))
    thumb, size, tok = (pub / 'thumbnail.png').read_bytes(), video.stat().st_size, token()

    me = call(f'{API}/me?fields=id,name', tok)
    if me.get('name') != PAGE_NAME:  # a user token: take the token of this one Page from it (kept in memory only)
        pages = call(f'{API}/me/accounts?fields=id,name,tasks,access_token&limit=100', tok).get('data', [])
        page = next((x for x in pages if x['name'] == PAGE_NAME), None)
        if not page:
            sys.exit(f'The token cannot see the Page "{PAGE_NAME}" (it sees {len(pages)} Pages). Tick that Page when creating the token.')
        if 'CREATE_CONTENT' not in page.get('tasks', []):
            sys.exit(f'The token may not post on "{PAGE_NAME}".')
        me, tok = page, page['access_token']
    print(f"Page: {me.get('name')} ({me['id']})\nVideo: {video} ({size / 1e6:.0f} MB)\nTitle: {title}")
    if me.get('name') != PAGE_NAME:
        sys.exit(f'This token is not for the Page "{PAGE_NAME}". Nothing was uploaded.')
    if a.set_text:
        print('Text changed:', call(f'{API}/{a.set_text}', tok, {'description': text}))
        a.status = a.set_text
    if a.status:
        v = call(f"{API}/{a.status}?fields=id,title,description,length,published,status,permalink_url,thumbnails{{is_preferred,width,height}}", tok)
        return print(json.dumps(v, ensure_ascii=False, indent=1))
    if a.check:
        return print('Token works. Nothing was uploaded.')

    url = f"{VIDEO_API}/{me['id']}/videos"
    s = call(url, tok, {'upload_phase': 'start', 'file_size': size})
    sid, vid, lo, hi = s['upload_session_id'], s['video_id'], int(s['start_offset']), int(s['end_offset'])
    with video.open('rb') as f:
        while lo < hi:
            f.seek(lo)
            r = call(url, tok, {'upload_phase': 'transfer', 'upload_session_id': sid, 'start_offset': lo},
                     {'video_file_chunk': ('chunk.mp4', f.read(hi - lo), 'video/mp4')}, tries=4)
            lo, hi = int(r['start_offset']), int(r['end_offset'])
            if lo >= hi or lo * 10 // size > (lo - 2 ** 20) * 10 // size:
                print(f'  {lo / size:.0%}', flush=True)
    end = {'upload_phase': 'finish', 'upload_session_id': sid, 'title': title, 'description': text}
    end.update({'published': 'true'} if a.publish else {'published': 'false', 'unpublished_content_type': 'DRAFT'})
    r = call(url, tok, end, {'thumb': ('thumbnail.png', thumb, 'image/png')})
    if not r.get('success'):
        sys.exit(f'Facebook did not confirm: {r}')
    print(f"{'PUBLISHED' if a.publish else 'Draft saved'}: video {vid}")


if __name__ == '__main__':
    main()
