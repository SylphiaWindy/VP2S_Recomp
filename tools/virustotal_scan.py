#!/usr/bin/env python3
"""virustotal_scan.py <folder> [--summary FILE]: a release's downloads, scanned by VirusTotal's engines.

Uploads the player's downloads in <folder> (the Windows zip, the Linux archive, the AppImage; not the sources) and the
launcher inside the zip and the archive, as the engines look at a program itself more closely than at one in a big
archive. Prints a table with a link to each report; --summary adds it to a file (GITHUB_STEP_SUMMARY).

The key is read from the environment, VT_API_KEY. Without it nothing is sent, and that is no error. The files become
known to VirusTotal and its partners: only for what is to be published. A detection is a warning, not a failure: an
unsigned program that few people have run is often flagged by one or two engines. Look at the report before publishing.

The free key allows 4 requests a minute and 500 a day: each request waits for its turn.
"""
import argparse
import hashlib
import json
import os
import sys
import tarfile
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
import zipfile

API = 'https://www.virustotal.com/api/v3'
DIRECT_BYTES = 32 * 1000 * 1000     # above this a file goes to an upload address of its own (up to 650 MB)
LIMIT_BYTES = 650 * 1000 * 1000


class ScanError(Exception):
    pass


class Body:
    """One file as a multipart form, read from the disk as it is sent."""

    def __init__(self, path, name):
        mark = uuid.uuid4().hex
        self.type = 'multipart/form-data; boundary=' + mark
        head = ('--%s\r\nContent-Disposition: form-data; name="file"; filename="%s"\r\n'
                'Content-Type: application/octet-stream\r\n\r\n' % (mark, name.replace('"', '_'))).encode()
        tail = ('\r\n--%s--\r\n' % mark).encode()
        self.path, self.head, self.tail = path, head, tail
        self.length = len(head) + os.path.getsize(path) + len(tail)

    def __iter__(self):
        yield self.head
        with open(self.path, 'rb') as f:
            while chunk := f.read(1 << 20):
                yield chunk
        yield self.tail


class Client:
    def __init__(self, key, api=API, interval=16.0):
        self.key, self.api, self.interval, self.last = key, api, interval, None

    def request(self, url, body=None):
        for attempt in range(4):
            if self.last is not None:
                time.sleep(max(0.0, self.last + self.interval - time.monotonic()))
            headers = {'x-apikey': self.key, 'accept': 'application/json'}
            if body:
                headers.update({'Content-Type': body.type, 'Content-Length': str(body.length)})
            try:
                with urllib.request.urlopen(urllib.request.Request(url, data=body, headers=headers), timeout=600) as r:
                    return json.load(r)['data']
            except urllib.error.HTTPError as e:
                if e.code in (401, 403):
                    raise ScanError('VirusTotal refused the key (HTTP %d): check the secret VT_API_KEY' % e.code) from None
                if e.code != 429 and e.code < 500:
                    raise ScanError('VirusTotal answered HTTP %d' % e.code) from None
                problem = 'HTTP %d' % e.code
            except (OSError, ValueError, KeyError) as e:
                problem = type(e).__name__
            finally:
                self.last = time.monotonic()
            # An upload address works once only: the caller asks for a new one.
            if body:
                raise ConnectionError(problem)
            print('VirusTotal: %s, trying again' % problem, flush=True)
            time.sleep(self.interval * attempt)
        raise ScanError('VirusTotal does not answer (%s)' % problem)

    def upload(self, path, name):
        size = os.path.getsize(path)
        if size > LIMIT_BYTES:
            raise ScanError('%s is larger than VirusTotal takes (650 MB)' % name)
        for _ in range(3):
            url = self.api + '/files'
            if size > DIRECT_BYTES:
                url = self.request(self.api + '/files/upload_url')
                # The key goes along: only to VirusTotal, and encrypted.
                at, home = urllib.parse.urlsplit(url), urllib.parse.urlsplit(self.api)
                if at.hostname != home.hostname and not (at.hostname or '').endswith('.virustotal.com'):   # bigfiles.virustotal.com
                    raise ScanError('unexpected upload address: %s' % at.hostname)
                url = at._replace(scheme=home.scheme).geturl()
            try:
                return self.request(url, Body(path, name))['id']
            except ConnectionError as e:
                print('%s: upload failed (%s), trying again' % (name, e), flush=True)
        raise ScanError('%s could not be uploaded' % name)


def sha256(path):
    with open(path, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def downloads(folder):
    """What a player downloads: no checksums, no sources."""
    return sorted(n for n in os.listdir(folder)
                  if n.startswith('VP2S_Recomp-') and n.endswith(('.zip', '.tar.gz', '.AppImage')) and 'sources' not in n)


def launchers(folder, names, out):
    """The launcher of the zip and of the Linux archive, copied to out: (shown name, path)."""
    found = []
    for n in names:
        path = os.path.join(folder, n)
        if n.endswith('.zip'):
            with zipfile.ZipFile(path) as z:
                data = [(os.path.basename(m), z.read(m)) for m in z.namelist() if m.endswith('/VP2S Launcher.exe')]
        elif n.endswith('.tar.gz'):
            with tarfile.open(path) as t:
                data = [(os.path.basename(m.name), t.extractfile(m).read()) for m in t if m.isfile() and m.name.endswith('/vp2s-launcher')]
        else:
            continue
        if not data:
            raise ScanError('no launcher in ' + n)
        for base, content in data[:1]:
            target = os.path.join(out, base)
            with open(target, 'wb') as f:
                f.write(content)
            found.append(('%s (in %s)' % (base, n), target))
    return found


def scan(client, files, minutes):
    """[(name, sha256, stats or None when not finished, engines that flagged it)]"""
    waiting = []
    for name, path in files:
        digest = sha256(path)
        print('uploading %s (%.1f MB)' % (name, os.path.getsize(path) / 1e6), flush=True)
        waiting.append((name, digest, client.upload(path, os.path.basename(path))))
    results, end = {}, time.monotonic() + minutes * 60
    while len(results) < len(waiting) and time.monotonic() < end:
        for name, digest, analysis in waiting:
            if name in results or time.monotonic() >= end:
                continue
            a = client.request('%s/analyses/%s' % (client.api, urllib.parse.quote(analysis, safe='')))['attributes']
            if a['status'] == 'completed':
                flagged = ['%s: %s' % (engine, r.get('result') or r['category']) for engine, r in sorted(a['results'].items())
                           if r['category'] in ('malicious', 'suspicious')]
                results[name] = (a['stats'], flagged)
                print('%s: done, %d detections' % (name, len(flagged)), flush=True)
    return [(name, digest, *results.get(name, (None, []))) for name, digest, _ in waiting]


def report(rows):
    lines = ['## VirusTotal', '', '| File | Detections | Report |', '|---|---|---|']
    for name, digest, stats, flagged in rows:
        if stats is None:
            count = 'not finished yet, see the report'
        else:
            count = '%d of %d' % (len(flagged), len(flagged) + stats.get('undetected', 0) + stats.get('harmless', 0))
            if flagged:
                count += '<br>' + '<br>'.join(f.replace('|', '/') for f in flagged)
        lines.append('| %s | %s | [report](https://www.virustotal.com/gui/file/%s) |' % (name, count, digest))
    return '\n'.join(lines) + '\n'


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('folder')
    ap.add_argument('--summary', help='add the table to this file')
    ap.add_argument('--minutes', type=float, default=30, help='how long to wait for the engines (default 30)')
    args = ap.parse_args()
    key = os.environ.get('VT_API_KEY', '').strip()
    if not key:
        print('::notice::VirusTotal scan skipped: the repository has no secret VT_API_KEY')
        return
    names = downloads(args.folder)
    if not names:
        sys.exit('::error::no downloads in ' + args.folder)
    try:
        with tempfile.TemporaryDirectory() as tmp:
            files = launchers(args.folder, names, tmp) + [(n, os.path.join(args.folder, n)) for n in names]
            rows = scan(Client(key), files, args.minutes)
    except ScanError as e:
        sys.exit('::error::%s' % e)
    text = report(rows)
    print(text)
    if args.summary:
        with open(args.summary, 'a', encoding='utf-8') as f:
            f.write(text)
    for name, _, stats, flagged in rows:
        if stats is None:
            print('::warning::%s: VirusTotal has not finished, see the report' % name)
        elif flagged:
            print('::warning::%s: flagged by %s' % (name, ', '.join(flagged)))


if __name__ == '__main__':
    main()
