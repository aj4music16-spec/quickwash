#!/usr/bin/env bash
# ElevenLabs audio for reel-qw01 (the proxy injects the API key: no auth header; one request at a time; mp3_44100_128;
# on HTTP 429 wait 20 s and retry). Credit budget: at most 2 VO takes in total. No music generation (reel-winter's bed1 is reused).
# Usage: tools/gen-audio.sh vo <take>                 -> assets/audio/vo/vo_t<take>.mp3 (+ .json alignment, .cost)
#        tools/gen-audio.sh stt <path-without-ext> [ext] -> <path>.words.json (Scribe word timings)
set -uo pipefail
cd "$(dirname "$0")/.."
A=assets/audio; API=https://api.elevenlabs.io/v1; VID=TX3LPaxmHKxFdv7VOQHJ   # Liam
LINE="[relaxed] Sunday's for whatever you had planned. Open QuickWash, pick your service, and we'll come to you where available."
post() { # out-file url body  -> echoes the HTTP code; retries on 429
  local code
  for try in 1 2 3 4 5; do
    code=$(curl -sS -D "$1.hdr" -o "$1" -w '%{http_code}' -X POST "$2" -H 'Content-Type: application/json' --data "$3")
    [ "$code" = 429 ] && { echo "429, waiting 20 s" >&2; sleep 20; continue; }
    break
  done
  echo "$code"
}
case "$1" in
  vo)
    f=$A/vo/vo_t$2; [ -s "$f.mp3" ] && { echo "exists $f"; exit 0; }
    body=$(python3 -I -c 'import json,sys; print(json.dumps({"text": sys.argv[1], "model_id": "eleven_v3", "voice_settings": {"stability": 0.5}}))' "$LINE")
    code=$(post "$f.resp" "$API/text-to-speech/$VID/with-timestamps?output_format=mp3_44100_128" "$body")
    if [ "$code" != 200 ]; then echo "ERR $code $f: $(head -c 300 "$f.resp")"; rm -f "$f.resp" "$f.resp.hdr"; exit 1; fi
    python3 -I -c 'import json,base64,sys; d=json.load(open(sys.argv[1])); open(sys.argv[2]+".mp3","wb").write(base64.b64decode(d["audio_base64"])); json.dump(d["alignment"], open(sys.argv[2]+".json","w"))' "$f.resp" "$f"
    { echo "text: $LINE"; grep -i -E '^(character-cost|x-character-count|request-id)' "$f.resp.hdr" | tr -d '\r'; } > "$f.cost"; rm -f "$f.resp" "$f.resp.hdr"; echo "ok $f.mp3 $(tr '\n' ' ' < "$f.cost")" ;;
  stt)
    t=$2; [ -s "$t.words.json" ] && { echo "exists $t"; exit 0; }
    for try in 1 2 3 4 5; do
      code=$(curl -sS -o "$t.words.json" -w '%{http_code}' -X POST $API/speech-to-text -F model_id=scribe_v1 -F timestamps_granularity=word -F "file=@$t.${3:-mp3}")
      [ "$code" = 429 ] && { sleep 20; continue; }; break
    done
    [ "$code" = 200 ] && echo "ok $t" || { echo "ERR $code $t: $(head -c 200 "$t.words.json")"; rm -f "$t.words.json"; } ;;
esac
